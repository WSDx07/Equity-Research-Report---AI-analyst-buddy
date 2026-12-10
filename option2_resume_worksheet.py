"""Resume a saved worksheet with cache-only preparation and one authorized judgment.

Original reports, findings and captured sources are read-only. This is recovery,
not a fresh desk run. No analyst or model-Verifier entry point is invoked.
"""
from __future__ import annotations
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace
from unittest.mock import patch

import requests
from option2_renderer import ROOT, render
from option2_sources import save

SCRIPTS = ROOT/".agents/skills/us-spinoff-worksheet/scripts"
sys.path.insert(0, str(SCRIPTS))
import run_worksheet as worksheet
import prepare_worksheet
import marked_worksheet
import worksheet_math
import worksheet_guard


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def check_originals(folder):
    for name, digest in read(folder/"original_hashes.json").items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
            raise ValueError("Original evidence changed: "+name)


@contextmanager
def no_external_requests(allowed_post=None):
    import urllib.request
    original = requests.sessions.Session.request
    def guarded(session, method, url, **kwargs):
        if allowed_post and method.upper() == "POST" and url == "https://genai.rcac.purdue.edu/api/chat/completions" and allowed_post():
            return original(session, method, url, **kwargs)
        raise RuntimeError("External retrieval forbidden during saved-source recovery: "+str(url))
    with patch.object(requests.sessions.Session, "request", guarded), patch.object(urllib.request.OpenerDirector, "open", side_effect=RuntimeError("Uncached external retrieval forbidden")):
        yield


class CachedSEC:
    def __init__(self, cache, receipts):
        self.cache = cache
        self.manifest = read(cache/"sec_manifest.json")
        self.receipts = receipts
        self.misses = []
        self.filing_reads = {}

    def get(self, url):
        entry = self.manifest.get(url)
        if not entry or entry.get("status") != 200:
            self.misses.append(url)
            raise ValueError("Essential SEC response not saved: "+url)
        path = (self.cache/entry["file"]).resolve()
        if not path.is_relative_to(self.cache.resolve()):
            raise ValueError("Invalid saved cache path")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError("Saved SEC response hash mismatch")
        self.receipts.append(dict(entry, replayed_at=datetime.now(timezone.utc).isoformat()))
        return raw.decode("utf-8-sig")


