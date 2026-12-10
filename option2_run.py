"""Opt-in draft: one existing desk analysis, captured evidence, then Option 2.

Never retries a full run or changes provider/model/billing configuration.
"""
from __future__ import annotations
import argparse
import contextlib
import hashlib
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from dotenv import dotenv_values
from option2_renderer import ROOT, SavedRun, render
from option2_sources import collect_market, save, supplement


def emit(text, end="\n"):
    """A terminal encoding/disconnect must not break the child output drain."""
    stream = sys.stdout
    try:
        stream.write(text+end); stream.flush()
    except UnicodeEncodeError:
        encoding = getattr(stream, "encoding", None) or "ascii"
        try:
            stream.write((text+end).encode(encoding, "backslashreplace").decode(encoding)); stream.flush()
        except (OSError, UnicodeError):
            pass
    except OSError:
        pass


def active_desks():
    script = "$ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^python' } | Select-Object ProcessId,CommandLine) | ConvertTo-Json -Compress"
    result = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=15, check=True)
    processes = json.loads(result.stdout) if result.stdout.strip() else []
    import ctypes
    split = ctypes.windll.shell32.CommandLineToArgvW
    split.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
    split.restype = ctypes.POINTER(ctypes.c_wchar_p)
    selected = []
    for process in processes if isinstance(processes, list) else [processes]:
        count = ctypes.c_int()
        args = split(process.get("CommandLine") or "", ctypes.byref(count))
        if not args:
            continue
        try:
            argv = [args[i] for i in range(count.value)]
        finally:
            ctypes.windll.kernel32.LocalFree(ctypes.cast(args, ctypes.c_void_p))
        entry = script_entry(argv)
        pid = process["ProcessId"]
        if is_other_desk(pid, entry):
            selected.append(pid)
    return selected


def script_entry(argv):
    i = 1
    while i < len(argv):
        token = argv[i]
        if token == "-c":
            return None
        if token == "-m":
            return argv[i+1]+".py" if i+1 < len(argv) else None
        if token in {"-X", "-W"}:
            i += 2; continue
        if token.startswith("-"):
            i += 1; continue
        return Path(token).name


def is_other_desk(pid, entry):
    if pid == os.getpid() or (pid == os.getppid() and entry == "option2_run.py"):
        return False
    return entry in {"one_desk.py", "desk_flow.py", "credit_desk.py", "equity_research_data_desk.py", "option2_run.py"}


def secrets(settings):
    return [str(v) for k, v in settings.items() if v and (re.search(r"KEY|TOKEN|SECRET|PASSWORD", k, re.I) or k == "SEC_USER_AGENT")]


def redact(text, private):
    for value in sorted(private, key=len, reverse=True):
        text = text.replace(value, "[private setting]")
    return text


@contextlib.contextmanager
def private_settings(path):
    path = Path(path).resolve(strict=True)
    settings = dotenv_values(path)
    missing = [name for name in ["SEC_USER_AGENT", "PURDUE_API_KEY"] if not str(settings.get(name) or "").strip()]
    if missing:
        raise ValueError("Existing configuration is missing "+", ".join(missing)+"; configure those settings before one live attempt")
    local = ROOT/".env"
    staged = False
    if path != local:
        if local.exists():
            raise ValueError("A worktree .env already exists; use it instead of overwriting private settings")
        # Existing modules read ROOT/.env. Stage it privately, ignored by git;
        # never change the source .env or pass credentials on a command line.
        with local.open("xb") as stream:
            stream.write(path.read_bytes())
        staged = True
    digest = hashlib.sha256(local.read_bytes()).hexdigest()
    try:
        yield settings
    finally:
        if staged and local.exists() and hashlib.sha256(local.read_bytes()).hexdigest() == digest:
            local.unlink()


def stage(name, ticker, folder, private, timeout):
    command = [sys.executable, "-B", "-u", str(Path(__file__).resolve()), ticker, "--stage", name, "--session", str(folder)]
    env = os.environ.copy()
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", OPTION2_SOURCE_CACHE=str(folder/"sec"), CREWAI_TELEMETRY_OPT_OUT="true", OTEL_SDK_DISABLED="true")
    process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    lines = queue.Queue()
    def pump():
        for line in process.stdout:
            lines.put(line)
        lines.put(None)
    threading.Thread(target=pump, daemon=True).start()
    deadline = time.monotonic()+timeout
    with (folder/(name+".log")).open("w", encoding="utf-8") as log:
        while True:
            if time.monotonic() >= deadline:
                subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, timeout=15)
                process.wait(timeout=15)
                log.write("Stage timeout; process tree stopped; no automatic retry.\n")
                return 124
            try:
                line = lines.get(timeout=1)
            except queue.Empty:
                continue
            if line is None:
                break
            line = redact(line, private)
            log.write(line); log.flush()
            emit(line, end="")
    return process.wait()


