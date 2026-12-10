"""Render a separate, offline Option 2 report from one completed equity run.

No desk imports, network access, model calls, or writes to input artifacts.
"""
from __future__ import annotations

import argparse
import calendar
import hashlib
import html
import json
import re
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "ui_drafts" / "option2_renderer"
REFERENCE = ROOT / "ui_drafts" / "samuel_option2"
MISSING = "Unavailable"


def esc(value):
    return html.escape(str(value), quote=True)


def number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        result = Decimal(str(value).replace(",", "").strip())
        return result if result.is_finite() else None
    except InvalidOperation:
        return None


def iso(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def safe_url(value):
    value = str(value or "")
    try:
        parts = urlsplit(value)
        return value if parts.scheme in {"https", "http"} and parts.hostname and not any(c.isspace() or ord(c) < 32 for c in value) else None
    except ValueError:
        return None


def link(url, label):
    url = safe_url(url)
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>' if url else esc(label)


def json_script(value):
    return json.dumps(value, ensure_ascii=False, default=str).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def markdown(text):
    """Escape raw HTML; keep only HTTP(S)/fragment link destinations; no images."""
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    def open_link(tokens, idx, options, env):
        token = tokens[idx]
        href = token.attrGet("href") or ""
        if not safe_url(href) and not re.fullmatch(r"#[A-Za-z][\w-]*", href):
            token.attrSet("href", "#report-unresolved-links")
            token.attrSet("title", "Local or unsupported source link: see original report text")
        elif safe_url(href):
            token.attrSet("target", "_blank")
            token.attrSet("rel", "noopener noreferrer")
        return md.renderer.renderToken(tokens, idx, options, env)
    md.renderer.rules["link_open"] = open_link
    md.renderer.rules["image"] = lambda tokens, idx, options, env: esc(tokens[idx].content)
    # Link plain source URLs without interpreting arbitrary HTML from a report.
    tokens = md.parse(text)
    for token in tokens:
        if token.type == "inline" and token.children:
            inside_link = False
            children = []
            for child in token.children:
                if child.type == "link_open":
                    inside_link = True
                if child.type == "text" and not inside_link:
                    from markdown_it.token import Token
                    cursor = 0
                    for match in re.finditer(r'https?://[^\s<>"\]]+', child.content):
                        url = match.group().rstrip(".,;)")
                        if not safe_url(url):
                            continue
                        if match.start() > cursor:
                            prefix = Token("text", "", 0); prefix.content = child.content[cursor:match.start()]; children.append(prefix)
                        opening = Token("link_open", "a", 1); opening.attrSet("href", url)
                        label = Token("text", "", 0); label.content = url
                        children.extend([opening, label, Token("link_close", "a", -1)])
                        cursor = match.start() + len(url)
                    if cursor:
                        suffix = Token("text", "", 0); suffix.content = child.content[cursor:]; children.append(suffix)
                    else:
                        children.append(child)
                else:
                    children.append(child)
                if child.type == "link_close":
                    inside_link = False
            token.children = children
    return md.renderer.render(tokens, md.options, {})


def fmt(value, decimals=1, prefix="", suffix=""):
    value = number(value)
    if value is None:
        return MISSING
    absolute = f"{prefix}{abs(value):,.{decimals}f}{suffix}"
    return f"({absolute})" if value < 0 else absolute


def compact_market_cap(value):
    value = number(value)
    if value is None:
        return MISSING
    for scale, suffix in [(12, "T"), (9, "B"), (6, "M")]:
        if abs(value) >= Decimal(10)**scale:
            return fmt(value / Decimal(10)**scale, 2, "$", suffix)
    return fmt(value, 2, "$")


def pe_multiple(value):
    value = number(value)
    if value is None:
        return MISSING
    return fmt(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), 2, suffix="x")


def money(value, millions=True, eps=False):
    value = number(value)
    return fmt(value / (Decimal(10) ** 6) if value is not None and millions and not eps else value, 2 if eps or not millions else 1, "$")