def prepare_only(session, env):
    session = session.resolve(strict=True)
    if not session.is_relative_to(ROOT/"ui_drafts"):
        raise ValueError("Recovery must stay in the draft worktree")
    result = read(session/"desk_result.json")
    source = Path(result["run_folder"]).resolve(strict=True)
    if not source.is_relative_to(ROOT):
        raise ValueError("Saved run is outside this worktree")
    original_meta = read(source/"run.json")
    if original_meta.get("failed_part") != "worksheet":
        raise ValueError("Only a saved worksheet-stage failure can be resumed")
    if not (source/"team/verified_report.md").is_file() or not (source/"team/verifier_output.json").is_file():
        raise ValueError("Saved analyst and final verifier outputs are required")
    hashes = {str(p.resolve()): hashlib.sha256(p.read_bytes()).hexdigest() for parent in [source, session] for p in parent.rglob("*") if p.is_file()}
    folder = session/("resumed_worksheet_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    folder.mkdir()
    save(folder/"original_hashes.json", hashes)
    sandbox = folder/"run"
    shutil.copytree(source, sandbox, copy_function=shutil.copy2)
    team = sandbox/"team"
    registry = next((sandbox/"seeker").glob("registry-*.json"))
    bars = folder/"worksheet_bars.json"
    shutil.copy2(session/"recovered_option2/worksheet_bars_corrected.json", bars)
    receipts = []
    cache = CachedSEC(session/"sec", receipts)
    args = SimpleNamespace(run=team, ticker=read(team/"facts.json")["company"]["ticker"], registry=registry, env=env.resolve(strict=True), live_run=None, release_accession=None, as_of=None, output_dir=team/"worksheet_sources_replayed")
    with no_external_requests(), patch.object(prepare_worksheet.seeker, "SecClient", return_value=cache):
        source_dir, manifest = prepare_worksheet.prepare(args)
        if cache.misses:
            save(folder/"source_barrier.json", {"essential_missing_urls": cache.misses, "external_requests": 0, "model_calls": 0})
            raise ValueError("Additional SEC retrieval required: "+", ".join(cache.misses))
        if not manifest.get("live_release", {}).get("filing_time") or not manifest.get("live_release", {}).get("documents"):
            raise ValueError("Saved material does not establish the earnings filing and its accepted timestamp")
        target = worksheet.snapshot(team, read(registry), bars)
        marked_worksheet.drop_unprintable_inputs(target)
        calculations = worksheet_math.calculate(target["inputs"], worksheet_math.read_rules(ROOT/"docs/lab07_worksheet_rules.md"))
    save(folder/"source_replay_receipts.json", receipts)
    save(folder/"offline_calculations.json", calculations)
    preflight = {"session": str(session), "source_run": str(source), "sandbox": str(sandbox), "team": str(team), "registry": str(registry), "bars": str(bars), "source_dir": str(source_dir), "env_path": str(env.resolve()), "ticker": args.ticker, "prepared": True, "external_requests": 0, "model_calls": 0, "retained_release_time": manifest["live_release"]["filing_time"], "source_gaps": manifest.get("errors", []), "original_recommendation": read(team/"advisor_2_output.json")["recommendation"], "original_verifier_count": len(read(team/"verifier_output.json"))}
    save(folder/"preflight.json", preflight)
    check_originals(folder)
    print("Cache-only source preparation completed. Model calls: 0.")
    print("Prepared recovery: "+str(folder))
    print("Remaining calculator inputs: "+", ".join(map(str, calculations["not_known"])))
    return folder


def complete(folder):
    folder = folder.resolve(strict=True)
    if not folder.is_relative_to(ROOT/"ui_drafts"):
        raise ValueError("Recovery must stay in this worktree")
    prepared = read(folder/"preflight.json")
    check_originals(folder)
    session = Path(prepared["session"])
    quota = session/"worksheet_judgment_once.json"
    if quota.exists():
        raise ValueError("The saved attempt already has a worksheet judgment call record; no retry permitted")
    team = Path(prepared["team"])
    sandbox = Path(prepared["sandbox"])
    args = SimpleNamespace(run=team, registry=Path(prepared["registry"]), env=Path(prepared["env_path"]), bars=Path(prepared["bars"]), live_run=None, live_bars=None, release_accession=None, shares_fallback=False, persona=ROOT/"personas/investment_advisor.md", rules=ROOT/"docs/lab07_worksheet_rules.md")
    config = worksheet.settings(args.env)
    model = config.get("PURDUE_MODEL") or "gpt-oss:120b"
    if model != read(sandbox/"run.json").get("model"):
        raise ValueError("Configured model differs from the saved desk model; no provider/model change allowed")
    if not config.get("PURDUE_API_KEY"):
        raise ValueError("Existing Purdue credential is missing")
    state = {"model_calls": 0, "status": "prepared", "provider": "Purdue", "model": model, "recovery": str(folder)}
    permit = {"active": False}

    def one_post(url, **kwargs):
        if url != "https://genai.rcac.purdue.edu/api/chat/completions" or state["model_calls"]:
            raise ValueError("Only the single authorized Purdue worksheet call is allowed")
        body = kwargs.get("json", {})
        if body.get("model") != model:
            raise ValueError("Worksheet changed the selected model")
        save(folder/"worksheet_judgment_request.json", body)
        state.update(model_calls=1, status="request_started", attempted_at=datetime.now(timezone.utc).isoformat())
        with quota.open("x", encoding="utf-8") as stream:
            json.dump(state, stream, indent=2)
        permit["active"] = True
        try:
            response = requests.post(url, allow_redirects=False, **kwargs)
            state.update(http_status=response.status_code, response_received_at=datetime.now(timezone.utc).isoformat())
            raw = response.text.replace(config["PURDUE_API_KEY"], "[private setting]")
            (folder/"worksheet_judgment_response.json").write_text(raw, encoding="utf-8")
            return response
        finally:
            permit["active"] = False
            save(quota, state)

    def judge(key, selected, persona, payload):
        result = worksheet.model_judgment(key, selected, persona, payload, post=one_post)
        save(folder/"worksheet_judgment.json", result)
        return result

    source_dir = Path(prepared["source_dir"])
    manifest = read(source_dir/"sources.json")
    try:
        with no_external_requests(lambda: permit["active"]):
            output = worksheet.run(args, prepare=lambda _: (source_dir, manifest), judge=judge)
        issues = worksheet_guard.validate_worksheet(output, run=team, rules_path=args.rules)
        if issues:
            raise ValueError("Worksheet validation failed: "+"; ".join(issues[:8]))
        # Join only the saved analyst report and resumed worksheet. The original
        # macro/news stages are not restarted and no original report is replaced.
        from investor_briefs import prefix_brief_link
        import one_desk
        verified = team/"verified_report.md"
        filings = read(team/"filings.json")
        names = []
        import re
        for form, url in filings.get("document_urls", {}).items():
            match = re.search(r"/(\d{18})/", url)
            if match:
                names.append(form+" "+match[1])
        final = sandbox/"final_report.md"
        final.write_text("Filings read: "+", ".join(names)+"\n\n# Resumed "+prepared["ticker"]+" recovery\n\n"+prefix_brief_link(verified.read_text(encoding="utf-8"), "team").rstrip()+"\n\n## Worksheet view\n\n"+output.read_text(encoding="utf-8"), encoding="utf-8")
        one_desk.worksheet_hook(final, output, verified, team, args.rules)
        meta = read(sandbox/"run.json")
        original_error = meta.get("error")
        for key in ["error", "failed_part", "failed_part_seconds", "traceback"]:
            meta.pop(key, None)
        meta.update(ticker=prepared["ticker"], report=str(final), worksheet=str(output), verified_report=str(verified), run_dir=str(sandbox), resumed_recovery={"source_run": prepared["source_run"], "original_error": original_error, "analyst_reruns": 0, "verifier_reruns": 0, "worksheet_judgment_calls": 1, "fresh_end_to_end_pass": False})
        meta["parts"] += [{"part": "worksheet", "mode": "resumed"}, {"part": "hook", "mode": "resumed"}]
        save(sandbox/"run.json", meta)
        assert (team/"verifier_output.json").read_bytes() == (Path(prepared["source_run"])/"team/verifier_output.json").read_bytes()
        evidence = session/"recovered_option2/option2_evidence.json"
        report = render(sandbox, folder/"index.html", evidence)
        state.update(status="resumed_recovery_complete", worksheet=str(output), worksheet_validation="passed", lifecycle_hook="passed", html=str(report), financial_input_gaps=read(folder/"offline_calculations.json")["not_known"], analysts_rerun=False, verifier_rerun=False, external_source_requests=0, fresh_end_to_end_pass=False)
        check_originals(folder)
        print("Resumed recovery complete; worksheet and lifecycle hook passed.")
        print("Option 2 report: "+str(report))
    except Exception as error:
        state.update(status="resumed_recovery_incomplete", error=(type(error).__name__+": "+str(error)).replace(config.get("PURDUE_API_KEY", ""), "[private setting]"))
        raise
    finally:
        save(folder/"resume_result.json", state)
        if quota.exists():
            save(quota, state)


def main():
    from one_desk import configure_console_output
    configure_console_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", type=Path)
    parser.add_argument("--env", type=Path)
    parser.add_argument("--prepared-folder", type=Path)
    parser.add_argument("--authorize-one-judgment", action="store_true")
    args = parser.parse_args()
    if args.prepared_folder and args.authorize_one_judgment:
        complete(args.prepared_folder)
    elif args.session and args.env and not args.authorize_one_judgment:
        prepare_only(args.session, args.env)
    else:
        parser.error("Prepare with --session and --env; then use --prepared-folder and --authorize-one-judgment exactly once")


if __name__ == "__main__":
    main()