def worker(args):
    folder = args.session.resolve()
    if not folder.is_relative_to(ROOT/"ui_drafts"):
        raise ValueError("Draft session must stay inside this worktree")
    if args.stage == "market":
        collect_market(args.ticker, folder)
        return 0
    import one_desk
    before = set(one_desk.RUNS.glob(args.ticker+"_*"))
    context = {}
    bars = folder/"bars.json"
    quote_file = folder/"yahoo_quote_raw.json"
    quote = json.loads(quote_file.read_text(encoding="utf-8")) if quote_file.exists() else {}
    if bars.exists() and quote.get("currency") == "USD" and str(quote.get("symbol", "")).upper() == args.ticker:
        payload = json.loads(bars.read_text(encoding="utf-8"))
        if payload["ticker"] != args.ticker:
            raise ValueError("Prefetched bars have wrong ticker")
        last = payload["bars"][-1]
        context = {"bars_file": str(bars), "price": last["close"], "price_date": last["date"], "price_source": f"https://finance.yahoo.com/quote/{args.ticker}/history/"}
    try:
        report = one_desk.run(args.ticker, None, option2_context=context)
        save(folder/"desk_result.json", {"completed": True, "run_folder": str(report.parent), "report": str(report)})
        return 0
    except Exception as error:
        created = sorted(set(one_desk.RUNS.glob(args.ticker+"_*"))-before)
        private = secrets(dotenv_values(ROOT/".env"))
        save(folder/"desk_result.json", {"completed": False, "run_folder": str(created[-1]) if created else None, "error": redact(f"{type(error).__name__}: {error}", private)})
        print("Desk failed; no automatic full-run retry.", flush=True)
        return 1


def recover_session(session, *, expected_ticker=None):
    """Recover an already completed analyst/verifier result, strictly offline.

    Original run metadata, source data, timestamps and failed workflow records
    remain untouched. Outputs go into a new subfolder and remain explicitly partial.
    """
    folder = Path(session).resolve(strict=True)
    if not folder.is_relative_to(ROOT/"ui_drafts"):
        raise ValueError("Recovery session must stay in this draft worktree")
    desk = json.loads((folder/"desk_result.json").read_text(encoding="utf-8"))
    source = Path(desk.get("run_folder") or "").resolve(strict=True)
    if not source.is_relative_to(ROOT):
        raise ValueError("Recovery source must stay in this draft worktree")
    saved = SavedRun(source, allow_incomplete_worksheet=True)
    if not saved.partial or (expected_ticker and saved.ticker != expected_ticker):
        raise ValueError("Recovery requires this ticker's worksheet-blocked run")
    output_folder = folder/"recovered_option2"
    if output_folder.exists():
        raise ValueError("Recovery output already exists; open the saved preview instead")
    # Fingerprint originals before writing any separate recovery artifacts.
    inputs = {str(p.resolve()): hashlib.sha256(p.read_bytes()).hexdigest() for root in [source, folder] for p in root.rglob("*") if p.is_file()}
    output_folder.mkdir()
    from option2_sources import worksheet_price_payload
    payload = worksheet_price_payload(json.loads((folder/"bars.json").read_text(encoding="utf-8")), saved.ticker, saved.company["cik"])
    save(output_folder/"worksheet_bars_corrected.json", payload)
    evidence = supplement(source, folder, allow_partial=True, offline=True, output_folder=output_folder)
    output = render(source, output_folder/"index.html", evidence, allow_incomplete_worksheet=True)
    for name, digest in inputs.items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
            raise ValueError("Original evidence changed during recovery: "+name)
    record = {"status": "partial_report_worksheet_blocked", "full_workflow_completed": False, "worksheet_reexecuted": False, "source_run": str(source), "original_workflow_error": saved.meta.get("error"), "source_report": saved.report_source, "analyst_recommendation": saved.advisor.get("recommendation"), "verifier_total": len(saved.ledger), "verifier_counts": dict(Counter(x.get("mark", "missing") for x in saved.ledger)), "network_calls": 0, "model_calls": 0, "source_files_sha256": inputs, "output": str(output), "handoff_correction": "Missing envelope when_issued=false derived from explicit row flags; original yahoo_close_fallback basis retained. Existing worksheet validation is unchanged."}
    save(output_folder/"recovery_result.json", record)
    return output