def table(headers, rows, cls=""):
    return '<div class="table-wrap"><table class="' + cls + '"><thead><tr>' + ''.join('<th scope="col">' + h + '</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + str(v) + '</td>' for v in row) + '</tr>' for row in rows) + '</tbody></table></div>'


class SavedRun:
    def __init__(self, path, *, allow_incomplete_worksheet=False):
        self.root = Path(path).resolve(strict=True)
        self.used = {}
        self.notes = []
        self.calculations = []
        self.meta = self.read_json("run.json", required=True)
        if not isinstance(self.meta, dict):
            raise ValueError("Run has no valid completion metadata")
        self.partial = bool(allow_incomplete_worksheet and self.meta.get("failed_part") == "worksheet")
        if (self.meta.get("error") or self.meta.get("failed_part")) and not self.partial:
            raise ValueError("Run is failed or has no valid completion metadata")
        parts = self.meta.get("parts", [])
        if self.partial:
            if not any(x.get("part") == "agent team" for x in parts if isinstance(x, dict)):
                raise ValueError("Partial recovery requires a completed analyst team")
            # Reuse origin/main 0a0c228 report-card recovery pattern: read the
            # local saved verified report when final_report.md is unavailable.
            self.report_source = "team/verified_report.md"
        else:
            self.report_source = "final_report.md"
        if not self.partial and (not self.meta.get("report") or not any(x.get("part") == "hook" for x in parts if isinstance(x, dict))):
            raise ValueError("Expected a completed equity run with a report and completed hook")
        # Relocated runs often contain stale absolute metadata paths. Never follow them.
        self.report = self.read_text(self.report_source, required=True)
        self.facts = self.read_json("team/facts.json", required=True)
        self.filings = self.read_json("team/filings.json") or {}
        self.ledger = self.read_json("team/verifier_output.json", required=True)
        if not isinstance(self.ledger, list):
            raise ValueError("Expected final verifier_output.json to be a list")
        self.verifier_input = self.read_json("team/verifier_input.json") or {}
        self.research = self.read_json("team/research_2_output.json") or {}
        self.advisor = self.read_json("team/advisor_2_output.json") or {}
        self.company = self.facts.get("company", {})
        self.ticker = str(self.company.get("ticker") or "").upper()
        self.name = str(self.company.get("name") or "")
        if not self.name or not re.fullmatch(r"[A-Z0-9][A-Z0-9.\-]{0,14}", self.ticker):
            raise ValueError("Missing or invalid run company identity")
        recorded_ticker = self.meta.get("ticker") or (self.meta.get("input") if self.partial else "")
        if str(recorded_ticker).upper() != self.ticker:
            raise ValueError("Run and financial facts have different tickers")
        for artifact in [self.filings, self.verifier_input.get("facts", {})]:
            identity = artifact.get("company", {})
            if identity.get("ticker") and str(identity["ticker"]).upper() != self.ticker:
                raise ValueError("Saved source company conflicts with run ticker")
        self.as_of = iso(self.facts.get("as_of"))
        self.started = datetime.fromisoformat(self.meta["started_at"])
        if not self.as_of or self.as_of != self.started.date():
            raise ValueError("Financial facts and run analysis dates conflict")
        self.urls = self.filings.get("document_urls", {})
        self.financials = self.facts.get("concepts", {})
        self.documents = self.load_documents()

    def local(self, relative):
        path = (self.root / relative).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("Input path escapes the selected run")
        return path

    def read_text(self, relative, required=False):
        path = self.local(relative)
        if not path.is_file():
            if required:
                raise ValueError(f"Missing required input: {relative}")
            return None
        raw = path.read_bytes()
        self.used[str(path.relative_to(self.root)).replace("\\", "/")] = hashlib.sha256(raw).hexdigest()
        return raw.decode("utf-8-sig")

    def read_json(self, relative, required=False):
        text = self.read_text(relative, required)
        return json.loads(text) if text is not None else None

    def load_documents(self):
        documents = []
        listing = self.filings.get("filings", {}).get("filing_list", [])
        dates = {str(x.get("accessionNumber", "")).replace("-", ""): x.get("filingDate") for x in listing}
        for form, url in self.urls.items():
            url = safe_url(url)
            if not url:
                continue
            match = re.search(r"/([0-9]{18})/", url)
            accession = match[1] if match else None
            if not accession:
                continue
            filed = iso(dates.get(accession))
            if not filed or filed > self.as_of:
                self.notes.append(f"{form}: filing date missing or after cutoff; excluded from display extraction.")
                continue
            matches = [p for p in (self.root / "team").glob(f"{self.ticker}_{form}_*.txt") if accession in p.name.replace("-", "")]
            text = self.read_text(str(matches[0].relative_to(self.root))) if len(matches) == 1 else None
            documents.append({"form": form, "url": url, "filed": filed.isoformat(), "accession": accession, "path": str(matches[0].relative_to(self.root)).replace("\\", "/") if len(matches) == 1 else None, "text": text})
        return documents

    def fact(self, key, which="current"):
        concept = self.financials.get(key, {})
        item = concept.get(which)
        if not isinstance(item, dict):
            return None
        item = dict(item, unit=concept.get("unit"), tag=concept.get("tag"))
        end, filed = iso(item.get("end")), iso(item.get("filed"))
        if number(item.get("val")) is None or not end or not filed or max(end, filed) > self.as_of:
            return None
        item["val"] = number(item["val"])
        return item

    def calculation(self, key, value, formula, inputs, period, sources):
        self.calculations.append({"key": key, "value": str(value), "formula": formula, "inputs": inputs, "period": period, "sources": sources})
        return value


def same_flow(a, b):
    if not a or not b or a.get("unit") != b.get("unit") or a.get("tag") != b.get("tag"):
        return False
    sa, sb, ea, eb = (iso(x) for x in [a.get("start"), b.get("start"), a.get("end"), b.get("end")])
    return bool(sa and sb and ea and eb and 330 <= (ea-sa).days <= 380 and 330 <= (eb-sb).days <= 380 and abs((ea-eb).days-365) <= 8)


def annual_growth(run):
    a, b = run.fact("total_revenue"), run.fact("total_revenue", "prior")
    if same_flow(a, b) and b["val"] > 0:
        return run.calculation("annual_revenue_growth_percent", (a["val"]-b["val"])/b["val"]*100, "(current-prior)/prior*100", [str(a["val"]), str(b["val"])], [a["start"], a["end"], b["start"], b["end"]], ["team/facts.json:total_revenue"])


def shift_months(day, months):
    month = day.year * 12 + day.month - 1 + months
    year, month = divmod(month, 12)
    return date(year, month+1, min(day.day, calendar.monthrange(year, month+1)[1]))


def statement_numbers(line):
    """Pipe tables: discard dollar/percent markers and complete percent cells."""
    cells = [x.strip() for x in line.split("|")[1:] if x.strip()]
    result = []
    for i, cell in enumerate(cells):
        if "%" in cell or (i+1 < len(cells) and "%" in cells[i+1]):
            continue
        if re.fullmatch(r"\(?-?[\d,]+(?:\.\d+)?\)?", cell):
            value = number(cell.strip("()"))
            result.append(-value if cell.startswith("(") else value)
    return result


def extract_quarters(run):
    """Conservative adapter for saved, pipe-delimited consolidated income tables.

    Unrecognized headers/units/rows stay unavailable; never parse segment tables.
    """
    quarters = []
    # Reuse the project's existing 13-week reader when its supported layout occurs.
    from equity_desk.quarter_metrics import quarter_metrics
    for doc in run.documents:
        if not doc["text"] or doc["form"] not in {"10-Q", "EX-99.1"}:
            continue
        lines = doc["text"].splitlines()
        existing = quarter_metrics(doc["text"])
        if existing:
            run.notes.append(f"Existing quarter_metrics reader recognized {doc['path']}; saved source periods retained.")
        for n, line in enumerate(lines):
            if re.fullmatch(r"\s*(?:consolidated )?income statements?\s*", line, re.I):
                header = " ".join(lines[n:n+8])
                match = re.search(r"Three Months Ended (January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d+),?\s+(20\d\d)\s+(20\d\d)", header, re.I)
                if match and re.search(r"in millions.*per share", header, re.I):
                    end = date(int(match[3]), list(calendar.month_name).index(match[1].capitalize()), int(match[2]))
                    if int(match[3])-int(match[4]) == 1 and end <= run.as_of:
                        q = {"start": shift_months(end.replace(day=1), -2).isoformat(), "end": str(end), "prior_end": str(end.replace(year=int(match[4]))), "ytd_months": None, "release_date": None, "document": {k: v for k, v in doc.items() if k != "text"}, "source_lines": {}}
                        for key, label in [("revenue", "Total revenue"), ("operating_income", "Operating income"), ("eps", "Diluted")]:
                            row = next((i for i in range(n+1, min(n+78, len(lines))) if lines[i].strip() == label), None)
                            if row is None:
                                continue
                            values = []
                            for text in lines[row+1:row+9]:
                                if text.strip() in {"$", ")"}:
                                    continue
                                token = text.strip().replace("$", "")
                                value = number(token.strip("()"))
                                if value is None:
                                    break
                                if token.startswith("("):
                                    value = -value
                                values.append(value)
                                if len(values) == 2:
                                    break
                            if len(values) == 2:
                                scale = 1 if key == "eps" else 1000000
                                q[key], q[key+"_prior"] = values[0]*scale, values[1]*scale
                                q["source_lines"][key] = row+1
                        if "revenue" in q:
                            quarters.append(q)
            if not re.search(r"consolidated statements of (?:income|operations|earnings)", line, re.I):
                continue
            header = " ".join(lines[n:n+12])
            years = re.findall(r"\b20\d\d\b", header)
            month = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})", header, re.I)
            if not re.search(r"three months ended", header, re.I) or not month or len(years) < 2 or int(years[0])-int(years[1]) != 1:
                continue
            units = re.search(r"(?:in |amounts in |dollars in )(thousands|millions)", header, re.I)
            if not units or not re.search(r"except (?:per |for per )?share", header, re.I):
                continue
            try:
                end = date(int(years[0]), list(calendar.month_name).index(month[1].capitalize()), int(month[2]))
                prior_end = end.replace(year=int(years[1]))
            except ValueError:
                continue
            if end > run.as_of or end > iso(doc["filed"]):
                continue
            ytd = re.search(r"(six|nine) months ended", header, re.I)
            release = None
            if doc["form"] == "EX-99.1":
                dateline = re.search(r"\b((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+20\d{2})\s*[—–-]", doc["text"][:6000], re.I)
                if dateline:
                    candidate = datetime.strptime(dateline[1], "%B %d, %Y").date()
                    if end <= candidate <= iso(doc["filed"]):
                        release = candidate.isoformat()
            q = {"end": end.isoformat(), "prior_end": prior_end.isoformat(), "start": shift_months(end.replace(day=1), -2).isoformat(), "ytd_months": {"six": 6, "nine": 9}.get(ytd[1].lower()) if ytd else None, "release_date": release, "document": {k: v for k, v in doc.items() if k != "text"}, "source_lines": {}, "scale": 1000 if units[1].lower() == "thousands" else 1000000}
            stop = min(n+90, len(lines))
            patterns = {"revenue": r"^(?:total revenues?|revenues?)$", "operating_income": r"^(?:operating (?:income|loss)|(?:income|loss) from operations)$", "eps": r"(?:diluted.*(?:income|loss).*per.*share|(?:income|loss).*per.*share.*diluted|^Diluted$)"}
            for i in range(n+1, stop):
                label = lines[i].split("|")[0].strip()
                if i > n+12 and re.search(r"consolidated (?:statements|balance)", label, re.I):
                    break
                for key, pattern in patterns.items():
                    if key in q or not re.search(pattern, label, re.I) or "adjusted" in label.lower():
                        continue
                    if label.casefold() == "diluted" and not re.search(r"earnings per share|income per.*share|loss per.*share", " ".join(lines[max(n, i-7):i]), re.I):
                        continue
                    values = statement_numbers(lines[i])
                    if len(values) not in {2, 4}:
                        continue
                    scale = 1 if key == "eps" else q["scale"]
                    q[key], q[key+"_prior"] = values[0]*scale, values[1]*scale
                    if len(values) == 4:
                        q[key+"_ytd"], q[key+"_prior_ytd"] = values[2]*scale, values[3]*scale
                    q["source_lines"][key] = i+1
            if "revenue" in q:
                quarters.append(q)
    return sorted(quarters, key=lambda q: (q["end"], q["document"]["form"] == "EX-99.1"))


