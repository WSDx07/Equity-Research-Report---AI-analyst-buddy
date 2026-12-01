"""Orca review bot: rule checks for a pull request or a push.

The checks use only Git and the saved files. They make no model calls and no
network requests.

1. Secrets: no .env file, and no added line that sets a known API key.
2. Market data: warns when a data file that looks like an LSEG export or a
   list of closes is added.
3. Live record: for each new final_report.md under runs/live/, reads the
   release accession and EDGAR acceptance time that the desk wrote in the
   report, compares them with the commit time, and counts the Verifier marks.
4. Tests: reports the result of the offline test suite that the workflow ran.

Usage:
    python scripts/orca_review.py --base BASE_SHA --head HEAD_SHA --out review.md
        [--tests passed|failed|skipped] [--tests-log tests.log]

The exit code is 1 when a check fails, so the GitHub check shows red.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from zoneinfo import ZoneInfo

MARKER = "<!-- orca-review -->"
EASTERN = ZoneInfo("America/New_York")
WINDOW = timedelta(hours=24)

KEY_NAMES = ("PURDUE_API_KEY", "LSEG_APP_KEY", "FINDATA_API_KEY", "OPENAI_API_KEY",
             "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "WRDS_PASSWORD")
KEY_LINE = re.compile(r"\b(" + "|".join(KEY_NAMES) + r")\b\s*[=:]\s*[\"']?([A-Za-z0-9_\-./+]{12,})")
TOKEN = re.compile(r"\b(sk-[A-Za-z0-9_\-]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b")
PLACEHOLDER = re.compile(r"(?i)^(your|replace|change|example|xxx|placeholder|<)")
ENV_ALLOWED = {".env.example", ".env.sample", ".env.template"}

DATA_SUFFIXES = {".csv", ".json", ".parquet", ".xlsx", ".xls", ".tsv"}
MARKET_NAME = re.compile(r"(?i)(lseg|refinitiv|eikon|closes|close_prices|price_bars|bars_)")

ACCEPTANCE = re.compile(r"release accession (\d{18}) \| acceptance (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:[+-]\d{2}:\d{2}|Z))")
WEEK_FOLDER = re.compile(r"^Week (\d{1,2})-(\d{1,2})to(\d{1,2})-(\d{1,2})$")


@dataclass
class Review:
    failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    live_rows: list[list[str]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    tests: str = "skipped"
    tests_tail: str = ""


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stdout


def changed_files(base: str, head: str) -> list[tuple[str, str]]:
    """Return (status, path) for each file that the range adds or changes."""
    rows = []
    for line in git("diff", "--name-status", "--no-renames", f"{base}...{head}").splitlines():
        status, _, path = line.partition("\t")
        if status and path:
            rows.append((status[0], path))
    return rows


def added_lines(base: str, head: str, path: str) -> list[str]:
    diff = git("diff", "--unified=0", "--no-color", f"{base}...{head}", "--", path)
    return [line[1:] for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")]


def check_secrets(review: Review, base: str, head: str, files: list[tuple[str, str]]) -> None:
    for status, path in files:
        if status == "D":
            continue
        name = PurePosixPath(path).name
        if (name == ".env" or name.startswith(".env.")) and name not in ENV_ALLOWED:
            review.failures.append(f"`{path}`: a private settings file must not be committed.")
            continue
        try:
            lines = added_lines(base, head, path)
        except subprocess.CalledProcessError:
            continue
        for number, line in enumerate(lines, 1):
            match = KEY_LINE.search(line)
            if match and not PLACEHOLDER.match(match.group(2)):
                review.failures.append(f"`{path}`: added line {number} sets `{match.group(1)}` to a value. Remove the key and rotate it.")
                break
            if TOKEN.search(line):
                review.failures.append(f"`{path}`: added line {number} contains a token. Remove it and rotate it.")
                break


def check_market_data(review: Review, files: list[tuple[str, str]]) -> None:
    for status, path in files:
        pure = PurePosixPath(path)
        if status == "A" and pure.suffix.lower() in DATA_SUFFIXES and MARKET_NAME.search(pure.name):
            review.warnings.append(f"`{path}`: looks like market data (an LSEG export or a list of closes). "
                                   "Keep licensed price data out of the repository unless the team agreed to it.")


def week_range(folder: str, year: int) -> tuple[date, date] | None:
    match = WEEK_FOLDER.match(folder)
    if not match:
        return None
    m1, d1, m2, d2 = map(int, match.groups())
    start = date(year, m1, d1)
    end = date(year + (1 if m2 < m1 else 0), m2, d2)
    return start, end


def path_added_time(base: str, head: str, path: str) -> datetime | None:
    out = git("log", "--diff-filter=A", "--format=%cI", f"{base}..{head}", "--", path).split()
    return datetime.fromisoformat(out[-1]) if out else None


def first_commit_time(head: str, path: str) -> tuple[datetime | None, str]:
    """Earliest commit that holds this report, following moves and exact copies.

    A report moved or copied into runs/live/ keeps the time of the commit that
    first held it. Returns the time and the short hash.
    """
    found: list[tuple[datetime, str]] = []
    for line in git("log", "--follow", "--format=%cI %h", head, "--", path).splitlines():
        stamp, _, short = line.partition(" ")
        found.append((datetime.fromisoformat(stamp), short))
    blob = git("rev-parse", f"{head}:{path}").strip()
    for line in git("log", "--format=%cI %h", f"--find-object={blob}", head).splitlines():
        stamp, _, short = line.partition(" ")
        found.append((datetime.fromisoformat(stamp), short))
    if not found:
        return None, ""
    return min(found)


def verifier_marks(run_dir: Path) -> Counter | None:
    path = run_dir / "team" / "verifier_output.json"
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    return Counter(mark.lower() for mark in re.findall(r'"mark"\s*:\s*"(\w+)"', text))


def eastern(moment: datetime) -> str:
    local = moment.astimezone(EASTERN)
    return local.strftime("%b %d, %I:%M:%S %p ET").replace(" 0", " ")


def check_live_record(review: Review, base: str, head: str, files: list[tuple[str, str]]) -> None:
    reports = [path for status, path in files
               if status == "A" and path.startswith("runs/live/")
               and PurePosixPath(path).name in {"final_report.md", "report.md"}]
    for path in reports:
        pure = PurePosixPath(path)
        parts = pure.parts
        week, member = (parts[2], parts[3]) if len(parts) > 3 else ("?", "?")
        committed, short = first_commit_time(head, path)
        added = path_added_time(base, head, path)
        if committed and added and added - committed > timedelta(minutes=1):
            review.notes.append(f"`{member}`: the report was first committed in {short} ({eastern(committed)}) "
                                f"and added to `runs/live/` on {eastern(added)}. The table uses the first commit; "
                                "confirm with the instructor that a later move or copy keeps that time.")
        text = git("show", f"{head}:{path}")
        match = ACCEPTANCE.search(text)
        if not match:
            review.live_rows.append([member, f"`{pure.parent.name}`", "not in report", f"{short}, {eastern(committed)}" if committed else "?", "?", "check by hand", "-"])
            review.warnings.append(f"`{path}`: no `release accession ... | acceptance ...` line. Check the 24-hour window by hand against EDGAR.")
            continue
        accession = match.group(1)
        accession = f"{accession[:10]}-{accession[10:12]}-{accession[12:]}"
        accepted = datetime.fromisoformat(match.group(2).replace("Z", "+00:00"))
        if committed is None:
            review.warnings.append(f"`{path}`: could not find the commit that added it.")
            continue
        hours = (committed - accepted).total_seconds() / 3600
        inside = timedelta(0) <= committed - accepted <= WINDOW
        marks = verifier_marks(Path(path).parent)
        if marks is None:
            mark_text = "no verifier_output.json"
        else:
            mark_text = f"{marks.get('correct', 0)} Correct, {marks.get('unsupported', 0)} Unsupported, {marks.get('wrong', 0)} Wrong"
        review.live_rows.append([member, f"8-K {accession}", eastern(accepted), f"{short}, {eastern(committed)}",
                                 f"{hours:.1f}", "yes" if inside else "**NO**", mark_text])
        if not inside:
            review.warnings.append(f"`{path}`: committed {hours:.1f} h after acceptance. It does not count for the 24-hour window.")
        span = week_range(week, accepted.astimezone(EASTERN).year)
        accepted_day = accepted.astimezone(EASTERN).date()
        if span and not span[0] <= accepted_day <= span[1]:
            review.warnings.append(f"`{path}`: the filing was accepted {accepted_day}, outside the folder `{week}`.")
        if marks and marks.get("wrong", 0):
            review.notes.append(f"`{member}`: {marks['wrong']} Wrong mark(s). This does not block the record, but check them before an audit.")


def render(review: Review, title: str) -> str:
    status = "FAIL" if review.failures or review.tests == "failed" else ("check the warnings" if review.warnings else "pass")
    lines = [MARKER, f"## Orca review: {status}", "", f"_{title}_", "",
             "Rule checks only (no model). They do not replace a human review.", ""]
    tests = {"passed": "passed", "failed": "**FAILED**", "skipped": "not run"}[review.tests]
    lines.append(f"- Offline tests: {tests}")
    lines.append(f"- Secrets: {'**' + str(len(review.failures)) + ' problem(s)**' if review.failures else 'none found'}")
    lines.append(f"- Warnings: {len(review.warnings)}")
    if review.failures:
        lines += ["", "### Must fix", *[f"- {item}" for item in review.failures]]
    if review.warnings:
        lines += ["", "### Warnings", *[f"- {item}" for item in review.warnings]]
    if review.live_rows:
        lines += ["", "### Live record", "",
                  "| Member | Filing | EDGAR Accepted | First commit | Hours | Inside 24 h? | Verifier |",
                  "|---|---|---|---|---|---|---|",
                  *["| " + " | ".join(row) + " |" for row in review.live_rows],
                  "", "The commit time is the record. A push after the commit does not change it."]
    if review.notes:
        lines += ["", "### Notes", *[f"- {item}" for item in review.notes]]
    if review.tests == "failed" and review.tests_tail:
        lines += ["", "<details><summary>Test output (last lines)</summary>", "", "```text", review.tests_tail, "```", "", "</details>"]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--tests", choices=["passed", "failed", "skipped"], default="skipped")
    parser.add_argument("--tests-log", type=Path)
    parser.add_argument("--title", default="")
    args = parser.parse_args()

    review = Review(tests=args.tests)
    if args.tests_log and args.tests_log.is_file():
        review.tests_tail = "\n".join(args.tests_log.read_text(encoding="utf-8", errors="replace").splitlines()[-25:])
    files = changed_files(args.base, args.head)
    check_secrets(review, args.base, args.head, files)
    check_market_data(review, files)
    check_live_record(review, args.base, args.head, files)
    title = args.title or f"{len(files)} changed file(s), {args.base[:7]}...{args.head[:7]}"
    args.out.write_text(render(review, title), encoding="utf-8")
    return 1 if review.failures or review.tests == "failed" else 0


if __name__ == "__main__":
    raise SystemExit(main())