def launch(ticker, env_path, timeout=1200):
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    if branch != "draft/samuel-equity-ui":
        raise ValueError("The opt-in command is restricted to draft/samuel-equity-ui")
    running = active_desks()
    if running:
        raise ValueError("Another desk process is already active (PIDs "+", ".join(map(str, running))+"). Wait for it to finish; no new live run was started.")
    started = time.monotonic()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    folder = ROOT/"ui_drafts"/"option2_live"/(ticker+"_"+stamp)
    folder.mkdir(parents=True, exist_ok=False)
    result = {"ticker": ticker, "started_at": datetime.now(timezone.utc).isoformat(), "status": "preflight", "automatic_full_run_retries": 0}
    save(folder/"workflow.json", result)
    with private_settings(env_path) as settings:
        private = secrets(settings)
        print("Stage 1: existing Yahoo reader, one market preparation; no analyst calls yet.", flush=True)
        result["status"] = "market"; save(folder/"workflow.json", result)
        stage("market", ticker, folder, private, 90)
        print("Stage 2: ONE existing desk analysis; captured SEC responses and dated price input.", flush=True)
        result["status"] = "desk_running"; save(folder/"workflow.json", result)
        code = stage("desk", ticker, folder, private, timeout)
        desk = json.loads((folder/"desk_result.json").read_text(encoding="utf-8")) if (folder/"desk_result.json").exists() else {"completed": False, "error": "Desk worker timed out or stopped before saving a completion result"}
        result.update(desk=desk, elapsed_seconds=round(time.monotonic()-started, 2))
        if code or not desk["completed"]:
            result.update(status="live_test_incomplete", exit_code=code)
            save(folder/"workflow.json", result)
            if desk.get("run_folder"):
                failed = json.loads((Path(desk["run_folder"])/"run.json").read_text(encoding="utf-8"))
                if failed.get("failed_part") == "worksheet":
                    recovered = recover_session(folder, expected_ticker=ticker)
                    print("Partial Option 2 report (worksheet incomplete): "+str(recovered), flush=True)
            print("Live test INCOMPLETE. Details: "+str(folder/"workflow.json"), flush=True)
            return 1, folder
        print("Stage 3: supplemental source mapping and Option 2; no analyst rerun.", flush=True)
        prior_cache = os.environ.get("OPTION2_SOURCE_CACHE")
        os.environ["OPTION2_SOURCE_CACHE"] = str(folder/"sec")
        try:
            evidence = supplement(desk["run_folder"], folder)
        finally:
            if prior_cache is None:
                os.environ.pop("OPTION2_SOURCE_CACHE", None)
            else:
                os.environ["OPTION2_SOURCE_CACHE"] = prior_cache
        output = render(desk["run_folder"], folder/"index.html", evidence)
        saved = SavedRun(desk["run_folder"])
        result.update(status="complete", output=str(output), elapsed_seconds=round(time.monotonic()-started, 2), verification_counts=dict(Counter(x.get("mark", "missing") for x in saved.ledger)), verification_total=len(saved.ledger), analyst_recommendation=saved.advisor.get("recommendation"), deciding_metric=saved.advisor.get("deciding_metric"))
        save(folder/"workflow.json", result)
        print("Option 2 report: "+str(output), flush=True)
        print("Elapsed seconds: "+str(result["elapsed_seconds"]), flush=True)
        return 0, folder


def main(argv=None):
    # Reuse the team's existing Windows console fix, commit 852c48c.
    from one_desk import configure_console_output
    configure_console_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticker", type=str.upper)
    parser.add_argument("--env", type=Path, default=ROOT/".env", help="Existing private settings; staged only if the draft .env is absent, then removed")
    parser.add_argument("--timeout-seconds", type=int, default=1200)
    parser.add_argument("--recover-session", type=Path, help="Recover a saved worksheet-blocked analyst report offline; no desk/model/network calls")
    parser.add_argument("--stage", choices=["market", "desk"], help=argparse.SUPPRESS)
    parser.add_argument("--session", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9.\-]{0,14}", args.ticker):
        parser.error("Enter one valid ticker")
    try:
        if args.stage:
            return worker(args)
        if args.recover_session:
            output = recover_session(args.recover_session, expected_ticker=args.ticker)
            print("Partial Option 2 report (worksheet incomplete): "+str(output), flush=True)
            return 0
        code, folder = launch(args.ticker, args.env, args.timeout_seconds)
        return code
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print("Option 2 stopped: "+str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