def ttm_revenue(run, quarter):
    annual = run.fact("total_revenue")
    if not annual or annual["unit"] != "USD" or not quarter or not quarter.get("ytd_months") or "revenue_ytd" not in quarter:
        return None
    end = iso(quarter["end"])
    ytd_start = shift_months(end.replace(day=1), 1-quarter["ytd_months"])
    if iso(annual["end"]) != ytd_start-timedelta(days=1) or not same_flow(annual, run.fact("total_revenue", "prior")):
        run.notes.append("TTM revenue unavailable: annual and current YTD periods do not join on matching annual definitions.")
        return None
    result = annual["val"]+quarter["revenue_ytd"]-quarter["revenue_prior_ytd"]
    run.calculation("revenue_ttm_usd", result, "latest annual total revenue + current YTD total revenue - prior comparable YTD total revenue", [str(annual["val"]), str(quarter["revenue_ytd"]), str(quarter["revenue_prior_ytd"])], [(shift_months(end, -12)+timedelta(days=1)).isoformat(), quarter["end"]], ["team/facts.json:total_revenue", quarter["document"]["path"]+":"+str(quarter["source_lines"]["revenue"])])
    return result


def optional_evidence(run, supplied=None):
    """Typed offline evidence, never another company's draft folder or a live feed."""
    evidence = {}
    path = Path(supplied).resolve(strict=True) if supplied else run.local("option2_evidence.json")
    if path.is_file():
        if path.is_relative_to(run.root):
            evidence = run.read_json(str(path.relative_to(run.root)))
        else:
            raw = path.read_bytes()
            evidence = json.loads(raw.decode("utf-8-sig"))
            run.used["external_evidence:"+path.name] = hashlib.sha256(raw).hexdigest()
        if evidence.get("schema_version") != 1 or str(evidence.get("ticker", "")).upper() != run.ticker or iso(evidence.get("analysis_date")) != run.as_of:
            raise ValueError("Offline evidence must have schema_version1 and match this run's ticker and analysis date")
    return evidence


def eligible_record(run, record, date_key="date"):
    day = iso(record.get(date_key))
    return bool(day and day <= run.as_of and safe_url(record.get("source_url")))


