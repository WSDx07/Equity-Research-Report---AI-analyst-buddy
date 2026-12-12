"""Run the seeker, equity team, worksheet, and worksheet hook in fixed order."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
from datetime import date, datetime, timedelta
from pathlib import Path

from equity_desk.financial_flags import from_saved_facts, render_financial_flags
from equity_desk.price_fallback import get_bars

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "one_desk_runs"
SPINOFF_RUNS = ROOT / "spinoff_runs"
SEEKER = ROOT / ".agents" / "skills" / "us-spinoff-seeker" / "scripts" / "seeker.py"
WORKSHEET = ROOT / ".agents" / "skills" / "us-spinoff-worksheet" / "scripts" / "run_worksheet.py"
GUARD_DIR = ROOT / ".agents" / "skills" / "us-spinoff-worksheet" / "scripts"
TICKER = re.compile(r"^[A-Z0-9][A-Z0-9.\-]{0,14}$")
STAMP = "%Y-%m-%d_%H-%M-%S_%f_%z"


class PartFailure(RuntimeError):
    pass


class RefusalError(ValueError):
    pass


def configure_console_output() -> None:
    """Keep CLI output Unicode-safe on Windows consoles and redirected streams."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="backslashreplace")


def latest_registry() -> Path | None:
    matches = list(SPINOFF_RUNS.glob("registry-*.json")) if SPINOFF_RUNS.is_dir() else []
    if RUNS.is_dir():
        matches.extend(RUNS.glob("*/seeker/registry-*.json"))
    matches = sorted((path for path in matches if path.is_file()), key=lambda path: path.stat().st_mtime, reverse=True)
    return matches[0] if matches else None


def latest_report(folder: Path) -> Path | None:
    matches = sorted(folder.glob("spinoff-screen-*.md"), key=lambda path: path.stat().st_mtime, reverse=True) if folder.is_dir() else []
    return matches[0] if matches else None


def pick_screen_ticker(report: Path, cache_folder: Path) -> str | None:
    text = report.read_text(encoding="utf-8")
    match = re.search(r"^## In window, ranked[ \t]*\n[ \t]*1\. ([^|\n]+)\s*\|", text, re.M)
    if not match:
        section = re.search(r"^## In window, ranked[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        if section and section.group(1).strip().rstrip(".").strip() == "None established":
            return None
        raise ValueError("The seeker's latest report has no ranked top name and does not state that the screen is empty")
    name = " ".join(match.group(1).split())
    top_line = next(line for line in text.splitlines() if re.match(r"\s*1\. ", line))
    cik_match = re.search(r"\bCIK:\s*(\d{1,10})\b", top_line)
    import requests
    env_values = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1); env_values[key.strip()] = value.strip().strip("\"'")
    user_agent = env_values.get("SEC_USER_AGENT", "").strip()
    if not user_agent:
        raise ValueError("SEC_USER_AGENT is missing from .env")
    ticker_map = cache_folder / "company_tickers.json"
    response = requests.get("https://www.sec.gov/files/company_tickers.json", headers={"User-Agent": user_agent}, timeout=30)
    response.raise_for_status()
    ticker_map.write_text(json.dumps(response.json(), indent=2) + "\n", encoding="utf-8")
    records = json.loads(ticker_map.read_text(encoding="utf-8")).values()
    if cik_match:
        cik = cik_match.group(1).zfill(10)
        matches = [str(row.get("ticker", "")).upper() for row in records
                   if str(row.get("cik_str", "")).zfill(10) == cik]
    else:
        matches = [str(row.get("ticker", "")).upper() for row in records
                   if " ".join(str(row.get("title", "")).split()).casefold() == name.casefold()]
    matches = sorted(set(symbol for symbol in matches if TICKER.fullmatch(symbol)))
    if len(matches) != 1:
        raise ValueError(f"Could not map the top name {name!r} to exactly one SEC ticker")
    return matches[0]


def ticker_from_run(team: Path) -> str:
    facts = json.loads((team / "facts.json").read_text(encoding="utf-8"))
    ticker = str((facts.get("company") or {}).get("ticker", "")).upper()
    if not TICKER.fullmatch(ticker):
        raise ValueError("The saved team run does not contain a valid ticker")
    return ticker


