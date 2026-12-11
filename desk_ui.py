"""Local browser interface for the equity research desk."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import uuid
import webbrowser
from decimal import Decimal, InvalidOperation
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt
from equity_desk.plain_errors import explain

ROOT = Path(__file__).resolve().parent
RUNS = (ROOT / "one_desk_runs").resolve()
SPINOFF_RUNS = (ROOT / "spinoff_runs").resolve()
SPINOFF_SCRIPT = ROOT / ".agents" / "skills" / "us-spinoff-seeker" / "scripts" / "seeker.py"
_LSEG_VENV = Path.home() / ".codex" / "venvs" / "us-spinoff-lseg"
LSEG_PYTHON = next((p for p in (_LSEG_VENV / "Scripts" / "python.exe", _LSEG_VENV / "bin" / "python") if p.is_file()), _LSEG_VENV / "missing")
PAGE = ROOT / "desk_ui" / "index.html"
TICKER = re.compile(r"^[A-Z0-9][A-Z0-9.\-]{0,14}$")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
NODES = re.compile(r"^(?:Step \d+ started|Research Analyst|Financial Analyst|Investment Advisor|Strategy Manager|Verifier|Financial Datasets cross-check|Credit desk:|Credit review:|Gathering macro)")
renderer = MarkdownIt("commonmark", {"html": False}).enable("table")
BRIEF_ANCHOR = re.compile(
    r'<a href="([^"]+)" target="_blank" rel="noopener noreferrer">'
    r"Open interactive investor brief</a>\s*<!-- INVESTOR_BRIEF_LINK -->"
)
jobs: dict[str, dict] = {}
lock = threading.Lock()


def render_report(text: str, report_path: Path) -> str:
    """Route relative evidence links through the local run-file endpoint."""
    if report_path.name in {'final_report.md', 'verified_report.md', 'credit_report.md'}:
        from investor_briefs import (OPENING_BLOCK, _load_json, credit_assessment_text,
                                     equity_reading_order, report_opening)
        body = OPENING_BLOCK.sub('', text, count=1)
        if report_path.name == 'credit_report.md':
            assessment = credit_assessment_text(text, _load_json(report_path.parent, 'calculations.json'),
                                                _load_json(report_path.parent, 'financial_flags.json'))
            opening = report_opening(body, 'credit', credit_assessment=assessment)
        else:
            opening = report_opening(body, 'equity')
            body = equity_reading_order(body)
        text = opening + body
    text = BRIEF_ANCHOR.sub(lambda match: f"[Open interactive investor brief]({match.group(1)})", text)
    text = re.sub(r'<!--\s*METRIC_COMMENTARY\b.*?-->', '', text, flags=re.DOTALL)
    text = re.sub(r'(?im)^\s*(?:[-*]\s*)?(?:Insight:\s*)?Unsupported (?:numeric )?claim removed;[^\r\n]*(?:\r?\n|$)', '', text)
    from investor_briefs import heading_below_label, more_below_html
    tokens = renderer.parse(text)
    section_ids = {'investment-recommendation', 'verified-agent-team-report', 'evidence-gaps',
                   'one-desk-report', 'credit-interpretation', 'what-the-filings-show'}
    below, below_labels = [], set()
    for index, token in enumerate(tokens):
        if token.type == 'heading_open':
            heading = tokens[index + 1].content
            slug = heading.casefold().replace(' ', '-')
            if slug in section_ids:
                token.attrSet('id', slug)
                token.attrSet('tabindex', '-1')
                section_ids.remove(slug)
            label = heading_below_label(heading) if token.tag in {'h1', 'h2'} else ''
            if label and label not in below_labels:
                below_labels.add(label)
                if not token.attrGet('id'):
                    token.attrSet('id', 'part-' + re.sub(r'[^a-z0-9]+', '-', heading.casefold()).strip('-'))
                    token.attrSet('tabindex', '-1')
                below.append((token.attrGet('id'), label))
        if token.type != 'table_open':
            continue
        headers = []
        for following in tokens[index + 1:]:
            if following.type == 'thead_close':
                break
            if following.type == 'inline':
                headers.append(following.content.strip().casefold())
        if headers == ['measure', 'result', 'inputs, source and calculation']:
            token.attrSet('class', 'valuation-table')
    for token in tokens:
        for child in token.children or []:
            if child.type != 'link_open':
                continue
            href = child.attrGet('href') or ''
            if href.startswith('#'):
                if child is token.children[0] and token.content.startswith('[Explore the full analysis'):
                    child.attrSet('class', 'report-jump')
                continue
            child.attrSet('target', '_blank')
            child.attrSet('rel', 'noopener noreferrer')
            parsed = urlsplit(href)
            if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith('/'):
                continue
            target = (report_path.parent / unquote(parsed.path)).resolve()
            report_run = report_path.resolve().relative_to(RUNS).parts[0]
            if not target.is_relative_to(RUNS / report_run):
                continue
            relative = target.relative_to(RUNS)
            if len(relative.parts) < 2:
                continue
            child.attrSet('href', '/api/run-files/' + '/'.join(quote(part, safe='') for part in relative.parts))
    rendered = renderer.renderer.render(tokens, renderer.options, {})
    opening = re.search(r'<h2>(?:Investment decision|Credit assessment) at a glance</h2>', rendered)
    if opening and below:
        following = re.compile(r'<h[12][ >]').search(rendered, opening.end())
        at = following.start() if following else len(rendered)
        rendered = rendered[:at] + more_below_html(below) + rendered[at:]
    return rendered


def saved_worksheets() -> list[dict]:
    """List saved joined-desk runs that contain a report and worksheet."""
    result = []
    if not RUNS.is_dir():
        return result
    for run in sorted(RUNS.iterdir(), reverse=True):
        if not run.is_dir() or not run.resolve().is_relative_to(RUNS):
            continue
        report = run / "final_report.md"
        metadata = run / "run.json"
        if report.is_file() and metadata.is_file() and report.resolve().is_relative_to(run.resolve()):
            try:
                record = json.loads(metadata.read_text(encoding="utf-8"))
                worksheet = Path(record["worksheet"]).resolve()
            except (OSError, ValueError, KeyError):
                continue
            if worksheet.is_file() and worksheet.is_relative_to(run.resolve()):
                result.append({"id": run.name, "worksheet": str(worksheet.relative_to(run.resolve()))})
    return result


def saved_worksheet(run_id: str) -> dict:
    matches = [row for row in saved_worksheets() if row['id'] == run_id]
    if not matches:
        raise ValueError('Saved worksheet run not found.')
    run = RUNS / run_id
    report = run / 'final_report.md'
    worksheet = run / matches[0]['worksheet']
    report_text = report.read_text(encoding='utf-8')
    marker = "## Worksheet view\n\n"
    team_report = report_text.split(marker, 1)[0] if marker in report_text else report_text
    return {'report_html': render_report(team_report, report),
            'worksheet_html': render_report(worksheet.read_text(encoding='utf-8'), worksheet),
            'report_path': str(report), 'worksheet_path': str(worksheet)}


def validate_spinoff(payload: dict) -> str:
    if not isinstance(payload, dict):
        raise ValueError("Enter a start date.")
    raw = str(payload.get("start_date", ""))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        raise ValueError("Enter a start date in YYYY-MM-DD format.")
    try:
        day = date.fromisoformat(raw)
    except ValueError:
        raise ValueError("Enter a valid start date.") from None
    if day > date.today():
        raise ValueError("The start date cannot be in the future.")
    return raw


def execute_spinoff(job_id: str, start: str) -> None:
    python = str(LSEG_PYTHON) if LSEG_PYTHON.is_file() else sys.executable
    command = [python, "-u", str(SPINOFF_SCRIPT), "--start", start,
               "--config", str(ROOT / "spinoff_factors.json"), "--env", str(ROOT / ".env"),
               "--output", str(SPINOFF_RUNS)]
    env = os.environ.copy()
    env.update(PYTHONUTF8="1", PYTHONUNBUFFERED="1")
    report_path = None
    last_lines = []
    try:
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        assert process.stdout is not None
        for line in process.stdout:
            clean = ANSI.sub("", line).strip()
            if not clean:
                continue
            last_lines = (last_lines + [clean])[-8:]
            if clean.startswith("Screen report:"):
                report_path = clean.removeprefix("Screen report:").strip()
            else:
                with lock:
                    jobs[job_id]["events"].append(clean[:500])
        if process.wait() != 0:
            raise RuntimeError(" ".join(last_lines[-3:]) or "The spinoff screen stopped.")
        if not report_path:
            raise RuntimeError("The spinoff screen did not save a report.")
        path = Path(report_path).resolve()
        if not path.is_relative_to(SPINOFF_RUNS) or not path.name.startswith("spinoff-screen-") or path.suffix != ".md" or not path.is_file():
            raise RuntimeError("The spinoff report is missing or outside the run folder.")
        report = path.read_text(encoding="utf-8")
        if report.rstrip().splitlines()[-1:] != ["screens, not recommendations"]:
            raise RuntimeError("The spinoff report is incomplete.")
        with lock:
            jobs[job_id].update(status="complete", report_html=renderer.render(report), report_path=str(path))
    except (OSError, RuntimeError, UnicodeError) as exc:
        with lock:
            jobs[job_id].update(status="error", error=explain(str(exc)))


def validate(payload: dict) -> tuple[str, list[str], str | None, str]:
    if not isinstance(payload, dict):
        raise ValueError("Enter a ticker.")
    ticker = str(payload.get("ticker", "")).strip().upper()
    if ticker.casefold() != "screen" and not TICKER.fullmatch(ticker):
        raise ValueError("Enter a valid ticker using letters, numbers, dots or hyphens.")
    raw_peers = str(payload.get("peers", "")).upper().strip()
    peers = [p for p in re.split(r"[\s,]+", raw_peers) if p]
    if len(peers) > 10 or any(not TICKER.fullmatch(p) for p in peers):
        raise ValueError("Enter up to 10 valid peer tickers, separated by commas or spaces.")
    raw_price = str(payload.get("price", "")).strip()
    if raw_price:
        try:
            price = Decimal(raw_price)
            if not price.is_finite() or price <= 0:
                raise ValueError
        except (InvalidOperation, ValueError):
            raise ValueError("Enter a price greater than zero.") from None
    mode = str(payload.get("mode", "equity")).strip().lower()
    if mode not in {"equity", "credit", "equity_credit"}:
        raise ValueError("Choose Equity Research, Credit Desk, or both.")
    if mode == "credit" and ticker.casefold() == "screen":
        raise ValueError("Credit Desk needs one company ticker; it cannot run a screen.")
    return ticker, peers, raw_price or None, mode


def execute(job_id: str, ticker: str, peers: list[str], price: str | None, mode: str = "equity") -> None:
    script = "credit_desk.py" if mode == "credit" else "one_desk.py"
    command = [sys.executable, "-u", str(ROOT / script), ticker]
    if mode == "equity_credit":
        command.append("--include-credit")
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    report_path = None
    last_lines = []
    try:
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
        assert process.stdout is not None
        for line in process.stdout:
            clean = ANSI.sub("", line).strip()
            if not clean:
                continue
            last_lines.append(clean)
            last_lines = last_lines[-16:]
            if NODES.match(clean):
                with lock:
                    jobs[job_id]["events"].append(clean)
            if clean.startswith("Final report:"):
                report_path = clean.removeprefix("Final report:").strip()
            elif clean.startswith("Credit report:"):
                report_path = clean.removeprefix("Credit report:").strip()
        code = process.wait()
        if code != 0:
            raise RuntimeError("The desk stopped before the report was ready. " + " ".join(last_lines[-4:])[:800])
        if not report_path or report_path == "None":
            raise RuntimeError("The desk did not return a verified report. " + " ".join(last_lines[-4:])[:800])
        path = Path(report_path).resolve()
        expected_name = "credit_report.md" if mode == "credit" else "final_report.md"
        if not path.is_relative_to(RUNS) or path.name != expected_name or not path.is_file():
            raise RuntimeError("The reported output file is missing or outside the run folder.")
        report = path.read_text(encoding="utf-8")
        with lock:
            jobs[job_id].update(status="complete", report_html=render_report(report, path), report_path=str(path))
    except (OSError, RuntimeError, UnicodeError) as exc:
        with lock:
            jobs[job_id].update(status="error", error=explain(str(exc)))


def saved_credit_reports() -> list[dict]:
    reports = []
    if RUNS.is_dir():
        for run in sorted(RUNS.iterdir(), reverse=True):
            report = run / "credit_report.md"
            if (run.name.startswith("CREDIT_") and run.is_dir() and run.resolve().is_relative_to(RUNS)
                    and report.is_file() and report.resolve().is_relative_to(run.resolve())):
                reports.append({"id": run.name})
    return reports


def saved_credit_report(run_id: str) -> dict:
    if not re.fullmatch(r"CREDIT_[A-Z0-9.\-]+_\d{4}-\d{2}-\d{2}_.+", run_id):
        raise ValueError("Saved credit report not found.")
    run = (RUNS / run_id).resolve()
    report = run / "credit_report.md"
    if not run.is_relative_to(RUNS) or not report.is_file() or not report.resolve().is_relative_to(run):
        raise ValueError("Saved credit report not found.")
    return {"report_html": render_report(report.read_text(encoding="utf-8"), report), "report_path": str(report)}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status: int, value: dict) -> None:
        data = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            data = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
        elif path in {"/desk-running.gif", "/desk-spiderman.gif", "/desk-cat.gif", "/desk-panel.png"}:
            filename = {"/desk-running.gif": "claude-claude-code.gif", "/desk-spiderman.gif": "spider-man-spider-man-2.gif", "/desk-cat.gif": "cat-clapping-ai-cat-clapping.gif", "/desk-panel.png": "image.png"}[path]
            data = (ROOT / "panel" / filename).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png" if path.endswith(".png") else "image/gif")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif path == "/api/saved-worksheets":
            self.send_json(200, {"runs": saved_worksheets()})
        elif path == "/api/saved-credit-reports":
            self.send_json(200, {"runs": saved_credit_reports()})
        elif path.startswith("/api/saved-credit-reports/"):
            run_id = unquote(path.removeprefix("/api/saved-credit-reports/"))
            try:
                self.send_json(200, saved_credit_report(run_id))
            except (ValueError, OSError, UnicodeError):
                self.send_json(404, {"error": "Saved credit report not found."})
        elif path.startswith("/api/saved-worksheets/"):
            run_id = unquote(path.removeprefix("/api/saved-worksheets/"))
            try:
                self.send_json(200, saved_worksheet(run_id))
            except (ValueError, OSError, UnicodeError):
                self.send_json(404, {"error": "Saved worksheet run not found."})
        elif path.startswith("/api/run-files/"):
            relative = unquote(path.removeprefix("/api/run-files/"))
            parts = Path(relative).parts
            if len(parts) < 2 or any(part in ("..", ".") for part in parts):
                self.send_error(404)
                return
            run = (RUNS / parts[0]).resolve()
            target = (run.joinpath(*parts[1:])).resolve()
            if not run.is_relative_to(RUNS) or not target.is_relative_to(run) or not target.is_file():
                self.send_error(404)
                return
            try:
                data = target.read_bytes()
            except OSError:
                self.send_error(404)
                return
            self.send_response(200)
            is_investor_brief = target.name == "investor_brief.html"
            content_type = "text/html; charset=utf-8" if is_investor_brief else "text/plain; charset=utf-8"
            self.send_header("Content-Type", content_type)
            self.send_header("X-Content-Type-Options", "nosniff")
            if is_investor_brief:
                self.send_header(
                    "Content-Security-Policy",
                    "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                    "img-src 'none'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
                )
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif path.startswith("/api/jobs/"):
            job_id = path.removeprefix("/api/jobs/")
            with lock:
                job = dict(jobs[job_id]) if job_id in jobs else None
            self.send_json(200 if job else 404, job or {"error": "Run not found."})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path not in {"/api/jobs", "/api/report-chat"}:
            self.send_error(404)
            return
        origin = self.headers.get("Origin", "")
        host = self.headers.get("Host", "")
        if origin != "http://" + host or host not in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}:
            self.send_json(403, {"error": "Open the page on this computer to start a run."})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Expected JSON."})
            return
        if self.path == "/api/report-chat":
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if size <= 0 or size > 35000:
                    raise ValueError('The chat request is too large.')
                payload = json.loads(self.rfile.read(size))
                if not isinstance(payload, dict):
                    raise ValueError('The chat request could not be read.')
                from equity_desk.report_chat import answer_report
                result = answer_report(RUNS, ROOT, payload.get('report'), payload.get('question'), payload.get('history'))
                self.send_json(200, result)
            except (ValueError, UnicodeError, json.JSONDecodeError) as exc:
                self.send_json(400, {'error': str(exc)})
            except (RuntimeError, OSError):
                self.send_json(503, {'error': 'The report chat is unavailable. Please try again.'})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0 or size > 4096:
                raise ValueError("Invalid request size.")
            payload = json.loads(self.rfile.read(size))
            args = validate(payload)
            executor = execute
        except (ValueError, UnicodeError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
            return
        job_id = uuid.uuid4().hex
        with lock:
            if any(job["status"] == "running" for job in jobs.values()):
                self.send_json(409, {"error": "A run is already in progress. Wait for it to finish."})
                return
            jobs[job_id] = {"status": "running", "events": []}
        call_args = (job_id, *args)
        if args[-1] == "equity":
            call_args = call_args[:-1]
        threading.Thread(target=executor, args=call_args, daemon=True).start()
        self.send_json(202, {"job_id": job_id})


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    url = "http://127.0.0.1:8765/"
    print(f"Desk page: {url}", flush=True)
    threading.Timer(0.7, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