def saved_market(run, evidence):
    market = {"prices": [], "close": None, "market_cap": None, "dividend": None, "pe": None, "basis": None}
    series = evidence.get("prices", {})
    if series and series.get("currency") == "USD" and series.get("price_basis") in {"split-adjusted close", "unadjusted close"} and safe_url(series.get("source_url")):
        rows = series.get("observations", [])
        dates = [row.get("date") for row in rows]
        if len(dates) != len(set(dates)):
            raise ValueError("Price series has duplicate observation dates")
        for row in rows:
            day, value = iso(row.get("date")), number(row.get("close_usd"))
            if not day or value is None or value <= 0:
                raise ValueError("Price observation has an invalid date or close")
            # Without a timestamp, today's close cannot be assumed complete at cutoff.
            allowed = day < run.as_of
            if day == run.as_of:
                try:
                    closed = datetime.fromisoformat(row["session_closed_at"])
                    allowed = closed.tzinfo is not None and run.started.tzinfo is not None and closed <= run.started and closed.date() == day
                except (KeyError, ValueError, TypeError):
                    allowed = False
            if allowed and day >= shift_months(run.as_of, -12):
                market["prices"].append({"date": day.isoformat(), "close_usd": str(value)})
        market["prices"].sort(key=lambda r: r["date"])
        market["basis"] = series["price_basis"]
        if market["prices"]:
            market["close"] = dict(market["prices"][-1], source_url=series["source_url"], basis=series["price_basis"])
        run.notes.append("Price observations are supplied saved evidence, not independently verified. Dates after cutoff or without an established completed session are excluded; no missing sessions are filled.")
    # Explicit saved worksheet price markers are dated observations, not a daily series.
    if not market["close"]:
        pattern = r'Dated market price:\s*([\d,.]+)\s+USD per share on\s+(\d{4}-\d{2}-\d{2})\s*\[price ticker=([A-Z0-9.\-]+) date=(\d{4}-\d{2}-\d{2}) reader=target\]'
        match = re.search(pattern, run.report)
        if match and match[3] == run.ticker and match[2] == match[4] and iso(match[2]) < run.as_of and number(match[1]) > 0:
            market["close"] = {"date": match[2], "close_usd": str(number(match[1])), "source": "final_report.md:dated worksheet target price", "basis": "Saved worksheet price; provider/basis qualifications remain in Full Report"}
    cap = evidence.get("market_cap", {})
    def known_quote(record):
        if iso(record.get("date")) and iso(record["date"]) < run.as_of:
            return True
        try:
            quoted = datetime.fromisoformat(record["quote_time"])
            return quoted.tzinfo is not None and run.started.tzinfo is not None and quoted <= run.started
        except (KeyError, TypeError, ValueError):
            return False
    if cap.get("currency") == "USD" and eligible_record(run, cap) and number(cap.get("value")) is not None and number(cap["value"]) > 0 and known_quote(cap):
        market["market_cap"] = cap
    # A dividend payment or absent yield does not establish a current dividend yield.
    dividend = evidence.get("dividend", {})
    if eligible_record(run, dividend) and dividend.get("status") in {"confirmed_nonpayer", "payer", "zero_rate"} and dividend.get("evidence_text") and (dividend.get("quote_time") is None or known_quote(dividend)):
        market["dividend"] = dividend
    else:
        for doc in run.documents:
            text = doc.get("text") or ""
            match = re.search(r"We have never declared or paid (?:any )?cash dividends on our (?:capital|common) stock[^\n]*", text, re.I)
            if match:
                market["dividend"] = {"status": "confirmed_nonpayer", "date": doc["filed"], "source_url": doc["url"], "evidence_text": match[0]}
                break
    eps = evidence.get("trailing_eps", {})
    value = number(eps.get("value"))
    start, end, filed = iso(eps.get("start")), iso(eps.get("end")), iso(eps.get("filed"))
    close = market["close"]
    current_period = evidence.get("quarter", {})
    matches_latest = not (close and iso(current_period.get("filed")) and iso(current_period["filed"]) <= iso(close["date"]) and current_period.get("end") != eps.get("end")) if current_period else True
    if close and value is not None and matches_latest and eps.get("basis") == "GAAP diluted" and eps.get("price_basis") == close.get("basis") and eps.get("unit") == "USD/share" and start and end and filed and 330 <= (end-start).days <= 380 and end <= filed <= iso(close["date"]) <= run.as_of and (iso(close["date"])-end).days <= 190 and safe_url(eps.get("source_url")):
        pe = number(close["close_usd"])/value if value != 0 else None
        market["pe"] = {"value": str(pe) if pe is not None else None, "qualification": "GAAP Loss" if value < 0 else "Zero GAAP TTM EPS" if value == 0 else "GAAP TTM · "+eps["end"], "price_date": close["date"], "eps": eps}
        run.calculation("trailing_gaap_pe", pe, "dated close / GAAP diluted trailing12-month EPS; zero earnings has no finite ratio", [close["close_usd"], str(value)], [eps["start"], eps["end"]], [close, eps])
    provider = evidence.get("provider_trailing_pe", {})
    if provider.get("ticker") == run.ticker and provider.get("field") == "trailingPE" and eligible_record(run, provider) and known_quote(provider) and number(provider.get("value")) not in {None, Decimal(0)}:
        market["provider_pe"] = provider
    provider_eps = evidence.get("provider_trailing_eps", {})
    if provider_eps.get("ticker") == run.ticker and provider_eps.get("currency") == "USD" and provider_eps.get("field") in {"trailingEps", "epsTrailingTwelveMonths"} and eligible_record(run, provider_eps) and known_quote(provider_eps) and number(provider_eps.get("value")) is not None:
        market["provider_eps"] = provider_eps
    return market


def saved_news(run, evidence):
    result = []
    for item in evidence.get("news", []):
        if item.get("ticker", "").upper() == run.ticker and item.get("title") and eligible_record(run, item):
            result.append(dict(item))
    macro = run.read_json("macro_news_evidence.json") or {}
    if macro.get("company", {}).get("ticker", "").upper() == run.ticker:
        for item in macro.get("evidence", {}).values():
            if isinstance(item, dict) and item.get("kind") in {"company_news", "company_article", "company news", "company development"}:
                candidate = dict(item, source_url=item.get("url"))
                if eligible_record(run, candidate) and candidate.get("title"):
                    result.append(candidate)
    for doc in run.documents:
        if doc["form"] == "EX-99.1" and doc["text"]:
            result.append({"date": doc["filed"], "title": f"{run.name}: Saved Earnings Release", "source_url": doc["url"], "publisher": run.name, "category": "Earnings", "label": "Issuer filing"})
    for item in result:
        if item.get("label") == "Issuer filing" and not item.get("summary"):
            claim = next((c for c in run.research.get("claims", []) if c.get("document") == "EX-99.1" and "revenue" in c.get("claim", "").lower() and c.get("quote")), None)
            if claim:
                item["summary"] = claim["claim"]
    return sorted(result, key=lambda x: x["date"], reverse=True)


def rating(run):
    match = re.search(r"^## Investment Recommendation\s*\n\s*\*\*(Buy|Hold|Sell|Insufficient evidence)\*\*", run.report, re.M | re.I)
    if match:
        return match[1].upper()
    value = str(run.advisor.get("recommendation", "")).strip().upper()
    return value if value in {"BUY", "HOLD", "SELL", "INSUFFICIENT EVIDENCE"} else "UNAVAILABLE"


def financial_table(run):
    rows = []
    names = {"total_revenue": "Revenue", "operating_income": "Operating Income", "net_income": "Net Income", "diluted_eps": "GAAP Diluted EPS", "cash_and_equivalents": "Cash and Equivalents", "stockholders_equity": "Stockholders’ Equity", "operating_cash_flow": "Operating Cash Flow", "capital_expenditures": "Capital Expenditures"}
    for key, concept in run.financials.items():
        a, b = run.fact(key), run.fact(key, "prior")
        if not a and not b:
            continue
        unit = concept.get("unit")
        if unit not in {"USD", "USD/shares", "USD/share"}:
            continue
        eps = unit in {"USD/shares", "USD/share"}
        def cell(x):
            if not x:
                return MISSING
            period = (str(x.get("start"))+" to " if x.get("start") else "At ")+x["end"]
            return '<span class="amount">'+money(x["val"], eps=eps)+'</span><small class="filing-meta">'+esc(period)+'</small>'
        rows.append([esc(names.get(key, key.replace("_", " ").title())), cell(a), cell(b), esc("USD/share" if eps else "USD millions")])
    return table(["Measure", "Current Saved Period", "Prior Saved Period", "Units"], rows)