def filing_names(run: Path, team: Path, source_dir: Path | None, seeker_registry: Path | None,
                 seeker_read_log: Path | None) -> list[str]:
    names: dict[str, str] = {}
    facts_path = team / "facts.json"
    if facts_path.is_file():
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
        def fact_accessions(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    if key.casefold() in {"accn", "accession", "accessionnumber", "preferred_10k_accession"}:
                        accession = re.sub(r"\D", "", str(child))
                        if re.fullmatch(r"\d{18,20}", accession):
                            names.setdefault(accession, f"XBRL filing {accession}")
                    fact_accessions(child)
            elif isinstance(value, list):
                for child in value:
                    fact_accessions(child)
        fact_accessions(facts)
    for path in (team.glob("*.txt") if team is not None and team.is_dir() else []):
        match = re.search(r"_(10-K|10-Q|8-K|EX-99\.1|Form 10)_([0-9-]{18,20})\.txt$", path.name, re.I)
        if match:
            accession = re.sub(r"\D", "", match.group(2))
            names[accession] = f"{match.group(1)} {accession}"
    manifest = source_dir / "sources.json" if source_dir else None
    if manifest and manifest.is_file():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for row in data.get("saved_source_documents", []):
            accession = str(row.get("accession", ""))
            if accession:
                compact = re.sub(r"\D", "", accession)
                names[compact] = f"{row.get('form', 'filing')} {compact}"
        release = data.get("live_release") or {}
        if release.get("accession"):
            compact = re.sub(r"\D", "", str(release["accession"]))
            names[compact] = f"{release.get('form', '8-K')} {compact}"
    if seeker_registry and seeker_registry.is_file():
        registry = json.loads(seeker_registry.read_text(encoding="utf-8"))
        def walk(value):
            if isinstance(value, dict):
                url = str(value.get("filing", ""))
                match = re.search(r"/Archives/edgar/data/\d+/(\d{18,20})(?:/|\.)", url)
                if match:
                    accession = match.group(1)
                    names.setdefault(accession, f"SEC filing {accession}")
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(registry)
    if seeker_read_log and seeker_read_log.is_file():
        reads = json.loads(seeker_read_log.read_text(encoding="utf-8"))
        for row in reads.get("filings", []):
            accession = re.sub(r"\D", "", str(row.get("accession", "")))
            if accession:
                names.setdefault(accession, f"SEC filing {accession}")
    return sorted(names.values(), key=str.casefold)


def worksheet_hook(report: Path, worksheet: Path, verified: Path, team: Path, rules: Path,
                   seeker_report: Path | None = None) -> None:
    sys.path.insert(0, str(GUARD_DIR))
    import worksheet_guard
    from investor_briefs import prefix_brief_link, strip_leading_brief_link
    report_text = strip_leading_brief_link(report.read_text(encoding="utf-8"))
    worksheet_text = worksheet.read_text(encoding="utf-8")
    verified_text = prefix_brief_link(verified.read_text(encoding="utf-8"), "team")
    marker = "## Worksheet view\n\n"
    if marker not in report_text:
        raise ValueError("Final report does not contain the worksheet view")
    worksheet_view = report_text.split(marker, 1)[1]
    if verified_text not in report_text:
        raise ValueError("Final report does not contain the team's verified report")
    if not report_text.startswith("Filings read: "):
        raise ValueError("Final report first line must name the filings read")
    if seeker_report is not None:
        screen_text = seeker_report.read_text(encoding="utf-8")
        if screen_text.rstrip().splitlines()[-1:] != ["screens, not recommendations"]:
            raise ValueError("Seeker output failed its report-end check")
    issues = worksheet_guard.validate_worksheet(worksheet, run=team, rules_path=rules)
    if issues:
        raise ValueError("Worksheet hook: " + "; ".join(issues[:8]))
    # The final-report hook checks the copied worksheet section with the same
    # guard used for the standalone skill output.
    with (team / "final_report_worksheet_check.md").open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(worksheet_view)
    try:
        issues = worksheet_guard.validate_worksheet(team / "final_report_worksheet_check.md", run=team, rules_path=rules)
    finally:
        (team / "final_report_worksheet_check.md").unlink(missing_ok=True)
    if worksheet_view != worksheet_text:
        if issues:
            issue = issues[0]
            local_line_match = re.match(r"line\s+(\d+):", issue)
            local_line = int(local_line_match.group(1)) if local_line_match else 1
            lines = worksheet_view.splitlines()
            line_text = lines[local_line - 1] if 0 < local_line <= len(lines) else ""
            marker_match = worksheet_guard.MARKER.search(line_text)
            fields = worksheet_guard.parse_marker(marker_match.group(2)) if marker_match else {}
            amount_values = worksheet_guard.visible_numbers(line_text)
            amount = amount_values[0] if amount_values else "amount"
            filing = fields.get("file") or fields.get("source_file") or fields.get("filing") or "saved worksheet"
            filing = Path(filing).name
            section = fields.get("section") or "worksheet view"
            body_start = report_text.index(marker) + len(marker)
            report_line = report_text[:body_start].count("\n") + local_line
            raise RefusalError(f"refused: line {report_line}, {amount} is not in {filing}, {section}")
        raise RefusalError("refused: final report worksheet view differs from the saved worksheet output")
    if issues:
        raise ValueError("Final report hook: " + "; ".join(issues[:8]))


def empty_screen_hook(report: Path, seeker_report: Path, filings_read: list[str]) -> None:
    screen_text = seeker_report.read_text(encoding="utf-8")
    if screen_text.rstrip().splitlines()[-1:] != ["screens, not recommendations"]:
        raise ValueError("Seeker output failed its report-end check")
    from investor_briefs import strip_leading_brief_link
    report_text = strip_leading_brief_link(report.read_text(encoding="utf-8"))
    if not report_text.startswith("Filings read: " + (", ".join(filings_read) if filings_read else "none identified") + "\n"):
        raise ValueError("Empty-screen report does not list the filings read")
    marker = "## Seeker report\n\n"
    if marker not in report_text or report_text.split(marker, 1)[1] != screen_text:
        raise ValueError("Empty-screen report does not contain the exact saved seeker output")
    for stage in ("Pick", "Agent team", "Worksheet"):
        if f"## {stage}\n\nNot applicable" not in report_text:
            raise ValueError(f"Empty-screen report does not mark {stage} as not applicable")


def write_report_card(run_dir: Path, metadata: dict) -> Path:
    """Render the saved-run visual summary beside the run's reports."""
    from equity_desk.report_card import generate_report_card

    output = (run_dir / "report_card.png").resolve()
    metadata["report_card"] = str(output)
    metadata["report_card_html"] = str((run_dir / "report_card.html").resolve())
    metadata.pop("report_card_error", None)
    try:
        return generate_report_card(run_dir, metadata)
    except Exception as exc:
        metadata["report_card_error"] = f"{type(exc).__name__}: {exc}"
        raise


def finish_empty_screen_run(run_dir: Path, metadata: dict | None = None) -> Path:
    """Finish a saved empty screen from local files, without calling the seeker."""
    run_dir = run_dir.resolve()
    if not run_dir.is_dir() or not run_dir.is_relative_to(RUNS.resolve()):
        raise ValueError("Empty-screen run must be inside one_desk_runs")
    run_json = run_dir / "run.json"
    if metadata is None:
        metadata = json.loads(run_json.read_text(encoding="utf-8"))
    if metadata.get("input", "").casefold() != "screen":
        raise ValueError("Saved run input is not screen")
    seek_dir = run_dir / "seeker"
    report = latest_report(seek_dir)
    registries = sorted(seek_dir.glob("registry-*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    registry = registries[0] if registries else None
    filing_log = seek_dir / "filing_reads.json"
    if report is None or registry is None or not filing_log.is_file():
        raise ValueError("Saved screen needs its seeker report, registry, and filing_reads.json")
    if pick_screen_ticker(report, seek_dir) is not None:
        raise ValueError("Saved screen has a ranked ticker; it cannot use the empty-screen completion path")
    json.loads(filing_log.read_text(encoding="utf-8"))

    parts = metadata.setdefault("parts", [])
    for name in ("pick", "agent team", "worksheet"):
        part = next((row for row in parts if row.get("part") == name), None)
        if part is None:
            part = {"part": name, "seconds": 0.0}
            parts.append(part)
        part["status"] = "not applicable"
    (run_dir / "pick.json").write_text(json.dumps({
        "status": "not applicable",
        "reason": "The seeker's report has no ranked top name.",
    }, indent=2) + "\n", encoding="utf-8")

    filings_read = filing_names(run_dir, run_dir, None, registry, filing_log)
    final_report = run_dir / "final_report.md"
    final_text = (
        "Filings read: " + (", ".join(filings_read) if filings_read else "none identified") +
        "\n\n# One Desk report\n\n"
        "The seeker completed, but its report has no ranked top name. "
        "No ticker was available for the ticker-dependent stages.\n\n"
        "## Pick\n\nNot applicable. The screen has no ranked top name.\n\n"
        "## Agent team\n\nNot applicable. No ticker was selected.\n\n"
        "## Worksheet\n\nNot applicable. No agent-team run exists without a selected ticker.\n\n"
        "## Seeker report\n\n" + report.read_text(encoding="utf-8")
    )
    from investor_briefs import with_equity_opening
    final_report.write_text(with_equity_opening(final_text), encoding="utf-8")

    started = time.perf_counter()
    empty_screen_hook(final_report, report, filings_read)
    from investor_briefs import generate_investor_brief
    brief = generate_investor_brief(final_report, kind="one-desk", data_dirs=[run_dir])
    elapsed = time.perf_counter() - started
    hook_part = next((row for row in parts if row.get("part") == "hook"), None)
    if hook_part is None:
        parts.append({"part": "hook", "seconds": round(elapsed, 2)})
    else:
        hook_part["seconds"] = round(elapsed, 2)
    metadata.update(
        ticker=None,
        empty_screen=True,
        report=str(final_report.resolve()),
        investor_brief=str(brief.resolve()),
        seeker_report=str(report.resolve()),
        filings_read=filings_read,
        run_dir=str(run_dir),
    )
    for key in ("error", "failed_part", "failed_part_seconds", "traceback"):
        metadata.pop(key, None)
    try:
        write_report_card(run_dir, metadata)
    except Exception as exc:
        print(f"Report card: not made ({type(exc).__name__}: {exc}). The report is complete.", flush=True)
    run_json.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print("Hook: passed on saved seeker output and final report", flush=True)
    print(f"Final report: {final_report.resolve()}", flush=True)
    print(f"Part hook: {elapsed:.2f} seconds", flush=True)
    return final_report


def run_command(label: str, command: list[str], *, cwd: Path = ROOT, env: dict | None = None, announce: bool = True) -> tuple[str, float]:
    started = time.perf_counter()
    try:
        chunks: list[str] = []
        child_env = (os.environ if env is None else env).copy()
        child_env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        proc = subprocess.Popen(
            command,
            cwd=cwd,
            env=child_env,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            chunks.append(line)
            print(line, end="", flush=True)
        proc.stdout.close()
        return_code = proc.wait()
        output = "".join(chunks)
        if return_code:
            raise RuntimeError(f"exit code {proc.returncode}; {output.strip().splitlines()[-1] if output.strip() else 'no error output'}")
        elapsed = time.perf_counter() - started
        if announce:
            print(f"Part {label}: {elapsed:.2f} seconds", flush=True)
        return output, elapsed
    except Exception as exc:
        elapsed = time.perf_counter() - started
        print(f"FAILED part {label}: {type(exc).__name__}: {exc}", flush=True)
        print(f"Part {label}: {elapsed:.2f} seconds", flush=True)
        raise PartFailure(f"{label}: {type(exc).__name__}: {exc}") from exc


def model_in_use() -> str:
    """The model every Purdue call in this run uses: PURDUE_MODEL in .env, or the desk default."""
    from dotenv import dotenv_values
    return (dotenv_values(ROOT / ".env").get("PURDUE_MODEL") or "").strip() or "gpt-oss:120b"


def run(ticker_arg: str, screen_start: str | None, include_credit: bool = False, credit_rating_file: str | None = None, competitor: str | None = None) -> Path:
    started_at = datetime.now().astimezone()
    stamp = started_at.strftime(STAMP)
    screen = ticker_arg.casefold() == "screen"
    folder_name = f"SCREEN_{stamp}" if screen else f"{ticker_arg.upper()}_{stamp}"
    run_dir = RUNS / folder_name
    run_dir.mkdir(parents=True, exist_ok=False)
    metadata = {"started_at": started_at.isoformat(), "input": ticker_arg, "parts": [], "run_dir": str(run_dir.resolve()),
                "model": model_in_use(), "model_provider": "Purdue GenAI Studio"}
    registry = None
    seeker_report = None
    seeker_read_log = None
    current_part = "seeker" if screen else "pick"
    part_started = time.perf_counter()
    try:
        if screen:
            seek_dir = run_dir / "seeker"
            seek_dir.mkdir()
            config = json.loads((ROOT / "spinoff_factors.json").read_text(encoding="utf-8"))
            start_date = date.fromisoformat(screen_start) if screen_start else date.today() - timedelta(days=int(config["window_days"]))
            venv = Path.home() / ".codex" / "venvs" / "us-spinoff-lseg"
            python = next((p for p in (venv / "Scripts" / "python.exe", venv / "bin" / "python") if p.is_file()), venv / "missing")
            seeker_python = str(python) if python.is_file() else sys.executable
            seek_output, elapsed = run_command("seeker", [seeker_python, "-u", str(SEEKER), "--start", start_date.isoformat(),
                "--config", str(ROOT / "spinoff_factors.json"), "--env", str(ROOT / ".env"), "--output", str(seek_dir)], announce=False)
            report_match = re.findall(r"^Screen report:\s*(.+?)\s*$", seek_output, re.M)
            registry_match = re.findall(r"^Fact registry:\s*(.+?)\s*$", seek_output, re.M)
            if len(report_match) != 1 or len(registry_match) != 1:
                print("FAILED part seeker: runner did not identify one report and one registry", flush=True)
                print(f"Part seeker: {elapsed:.2f} seconds", flush=True)
                raise PartFailure("seeker did not identify one report and one registry")
            report = Path(report_match[0]).resolve()
            seeker_report = report
            registry = Path(registry_match[0]).resolve()
            seeker_read_log = seek_dir / "filing_reads.json"
            if (not report.is_file() or not registry.is_file() or not seeker_read_log.is_file()
                    or not report.is_relative_to(seek_dir.resolve()) or not registry.is_relative_to(seek_dir.resolve())):
                print("FAILED part seeker: report, registry, or filing-read log is missing or outside the run folder", flush=True)
                print(f"Part seeker: {elapsed:.2f} seconds", flush=True)
                raise PartFailure("seeker report, registry, or filing-read log is invalid")
            try:
                json.loads(seeker_read_log.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                print(f"FAILED part seeker: invalid filing-read log: {exc}", flush=True)
                print(f"Part seeker: {elapsed:.2f} seconds", flush=True)
                raise PartFailure(f"seeker filing-read log is invalid: {exc}") from exc
            metadata["parts"].append({"part": "seeker", "seconds": round(elapsed, 2)})
            print(f"Part seeker: {elapsed:.2f} seconds", flush=True)
            current_part = "pick"
            part_started = time.perf_counter()
            try:
                picked = pick_screen_ticker(report, run_dir / "seeker")
                elapsed = time.perf_counter() - part_started
            except Exception as exc:
                elapsed = time.perf_counter() - part_started
                print(f"FAILED part pick: {type(exc).__name__}: {exc}", flush=True)
                print(f"Part pick: {elapsed:.2f} seconds", flush=True)
                raise PartFailure(f"pick: {type(exc).__name__}: {exc}") from exc
            if picked is None:
                metadata["parts"].append({"part": "pick", "seconds": round(elapsed, 2), "status": "not applicable"})
                print("Part pick: not applicable (screen has no ranked name)", flush=True)
                print(f"Part pick: {elapsed:.2f} seconds", flush=True)

                for label in ("agent team", "worksheet"):
                    skipped = 0.0
                    metadata["parts"].append({"part": label, "seconds": skipped, "status": "not applicable"})
                    print(f"Part {label}: not applicable (no ticker was selected)", flush=True)
                    print(f"Part {label}: {skipped:.2f} seconds", flush=True)
                try:
                    current_part = "hook"
                    part_started = time.perf_counter()
                    report_path = finish_empty_screen_run(run_dir, metadata)
                except Exception as exc:
                    elapsed = time.perf_counter() - part_started
                    print(f"FAILED part {current_part}: {type(exc).__name__}: {exc}", flush=True)
                    print(f"Part {current_part}: {elapsed:.2f} seconds", flush=True)
                    raise
                return report_path
            metadata["parts"].append({"part": "pick", "seconds": round(elapsed, 2), "ticker": picked})
            final_dir = RUNS / f"{picked}_{stamp}"
            run_dir.rename(final_dir)
            run_dir = final_dir
            registry = run_dir / "seeker" / registry.name
            seeker_report = run_dir / "seeker" / report.name
            seeker_read_log = run_dir / "seeker" / "filing_reads.json"
            ticker = picked
            print(f"Part pick: {elapsed:.2f} seconds", flush=True)
        else:
            ticker = ticker_arg.upper()
            if not TICKER.fullmatch(ticker):
                raise ValueError("Enter a valid ticker or the word screen")
            latest = latest_registry()
            if latest:
                (run_dir / "seeker").mkdir()
                registry = run_dir / "seeker" / latest.name
                shutil.copyfile(latest, registry)
            else:
                registry = None
            started_pick = time.perf_counter()
            elapsed = time.perf_counter() - started_pick
            metadata["parts"].append({"part": "pick", "seconds": round(elapsed, 2), "ticker": ticker})
            print(f"Part seeker: not applicable", flush=True)
            print(f"Part seeker: 0.00 seconds", flush=True)
            print(f"Part pick: {elapsed:.2f} seconds", flush=True)

        team = run_dir / "team"
        current_part = "agent team"
        part_started = time.perf_counter()
        env = os.environ.copy(); env.update(PYTHONUTF8="1", PYTHONUNBUFFERED="1")
        team_args = [sys.executable, "-u", str(ROOT / "desk_flow.py"), ticker, "--run-dir", str(team)]
        team_output, elapsed = run_command("agent team", team_args, env=env)
        metadata["parts"].append({"part": "agent team", "seconds": round(elapsed, 2)})
        verified_matches = re.findall(r"^Verified report:\s*(.+?)\s*$", team_output, re.M)
        verified = Path(verified_matches[-1]).resolve() if verified_matches else team / "verified_report.md"
        if not verified.is_file() or not verified.resolve().is_relative_to(team.resolve()):
            raise RuntimeError("agent team did not save a verified report inside the run folder")
        ticker = ticker_from_run(team)

        if registry is None or not registry.is_file():
            registry = run_dir / "seeker_registry.json"
            registry.write_text("{}\n", encoding="utf-8")
        current_part = "worksheet"
        part_started = time.perf_counter()
        saved_facts = json.loads((team / 'facts.json').read_text(encoding='utf-8'))
        company = saved_facts.get('company') or {}
        price_file = (get_bars(ROOT, ticker, str(company['cik']), saved_facts['as_of'])
                      if company.get('cik') and saved_facts.get('as_of') else None)
        worksheet_args = [sys.executable, "-u", str(WORKSHEET), "--run", str(team),
            "--registry", str(registry), "--env", str(ROOT / ".env"),
            "--rules", str(ROOT / "docs" / "lab07_worksheet_rules.md"), '--shares-fallback']
        if price_file:
            worksheet_args += ['--bars', str(price_file)]
        worksheet_out, elapsed = run_command("worksheet", worksheet_args)
        metadata["parts"].append({"part": "worksheet", "seconds": round(elapsed, 2)})
        worksheet_matches = re.findall(r"^Worksheet:\s*(.+?)\s*$", worksheet_out, re.M)
        if len(worksheet_matches) != 1:
            raise RuntimeError("worksheet runner did not identify exactly one saved worksheet")
        worksheet = Path(worksheet_matches[0]).resolve()
        if not worksheet.is_file() or not worksheet.resolve().is_relative_to(team.resolve()):
            raise RuntimeError("worksheet output is outside the saved team run")
        source_dirs = sorted(team.glob("worksheet_sources_*"), key=lambda path: path.stat().st_mtime, reverse=True)
        source_dir = source_dirs[0] if source_dirs else None

        cik = str((json.loads((team / "facts.json").read_text(encoding="utf-8")).get("company") or {}).get("cik", "")).zfill(10)
        registry_data = json.loads(registry.read_text(encoding="utf-8"))
        if cik not in registry_data:
            print("Spinoff parts: not applicable (ticker is not in the seeker's registry)", flush=True)
        filing_list = filing_names(run_dir, team, source_dir, registry if registry.is_file() else None,
                                   seeker_read_log)
        first_line = "Filings read: " + (", ".join(filing_list) if filing_list else "none identified")
        report_path = run_dir / "final_report.md"
        financial_flags = from_saved_facts(team / "facts.json", source_file="team/facts.json")
        (team / "financial_flags.json").write_text(json.dumps(financial_flags, indent=2) + "\n", encoding="utf-8")
        five_year_section = ""
        if (team / "five_year.json").is_file():
            from equity_desk.five_year import render_markdown as render_five_year
            five_year_data = None
            try:
                five_year_data = json.loads((team / "five_year.json").read_text(encoding="utf-8"))
                five_year_section = render_five_year(five_year_data) + "\n"
            except (ValueError, KeyError, TypeError) as exc:
                five_year_data = None
                five_year_section = f"## Five-year history\n\nUnavailable: the saved table could not be read ({type(exc).__name__}).\n\n"
            if five_year_data and five_year_data.get("fiscal_year_ends"):
                print("Writing the five-year trend note...", flush=True)
                from dotenv import dotenv_values
                from equity_desk.five_year_note import render_markdown as render_note, write_note
                note = write_note(five_year_data, dotenv_values(ROOT / ".env"), team)
                five_year_section = five_year_section.replace("## Five-year history\n\n", "## Five-year history\n\n" + render_note(note), 1)
        from equity_desk.macro_news import build as build_macro_news
        company_facts = json.loads((team / "facts.json").read_text(encoding="utf-8"))
        company = company_facts.get("company") or {}
        baseline = verified.read_text(encoding="utf-8")
        if company.get("name") and company.get("cik"):
            print("Gathering macro and company-development evidence...", flush=True)
            macro_section = build_macro_news(run_dir, company, company_facts.get("as_of") or date.today().isoformat(), baseline, "equity")
        else:
            macro_section = "## Macro conditions, company developments, and decision impact\n\nUnavailable: company identity is incomplete; the existing decision is unchanged.\n"
        from investor_briefs import prefix_brief_link
        credit_section = ""
        if include_credit:
            current_part = "credit desk"
            part_started = time.perf_counter()
            from credit_desk import run as run_credit
            credit_options = {}
            if credit_rating_file:
                credit_options['rating_file'] = credit_rating_file
            if competitor:
                credit_options['competitor'] = competitor
            credit_report = run_credit(ticker, run_dir=run_dir / "credit", **credit_options)
            metadata["parts"].append({"part": "credit desk", "seconds": round(time.perf_counter() - part_started, 2)})
            credit_text = credit_report.read_text(encoding="utf-8")
            credit_text = re.sub(r'\]\((<?)(?!https?://|#)([^)>]+)(>?)\)', r'](\1credit/\2\3)', credit_text)
            credit_text = prefix_brief_link(credit_text, "credit")
            credit_section = "\n## Credit Challenge Desk\n\n" + credit_text + "\n"
        verified_text = prefix_brief_link(verified.read_text(encoding="utf-8"), "team")
        from investor_briefs import with_equity_opening, _price_inputs, _worksheet_rules
        worksheet_text = worksheet.read_text(encoding="utf-8")
        price_data = _price_inputs(worksheet_text, _worksheet_rules()) or {}
        worksheet_notice = ("\n## Worksheet valuation needs review\n\nThe worksheet judgment says a low-case value was not computed, but the calculations show an estimate. The estimate uses a historical share-count proxy. Review this conflict before relying on the value.\n" if price_data.get('judgment_conflict') else "")
        final_text = first_line + "\n\n# Verified agent-team report\n\n" + verified_text.rstrip() + "\n\n" + render_financial_flags(financial_flags) + "\n" + five_year_section + macro_section + credit_section + worksheet_notice + "\n## Worksheet view\n\n" + worksheet_text
        report_path.write_text(with_equity_opening(final_text), encoding="utf-8")
        current_part = "hook"
        hook_started = time.perf_counter()
        part_started = hook_started
        try:
                    worksheet_hook(report_path, worksheet, verified, team, ROOT / "docs" / "lab07_worksheet_rules.md", seeker_report)
        except Exception as exc:
            elapsed = time.perf_counter() - hook_started
            print(f"FAILED part hook: {type(exc).__name__}: {exc}", flush=True)
            print(f"Part hook: {elapsed:.2f} seconds", flush=True)
            raise
        elapsed = time.perf_counter() - hook_started
        metadata["parts"].append({"part": "hook", "seconds": round(elapsed, 2)})
        from investor_briefs import generate_investor_brief
        brief = generate_investor_brief(report_path, kind="one-desk", data_dirs=[team, run_dir / "credit"])
        print(f"Final report: {report_path.resolve()}", flush=True)
        print(f"Investor brief: {brief.resolve()}", flush=True)
        print("Hook: passed on worksheet output and final report", flush=True)
        print(f"Part hook: {elapsed:.2f} seconds", flush=True)
        metadata.update(ticker=ticker, report=str(report_path.resolve()), verified_report=str(verified), worksheet=str(worksheet),
                        seeker_report=str(seeker_report) if seeker_report else None, filings_read=filing_list,
                        investor_brief=str(brief.resolve()))
        try:
            write_report_card(run_dir, metadata)
        except Exception as exc:
            # The picture is optional: the report and the brief are already complete.
            print(f"Report card: not made ({type(exc).__name__}: {exc}). The report and the brief are complete.", flush=True)
        (run_dir / "run.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        return report_path
    except Exception as exc:
        metadata["error"] = f"{type(exc).__name__}: {exc}"
        metadata["failed_part"] = current_part
        metadata["failed_part_seconds"] = round(time.perf_counter() - part_started, 2)
        metadata["traceback"] = traceback.format_exc()
        metadata["run_dir"] = str(run_dir.resolve())
        if not metadata.get("report_card_error"):
            try:
                write_report_card(run_dir, metadata)
            except Exception:
                pass
        (run_dir / "run.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        if not isinstance(exc, PartFailure):
            elapsed = time.perf_counter() - part_started
            print(f"FAILED part {current_part}: {type(exc).__name__}: {exc}", flush=True)
            print(f"Part {current_part}: {elapsed:.2f} seconds", flush=True)
        raise


def replay(run_dir: Path) -> Path:
    run_dir = run_dir.resolve()
    if not run_dir.is_dir() or not run_dir.is_relative_to(RUNS.resolve()):
        raise ValueError("Replay folder must be a saved one_desk_runs folder")
    metadata = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    if metadata.get("empty_screen"):
        report = Path(metadata["report"]).resolve()
        seeker_report = Path(metadata["seeker_report"]).resolve()
        for label, path in (("report", report), ("seeker report", seeker_report)):
            if not path.is_file() or not path.is_relative_to(run_dir):
                raise ValueError(f"Saved {label} is missing or outside the replay folder")
        started = time.perf_counter()
        try:
            empty_screen_hook(report, seeker_report, metadata.get("filings_read", []))
        except Exception as exc:
            elapsed = time.perf_counter() - started
            print(f"FAILED part hook: {type(exc).__name__}: {exc}", flush=True)
            print(f"Part hook: {elapsed:.2f} seconds", flush=True)
            raise
        elapsed = time.perf_counter() - started
        print("Hook: passed on saved seeker output and final report", flush=True)
        print(f"Final report: {report}", flush=True)
        print(report.read_text(encoding="utf-8"), end="", flush=True)
        print(f"Part hook: {elapsed:.2f} seconds", flush=True)
        return report
    report = Path(metadata["report"])
    worksheet = Path(metadata["worksheet"])
    verified = Path(metadata["verified_report"])
    seeker_report = Path(metadata["seeker_report"]) if metadata.get("seeker_report") else None
    team = verified.parent
    for label, path in (("report", report), ("worksheet", worksheet), ("verified report", verified)):
        resolved = path.resolve()
        if not resolved.is_file() or not resolved.is_relative_to(run_dir):
            raise ValueError(f"Saved {label} is missing or outside the replay folder")
    if seeker_report is not None and (not seeker_report.is_file() or not seeker_report.resolve().is_relative_to(run_dir)):
        raise ValueError("Saved seeker report is missing or outside the replay folder")
    started = time.perf_counter()
    try:
        worksheet_hook(report, worksheet, verified, team, ROOT / "docs" / "lab07_worksheet_rules.md", seeker_report)
    except Exception as exc:
        elapsed = time.perf_counter() - started
        print(f"FAILED part hook: {type(exc).__name__}: {exc}", flush=True)
        print(f"Part hook: {elapsed:.2f} seconds", flush=True)
        raise
    elapsed = time.perf_counter() - started
    print("Hook: passed on saved worksheet output and final report", flush=True)
    print(f"Final report: {report}", flush=True)
    print(report.read_text(encoding="utf-8"), end="", flush=True)
    print(f"Part hook: {elapsed:.2f} seconds", flush=True)
    return report


def check_report_copy(report_copy: Path) -> None:
    report_copy = report_copy.resolve()
    run_dir = report_copy.parent
    if not run_dir.is_dir() or not run_dir.is_relative_to(RUNS.resolve()):
        raise ValueError("Report copy must be inside a saved one_desk_runs folder")
    metadata = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    original = Path(metadata.get("report", "")).resolve()
    if report_copy == original:
        raise ValueError("--check-copy requires a separate copy of final_report.md")
    if not report_copy.is_file():
        raise ValueError("Report copy does not exist")
    if metadata.get("empty_screen"):
        seeker_report = Path(metadata["seeker_report"]).resolve()
        if not seeker_report.is_file() or not seeker_report.is_relative_to(run_dir):
            raise ValueError("Saved seeker report is missing or outside the run folder")
        empty_screen_hook(report_copy, seeker_report, metadata.get("filings_read", []))
        return
    worksheet = Path(metadata["worksheet"]).resolve()
    verified = Path(metadata["verified_report"]).resolve()
    for label, path in (("worksheet", worksheet), ("verified report", verified)):
        if not path.is_file() or not path.is_relative_to(run_dir):
            raise ValueError(f"Saved {label} is missing or outside the run folder")
    seeker_report = Path(metadata["seeker_report"]).resolve() if metadata.get("seeker_report") else None
    worksheet_hook(report_copy, worksheet, verified, verified.parent, ROOT / "docs" / "lab07_worksheet_rules.md", seeker_report)
    print("Hook: passed on report copy")


def main() -> int:
    configure_console_output()
    argv = sys.argv[1:]
    if argv and argv[0].casefold() == "bond":
        parser = argparse.ArgumentParser(description="Build a sourced issuer bond repayment-risk report.")
        parser.add_argument("mode", choices=["bond"])
        parser.add_argument("ticker", help="Issuer SEC ticker symbol")
        args = parser.parse_args(argv)
        try:
            from bond_risk import run as run_bond_risk
            if not TICKER.fullmatch(args.ticker.upper()):
                parser.error("ticker must use letters, numbers, dots, or hyphens")
            path = run_bond_risk(args.ticker.upper())
            print(f"Bond risk report: {path}", flush=True)
            return 0
        except Exception as exc:
            print(f"Bond risk run failed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
            return 1
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticker", nargs="?", help="Ticker or screen")
    parser.add_argument("--screen-start", help="Start date for the screen; defaults to the configured window")
    parser.add_argument("--include-credit", action="store_true", help="Include the preliminary Credit Challenge Desk")
    parser.add_argument("--credit-rating-file", help="JSON record for a public agency issuer-rating action")
    parser.add_argument("--competitor", help="Optional competitor ticker for the credit review")
    parser.add_argument("--replay", type=Path, help="Replay hook checks for a saved run without fetching")
    parser.add_argument("--check-copy", type=Path, help="Run the hook on a copied final report inside its saved run folder")
    parser.add_argument("--finish-empty-screen", type=Path, help="Finish a saved empty screen from its local seeker files")
    args = parser.parse_args()
    try:
        if args.credit_rating_file and not args.include_credit:
            parser.error("--credit-rating-file requires --include-credit")
        if args.competitor and not args.include_credit:
            parser.error("--competitor requires --include-credit")
        if args.include_credit and (args.replay or args.check_copy or args.finish_empty_screen):
            parser.error("--include-credit is only valid for a new run")
        if args.check_copy:
            if args.ticker or args.screen_start or args.replay or args.finish_empty_screen:
                parser.error("--check-copy cannot be combined with run options")
            check_report_copy(args.check_copy)
        elif args.replay:
            if args.ticker or args.screen_start or args.finish_empty_screen:
                parser.error("--replay cannot be combined with run options")
            replay(args.replay)
        elif args.finish_empty_screen:
            if args.ticker or args.screen_start:
                parser.error("--finish-empty-screen cannot be combined with run options")
            finish_empty_screen_run(args.finish_empty_screen)
        else:
            if not args.ticker:
                parser.error("ticker or screen is required unless --replay is used")
            if args.ticker.casefold() != "screen" and not TICKER.fullmatch(args.ticker.upper()):
                parser.error("ticker must use letters, numbers, dots, or hyphens")
            if args.include_credit:
                if args.competitor:
                    run(args.ticker, args.screen_start, include_credit=True, credit_rating_file=args.credit_rating_file, competitor=args.competitor)
                elif args.credit_rating_file:
                    run(args.ticker, args.screen_start, include_credit=True, credit_rating_file=args.credit_rating_file)
                else:
                    run(args.ticker, args.screen_start, include_credit=True)
            else:
                run(args.ticker, args.screen_start)
    except RefusalError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