def statement_sections(run):
    """Render saved statement bodies; use tables only for reliable two-column layouts."""
    definitions = [("Income Statement / Statement of Operations", ["INCOME STATEMENTS", "CONSOLIDATED STATEMENTS OF OPERATIONS", "CONSOLIDATED STATEMENTS OF INCOME"]), ("Balance Sheet", ["BALANCE SHEETS", "CONSOLIDATED BALANCE SHEETS"]), ("Statement of Cash Flows", ["CASH FLOWS STATEMENTS", "CONSOLIDATED STATEMENTS OF CASH FLOWS"])]
    output = []
    for title, headings in definitions:
        chosen = None
        for doc in sorted(run.documents, key=lambda d: (d["form"] != "10-Q", d["filed"]), reverse=False):
            if doc["form"] not in {"10-Q", "10-K"}:
                continue
            lines = (doc.get("text") or "").splitlines()
            start = next((i for i,l in enumerate(lines) if l.strip().upper() in headings), None)
            if start is None:
                continue
            end = next((i for i in range(start+1,len(lines)) if "Refer to accompanying notes" in lines[i] or "See accompanying notes" in lines[i]), None)
            if end is None or end-start > 650:
                continue
            body = [x.strip() for x in lines[start+1:end] if x.strip()]
            chosen = doc, body
            break
        output.append('<h2>'+esc(title)+'</h2>')
        if not chosen:
            output.append('<p>No reliably bounded saved statement body found. See source filings; no completeness claimed.</p>')
            continue
        doc, body = chosen
        output.append('<p class="period-note">'+link(doc['url'], doc['form']+' filed '+doc['filed'])+' - Saved consolidated statement (unaudited if marked below). Notes remain in the filing.</p>')
        # Retain reported captions, units and dates verbatim above the first row.
        first = next((i for i,l in enumerate(body) if l in {"Revenue:","Assets","Operations"}), None)
        if first is None:
            output.append('<pre>'+esc('\n'.join(body))+'</pre>')
            continue
        header, body = body[:first], body[first:]
        output.append('<p class="statement-period">'+esc(' / '.join(header))+'</p>')
        if title == "Statement of Cash Flows":
            output.append('<p class="period-note">Flows cover the stated duration, not a balance-sheet date. Three months are also fiscal YTD only when this is the first fiscal quarter.</p>')
        rows=[]; i=0; share_rows=False; eps_rows=False
        while i < len(body):
            label=body[i];i+=1
            if label == '$' or label == ')':
                continue
            values=[]
            while i<len(body):
                token=body[i]
                if token in {'$',')'}: i+=1;continue
                if not re.fullmatch(r'\(?-?[\d,]+(?:\.\d+)?\)?|[\u2014\u2013-]',token):break
                negative=token.startswith('(') or token.startswith('-')
                n=number(token.strip('()').lstrip('-'))
                values.append(-n if n is not None and negative else n);i+=1
            if 'Weighted average shares' in label:share_rows=True;eps_rows=False
            if 'Earnings per share' in label:eps_rows=True
            if len(values)==2:
                cells=[fmt(v,2 if eps_rows else 1,'' if share_rows else '$') for v in values]
                rows.append([esc(label),*cells])
            elif not values:
                rows.append(['<strong>'+esc(label)+'</strong>','',''])
            else:
                # Preserve ambiguous rows rather than silently dropping columns.
                rows.append([esc(label),esc(' / '.join(str(v) for v in values)), 'Column mapping not established'])
        years = [v for v in header if re.fullmatch(r"20\d{2}",v)]
        captions = [v for v in header if re.search(r"January|February|March|April|May|June|July|August|September|October|November|December",v)]
        if len(years)==2 and captions:
            columns = [(captions[min(i,len(captions)-1)]+' '+years[i]) for i in range(2)]
        else:
            columns = ['First Reported Column', 'Comparative Column']
        output.append(table(['Reported Line Item', *[esc(c) for c in columns]], rows, 'statement-table'))
        run.notes.append(title+': saved '+doc['form']+' statement body rendered; original captions/units retained. Accompanying notes remain in source filing.')
    flags=run.read_json('team/financial_flags.json')
    output.append('<h2>Financial Flags</h2>')
    output.append('<pre>'+esc(json.dumps(flags,ensure_ascii=False,indent=2))+'</pre>' if flags else '<p>No separate financial-flags record saved. Original verifier findings remain in Sources &amp; Verification.</p>')
    return ''.join(output)


def plot_chart(market):
    rows = market["prices"]
    if len(rows) < 2:
        return '<div class="missing-chart"><strong>Price Series Unavailable</strong><p>No compatible dated daily series was saved for this run.</p></div>'
    dates = [iso(x["date"]) for x in rows]
    values = [float(x["close_usd"]) for x in rows]
    low, high = min(values), max(values)
    padding = max((high-low)*.1, abs(high)*.02, .01)
    low, high = low-padding, high+padding
    x = lambda d: 68+(d-dates[0]).days/(dates[-1]-dates[0]).days*900
    y = lambda v: 280-(v-low)/(high-low)*260
    points = " ".join(f"{x(d):.3f},{y(v):.3f}" for d, v in zip(dates, values))
    grid = ''.join(f'<line x1="68" x2="968" y1="{y(v):.3f}" y2="{y(v):.3f}" stroke="#dfe7f2"/><text x="56" y="{y(v)+5:.3f}" text-anchor="end">${v:,.0f}</text>' for v in [low+(high-low)*i/4 for i in range(5)])
    ticks = []
    for i in range(5):
        d = dates[0]+timedelta(days=round((dates[-1]-dates[0]).days*i/4))
        anchor = "end" if i == 4 else "middle"
        ticks.append(f'<text x="{x(d):.3f}" y="308" text-anchor="{anchor}">{esc(d.isoformat())}</text>')
    return ('<svg class="price-chart" viewBox="0 0 984 352" role="img" aria-label="Dated closing prices"><g font-family="Arial, sans-serif" font-size="17" fill="#334155">'+grid+''.join(ticks)+'</g><polygon points="68,280 '+points+' 968,280" fill="#d7e5ff"/><polyline id="close-line" points="'+points+'" fill="none" stroke="#184bc3" stroke-width="3" stroke-linejoin="round"/><circle cx="968" cy="'+f'{y(values[-1]):.3f}'+'" r="4" fill="#184bc3"/><text x="68" y="344" font-size="17" fill="#4b5563">Per share · '+esc(market["basis"])+'</text></svg>')


def snapshot(run, quarter, ttm, prior_ttm=None):
    end = quarter.get("end", "Period unavailable") if quarter else "Period unavailable"
    prior = quarter.get("prior_end", "Period unavailable") if quarter else "Period unavailable"
    eps, eps_prior = (quarter.get("eps"), quarter.get("eps_prior")) if quarter else (None, None)
    margin = margin_prior = None
    if quarter and quarter.get("revenue", 0) > 0 and quarter.get("operating_income") is not None:
        margin = quarter["operating_income"] / quarter["revenue"] * 100
        run.calculation("quarter_operating_margin_percent", margin, "quarter operating income / quarter revenue *100", [str(quarter["operating_income"]), str(quarter["revenue"])], [quarter["start"], quarter["end"]], [quarter["document"], quarter["source_lines"]])
    if quarter and quarter.get("revenue_prior", 0) > 0 and quarter.get("operating_income_prior") is not None:
        margin_prior = quarter["operating_income_prior"] / quarter["revenue_prior"] * 100
    cf, cf_prior = (quarter.get("cash_flow"), quarter.get("cash_flow_prior")) if quarter else (None, None)
    ttm_change = (ttm-prior_ttm)/prior_ttm*100 if ttm is not None and prior_ttm is not None and prior_ttm > 0 else None
    cf_change = (cf-cf_prior)/cf_prior*100 if cf is not None and cf_prior is not None and cf_prior > 0 else None
    rows = [["Revenue (TTM)", money(ttm), money(prior_ttm), fmt(ttm_change, suffix="%") if ttm_change is not None else "—"], ["GAAP Diluted EPS<small>Quarter</small>", money(eps, eps=True), money(eps_prior, eps=True), money(eps-eps_prior, eps=True) if eps is not None and eps_prior is not None else "—"], ["Operating Margin<small>Quarter</small>", fmt(margin, suffix="%"), fmt(margin_prior, suffix="%"), "—"], ["Operating Cash Flow<small>Quarter</small>", money(cf), money(cf_prior), fmt(cf_change, suffix="%") if cf_change is not None else "—"]]
    if prior_ttm is None:
        run.notes.append("Prior TTM revenue is unavailable without matching prior TTM evidence; no quarter is used as a TTM comparator.")
    if cf is None:
        run.notes.append("Standalone-quarter operating cash flow is unavailable: annual/YTD cash flow is not substituted.")
    elif quarter:
        run.calculation("quarter_cash_flow_usd", cf, "direct quarter or current YTD minus earlier YTD over the same fiscal start", quarter.get("sources", {}).get("cash_flow"), [quarter["start"], quarter["end"]], [quarter["document"]])
    if ttm_change is not None:
        run.calculation("revenue_ttm_yoy_percent", ttm_change, "(current TTM-prior TTM)/prior TTM*100", [str(ttm), str(prior_ttm)], [end, prior], ["supplemental SEC quarter records"])
    return table(["Measure", esc(end)+"<small>$M · EPS $/share</small>", esc(prior)+"<small>$M · EPS $/share</small>", "YoY Change"], rows)


def verification_table(run):
    report_lines = str(run.verifier_input.get("report", "")).splitlines()
    rows = []
    for i, entry in enumerate(run.ledger, 1):
        line = entry.get("report_line")
        claim = report_lines[line-1] if isinstance(line, int) and 0 < line <= len(report_lines) else "Original claim unavailable at this line"
        rows.append([str(i), esc(line), esc(claim), esc(entry.get("number", "")), esc(entry.get("mark", "")), esc(entry.get("reason", ""))])
    return table(["Entry", "Original Report Line", "Exact Original Claim", "Number", "Original Mark", "Original Reason"], rows, "ledger")


def analyst_arguments(run):
    # Only exact saved filing anchors qualify; categories keep repeated developments out.
    supported=[]
    for claim in run.research.get("claims", []):
        doc=next((d for d in run.documents if d["form"] == claim.get("document")), None)
        line=claim.get("line"); quote=claim.get("quote", "")
        lines=(doc.get("text") or "").splitlines() if doc else []
        if isinstance(line,int) and 0 < line <= len(lines) and quote and quote in lines[line-1]:
            supported.append((claim,doc))
    risk=lambda c: bool(re.search(r"risk|competition|constraints|uncertainty", str(c.get("claim", "")), re.I))
    def select(bear):
        chosen=[];seen=set()
        patterns = [r"competition",r"strategy.*investment|investment.*risk",r"supply.chain|capacity|infrastructure"] if bear else [r"performance obligation|backlog",r"cloud revenue|azure revenue",r"integration|market position|product"]
        for pattern in patterns:
            match=next(((c,d) for c,d in supported if risk(c)==bear and (bear or re.search(r"bull|market positioning|growth", c.get("section", ""), re.I)) and re.search(pattern,c.get("claim", "")+' '+c.get("quote", ""),re.I) and c.get("quote") not in seen),None)
            if match:
                chosen.append(match);seen.add(match[0]["quote"])
        for c,d in supported:
            if len(chosen)>=3:break
            if risk(c)==bear and (bear or re.search(r'bull|market positioning|growth', c.get('section',''),re.I)) and c['quote'] not in seen and not any(c['line']==x[0]['line'] for x in chosen):
                chosen.append((c,d));seen.add(c['quote'])
        return chosen[:3]
    def items(group):
        html='<ul>'
        for c,d in group:
            text=re.sub(r'^(?:Management statement|Management.reported|Management.disclosed|Risk factor|Quarterly)\s*[-\u2013\u2014]?\s*', '', c.get('claim',''), flags=re.I)
            html+='<li>'+esc(text[:1].upper()+text[1:])+' '+link(d['url'],d['form']+' L'+str(c['line']))+'</li>'
        html+='</ul>'
        if len(group)<3:html+='<p class="brief-footnote">Only '+str(len(group))+' distinct filing-supported points saved.</p>'
        return html
    bulls,bears=select(False),select(True)
    run.calculations.append({'key':'summary_bull_bear_selection','basis':'Exact saved quote and line match; distinct topics preferred; issuer facts/risks, not external analyst quotations','bulls':[c for c,d in bulls],'bears':[c for c,d in bears]})
    return '<div class="arguments-grid"><div class="bull"><h3>Bulls Say</h3>'+items(bulls)+'</div><div class="bear"><h3>Bears Say</h3>'+items(bears)+'</div></div><p class="brief-footnote">Saved issuer evidence selected for each case. <a href="#analyst-evidence" data-source-jump>References</a></p>'


def build_html(run, evidence=None):
    evidence = optional_evidence(run, evidence)
    quarters = extract_quarters(run)
    supplied = evidence.get("quarter")
    if supplied:
        if supplied.get("currency") != "USD" or not iso(supplied.get("end")) or not iso(supplied.get("filed")) or max(iso(supplied["end"]), iso(supplied["filed"])) > run.as_of or not safe_url(supplied.get("document", {}).get("url")):
            raise ValueError("Supplemental quarter lacks compatible currency, date or source metadata")
        supplied = dict(supplied)
        for key in ["revenue", "revenue_prior", "revenue_ytd", "revenue_prior_ytd", "operating_income", "operating_income_prior", "eps", "eps_prior", "cash_flow", "cash_flow_prior"]:
            if key in supplied:
                value = number(supplied[key])
                if value is None:
                    raise ValueError("Supplemental financial value is not numeric: "+key)
                supplied[key] = value
        matching = next((q for q in reversed(quarters) if q["end"] == supplied["end"] and q.get("release_date")), None)
        if matching:
            supplied["release_date"] = matching["release_date"]
        # Captured XBRL establishes the quarter; exhibit filing date stays distinct
        # from a release date unless the saved release establishes the latter.
        if not supplied.get("release_date"):
            for doc in run.documents:
                if doc["form"] == "EX-99.1" and doc.get("text") and supplied["filed"] == doc["filed"]:
                    supplied["release_date"] = doc["filed"]
                    supplied["release_date_basis"] = "Earnings exhibit and quarter filed on the same date; original exhibit retained"
        quarters.append(supplied)
        quarters.sort(key=lambda q: (q["end"], q is supplied))
    quarter = quarters[-1] if quarters else None
    ttm = ttm_revenue(run, quarter)
    prior_ttm = None
    comparison = evidence.get("revenue_ttm_prior", {})
    if quarter and comparison.get("currency") == "USD" and comparison.get("end") == quarter["prior_end"] and safe_url(comparison.get("source_url")) and iso(comparison.get("filed")) and iso(comparison["filed"]) <= run.as_of:
        prior_ttm = number(comparison.get("value"))
        if prior_ttm is not None:
            run.calculation("revenue_ttm_prior_usd", prior_ttm, comparison.get("formula"), comparison.get("components"), [comparison.get("start"), comparison.get("end")], [comparison.get("source_url")])
    run.notes.extend(evidence.get("limitations", []))
    market = saved_market(run, evidence)
    news = saved_news(run, evidence)
    recommendation = rating(run)
    release_date = quarter.get("release_date") if quarter else None
    close = market["close"]
    cap = market["market_cap"]
    pe = market["pe"]
    if not pe:
        run.notes.append("Independent GAAP trailing P/E calculation unavailable: no compatible directly sourced GAAP diluted TTM EPS and dated price pair. Annual or YTD EPS and net income are not substituted; forward P/E is not relabeled.")
    if not cap:
        run.notes.append("Market cap unavailable: no compatible dated provider observation. Shares are not multiplied by a differently dated price.")
    if not market["dividend"]:
        run.notes.append("Dividend status/yield unavailable. Missing evidence does not imply a zero dividend or confirmed nonpayer.")
    if not market["prices"]:
        run.notes.append("Daily price chart unavailable: no compatible saved daily series; no synthetic points or live download.")
    if not quarter:
        run.notes.append("Quarterly snapshot unavailable: no supported consolidated statement table with explicit units and comparison periods was found.")
    growth = None
    if quarter and quarter.get("revenue_prior", 0) > 0:
        growth = run.calculation("quarter_revenue_growth_percent", (quarter["revenue"]-quarter["revenue_prior"])/quarter["revenue_prior"]*100, "(current total revenue - same quarter prior year total revenue) / prior *100", [str(quarter["revenue"]), str(quarter["revenue_prior"])], [quarter["end"], quarter["prior_end"]], [quarter["document"], quarter["source_lines"]["revenue"]])
    annual_growth(run)
    metrics = []
    def metric(label, value, note, cls=""):
        metrics.append('<article class="metric"><span class="label">'+label+'</span><strong class="'+cls+'">'+value+'</strong><small>'+esc(note)+'</small></article>')
    metric("LAST CLOSE", money(close["close_usd"], millions=False) if close else MISSING, "Close · "+close["date"] if close else "No compatible saved close", "" if close else "unavailable")
    metric("MARKET CAP", compact_market_cap(cap["value"]) if cap else MISSING, "Observed · "+cap["date"] if cap else "Dated observation missing", "market-cap" if cap else "unavailable")
    provider_pe = market.get("provider_pe")
    metric("P/E (TTM)", pe_multiple(provider_pe["value"]) if provider_pe else (pe_multiple(pe["value"]) if pe and pe["value"] is not None else MISSING), "Yahoo Finance | "+provider_pe["date"] if provider_pe else "GAAP calculation" if pe else "Compatible trailing P/E missing", "" if provider_pe or pe else "unavailable")
    # The existing GAAP trailing calculation validates basis, period, filing and price dates.
    provider_eps = market.get("provider_eps")
    trailing_eps = provider_eps or (pe.get("eps") if pe else None)
    eps_ttm = number(trailing_eps.get("value")) if trailing_eps else None
    metric("EPS (TTM)", money(eps_ttm, eps=True) if eps_ttm is not None else "N/A", "Yahoo provider-reported | "+provider_eps["date"] if provider_eps else "GAAP diluted TTM | "+trailing_eps["end"] if trailing_eps else "Compatible trailing EPS unavailable", "")
    if eps_ttm is None:
        run.notes.append("EPS (TTM) unavailable: no compatible provider trailing EPS or independently supported GAAP trailing EPS. Annual, quarterly and forward EPS are not substituted.")
    dividend = market["dividend"]
    div_text = {"confirmed_nonpayer": "No Dividend", "payer": "Dividend Payer", "zero_rate": "$0.00 Indicated"}.get(dividend.get("status"), MISSING) if dividend else MISSING
    yield_value = number(dividend.get("indicated_yield_percent")) if dividend else None
    if dividend and dividend.get("status") == "payer" and yield_value is not None:
        div_text = fmt(yield_value, 2, suffix="%")
    metric("DIVIDEND YIELD", div_text, "Evidence · "+dividend["date"] if dividend else "Yield/status not established", "growth" if dividend and dividend.get("status") == "payer" and yield_value is not None else "no-dividend unavailable")
    chart_label = ('<p class="chart-close"><strong>'+money(close["close_usd"], millions=False)+'</strong><span>Close · '+esc(close["date"])+'</span></p>') if close else ''
    news_html = ''.join('<article class="news-item"><span class="news-category">'+esc(item.get("category", "Company"))+'</span><div><h3>'+link(item["source_url"], item["title"])+'</h3><p class="news-meta">'+esc(item.get("publisher", "Saved source"))+' · '+esc(item["date"])+' · '+esc(item.get("label", "Saved evidence"))+'</p>'+('<p class="news-description">'+esc(item.get('summary') or item.get('description'))+'</p>' if item.get('summary') or item.get('description') else '')+'</div></article>' for item in news[:3])
    if not news_html:
        news_html = '<p class="brief-footnote">No eligible dated company news was saved for this run.</p>'
    source_links = ' · '.join(link(d["url"], d["form"]) for d in run.documents if d["form"] in {"10-Q", "8-K", "EX-99.1"}) or MISSING
    snapshot_html = snapshot(run, quarter, ttm, prior_ttm)
    arguments_html = analyst_arguments(run)
    annual_html = financial_table(run) + '<h2>Latest Quarter and TTM Comparison</h2>' + snapshot_html + statement_sections(run)
    risk_lines = re.findall(r"^- Risk:\s*(.+)$", run.report, re.M)
    saved_risks = [c.get("claim", "") for c in run.research.get("claims", []) if re.search(r"^risk factor|^risk:", c.get("claim", ""), re.I)]
    if saved_risks:
        risk_lines = saved_risks
    risks = ''.join('<div class="risk-item">'+markdown(text)+'</div>' for text in risk_lines) or '<p>No separately labeled risks saved. See Full Report.</p>'
    doc_rows = [[esc(d["form"]), esc(d["accession"]), esc(d["filed"]), link(d["url"], "SEC Original")] for d in run.documents]
    # Missing document metadata is listed as missing, never inferred from unrelated manifest accessions.
    filing_table = table(["Document", "Accession", "Filed", "Source"], doc_rows, "core-filings")
    verifier_table = verification_table(run)
    extra_records = {}
    for name in ["verifier_model_output.json", "verifier_retry_output.json", "calculations.json", "financial_flags.json", "insight_review_final.json"]:
        value = run.read_json("team/"+name)
        if value is not None:
            extra_records[name] = value
    extra_html = ''.join('<details><summary>'+esc(name)+'</summary><pre>'+esc(json.dumps(value, ensure_ascii=False, indent=2))+'</pre></details>' for name, value in extra_records.items())
    urls = sorted({m.group().rstrip(".,;)") for m in re.finditer(r'https?://[^\s<>"\]]+', run.report) if safe_url(m.group().rstrip(".,;)"))})
    # Preserve original source information including tags, periods, and full claim quotes.
    provenance = {"schema_version": 1, "renderer": "standalone-option2-v1", "company": run.company, "analysis_date": run.as_of.isoformat(), "analysis_cutoff": run.started.isoformat(), "cutoff_policy": "Facts and filings use filed/end dates no later than analysis date. Intraday acceptance time is not established by date-only filing records. Same-day price observations require an explicit completed-session timestamp no later than started_at.", "run_folder_name": run.root.name, "original_final_verifier_count": len(run.ledger), "source_files_sha256": run.used, "quarter_selection": quarter, "market_selection": market, "news_selection": news, "display_calculations": run.calculations, "limitations": run.notes, "rating_source": "Saved Investment Recommendation section or advisor recommendation; original judgments and verifier warnings remain visible."}
    worksheet_text = run.report.split("## Worksheet view", 1)[-1] if "## Worksheet view" in run.report else ""
    worksheet_status = "Incomplete — Blocked" if run.partial else "Not Computed" if re.search(r"not computed|insufficient valuation data|cannot determine", worksheet_text, re.I) else "See Separate Worksheet" if worksheet_text else "Not Established"
    resumed = run.meta.get("resumed_recovery")
    if resumed and not run.partial:
        worksheet_status = "Completed — Valuation Not Computed" if worksheet_status == "Not Computed" else "Completed — See Worksheet"
    provenance.update(workflow_status="partial_worksheet_blocked" if run.partial else "resumed_recovery" if resumed else "completed", worksheet_complete=not run.partial, original_workflow_error=run.meta.get("error") or (resumed or {}).get("original_error"), report_source=run.report_source, resumed_recovery=resumed)
    data = {"company": run.company, "analysis_date": run.as_of.isoformat(), "rating": recommendation, "worksheet_valuation": worksheet_status, "annual_facts": run.facts, "quarter": quarter, "revenue_ttm_usd": str(ttm) if ttm is not None else None, "revenue_ttm_prior_usd": str(prior_ttm) if prior_ttm is not None else None, "market": market, "news": news, "verifier_records": run.ledger, "research": run.research, "advisor": run.advisor, "provenance": provenance, "report_text": run.report}
    original_report = markdown(run.report)
    original_report = re.sub(r"(<table>.*?</table>)", r'<div class="table-wrap">\1</div>', original_report, flags=re.S)
    parts = {"STYLE": (ASSETS/"option2.css").read_text(encoding="utf-8-sig"), "NAME": esc(run.name), "TICKER": esc(run.ticker), "DATE": run.as_of.isoformat(), "RUN": esc(run.root.name), "RATING": esc(recommendation), "METRICS": ''.join(metrics), "CHART_LABEL": chart_label, "CHART": plot_chart(market), "CHART_NOTE": str(len(market["prices"]))+" daily closes · "+esc(market["basis"])+" · "+link(close.get("source_url"), "Price Source") if market["prices"] else "No daily series saved · No live refresh", "NEWS": news_html, "RELEASE_DATE": "Earnings Released · "+release_date if release_date else "Release Date Unavailable", "SNAPSHOT": snapshot_html, "SOURCE_LINKS": source_links, "ARGUMENTS": arguments_html, "FINANCIALS": annual_html, "RISKS": risks, "FILINGS": filing_table, "VERIFICATION_COUNT": str(len(run.ledger)), "VERIFICATION": verifier_table, "EXTRA_RECORDS": extra_html, "SOURCE_URLS": '<ul>'+''.join('<li>'+link(url, url)+'</li>' for url in urls)+'</ul>', "PROVENANCE": esc(json.dumps(provenance, ensure_ascii=False, indent=2, default=str)), "FACTS": esc(json.dumps(run.facts, ensure_ascii=False, indent=2)), "RESEARCH": esc(json.dumps(run.research, ensure_ascii=False, indent=2)), "FULL_REPORT": original_report, "RAW_REPORT": esc(run.report), "DATA": json_script(data)}
    template = (ASSETS/"template.html").read_text(encoding="utf-8-sig")
    parts["WORKSHEET_STATUS"] = esc(worksheet_status)
    parts["DRAFT_STATUS"] = "OPTION 2 — PARTIAL REPORT — WORKSHEET INCOMPLETE" if run.partial else "OPTION 2 — RESUMED RECOVERY — WORKSHEET COMPLETE" if resumed else "OPTION 2 — LOCAL DRAFT — SAVED-RUN PREVIEW."
    parts["REPORT_QUALIFICATION"] = "Saved verified analyst report; the worksheet and final workflow are incomplete." if run.partial else "Saved analyst/verifier report with the resumed worksheet; not a fresh end-to-end live pass." if resumed else "Complete saved report."
    parts["RATING_CLASS"] = "blocked-rating" if recommendation in {"INSUFFICIENT EVIDENCE", "UNAVAILABLE"} else ""
    result = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: parts[m[1]], template)
    return result, provenance


def render(run_folder, output, evidence=None, *, allow_incomplete_worksheet=False):
    output = Path(output).resolve()
    source = Path(run_folder).resolve(strict=True)
    sidecar = output.with_suffix(".provenance.json")
    if output.suffix.lower() != ".html" or output.is_relative_to(source) or output.is_relative_to(REFERENCE):
        raise ValueError("Choose a separate .html output outside the input run and static reference folder")
    if output.exists() or sidecar.exists():
        raise ValueError("Output already exists; choose a new output filename to preserve earlier artifacts")
    run = SavedRun(source, allow_incomplete_worksheet=allow_incomplete_worksheet)
    page, provenance = build_html(run, evidence)
    # Verify that rendering did not mutate or race with any input used in the run.
    for relative, expected in run.used.items():
        if not relative.startswith("external_evidence:") and hashlib.sha256(run.local(relative).read_bytes()).hexdigest() != expected:
            raise ValueError("Input changed during rendering: "+relative)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")
    sidecar.write_text(json.dumps(provenance, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_folder", type=Path, help="Completed run folder containing run.json, final_report.md and team/")
    parser.add_argument("--output", required=True, type=Path, help="New separate self-contained HTML path; existing files are never overwritten")
    parser.add_argument("--evidence", type=Path, help="Optional saved schema-version1 dated evidence for this ticker/cutoff; no requests are made")
    parser.add_argument("--allow-incomplete-worksheet", action="store_true", help="Render a completed analyst/verifier report after worksheet failure, clearly marked partial")
    args = parser.parse_args(argv)
    try:
        path = render(args.run_folder, args.output, args.evidence, allow_incomplete_worksheet=args.allow_incomplete_worksheet)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Option 2 not rendered: {error}\n")
    print(f"Option 2 report: {path}")
    print(f"Display provenance: {path.with_suffix('.provenance.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
