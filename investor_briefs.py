"""Build static, source-preserving investor briefs from saved desk reports."""
from __future__ import annotations

import html
import importlib.util
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
BRIEF_NAME = "investor_brief.html"
BRIEF_MARKER = "<!-- INVESTOR_BRIEF_LINK -->"
MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable("table")
ANCHOR_RE = re.compile(
    r'<a href="([^"]+)" target="_blank" rel="noopener noreferrer">'
    r"Open interactive investor brief</a>\s*" + re.escape(BRIEF_MARKER)
)


def _decimal(value) -> Decimal | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = Decimal(str(value).replace(",", "").strip())
        return result if result.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def _plain(value: str | None) -> str:
    value = value or ""
    value = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\((?:<)?([^)>]+)(?:>)?\)", r"\1", value)
    value = re.sub(r"<!--.*?-->", "", value)
    value = re.sub(r"^\s{0,3}[-*+]\s+", "", value)
    value = re.sub(r"^\s{0,3}>\s?", "", value)
    value = value.replace(chr(96), "")
    value = re.sub(r"[*_#]", "", value)
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()


def _sections(markdown: str) -> list[tuple[int, str, str]]:
    sections: list[tuple[int, str, str]] = []
    level = 0
    heading = ""
    body: list[str] = []
    for line in markdown.splitlines():
        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if match:
            if heading:
                sections.append((level, heading, "\n".join(body).strip()))
            level, heading, body = len(match.group(1)), match.group(2).strip(), []
        elif heading:
            body.append(line)
    if heading:
        sections.append((level, heading, "\n".join(body).strip()))
    return sections


def _section_text(sections: list[tuple[int, str, str]], pattern: str) -> str:
    return "\n\n".join(body for _, heading, body in sections if re.search(pattern, heading, re.I) and body)


def _unique_dirs(directories: list[str | Path] | None) -> list[Path]:
    result: list[Path] = []
    for directory in directories or []:
        try:
            path = Path(directory).resolve()
        except (OSError, TypeError):
            continue
        if path not in result:
            result.append(path)
    return result


def _load_json(directory: Path, filename: str) -> dict | None:
    path = directory / filename
    if not path.is_file():
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _find_json(directories: list[Path], filename: str, predicate=None) -> tuple[dict | None, Path | None]:
    for directory in directories:
        value = _load_json(directory, filename)
        if value is not None and (predicate is None or predicate(value)):
            return value, directory
    return None, None


@lru_cache(maxsize=1)
def _worksheet_rules() -> dict:
    """Read the same configured rules that the saved worksheet runner uses."""
    script = ROOT / ".agents" / "skills" / "us-spinoff-worksheet" / "scripts" / "worksheet_math.py"
    rules_path = ROOT / "docs" / "lab07_worksheet_rules.md"
    spec = importlib.util.spec_from_file_location("_investor_brief_worksheet_math", script)
    if spec is None or spec.loader is None:
        return {}
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.read_rules(rules_path)


def _status(value: bool | None) -> str:
    return "pass" if value is True else "fail" if value is False else "unknown"


def _status_bool(value: str | None) -> bool | None:
    if not value:
        return None
    value = value.casefold()
    return True if value == "pass" else False if value == "fail" else None


def price_scenario(price, low_case_value, liquidity_supported: bool | None,
                   no_material_unknowns: bool | None, safety_price_multiple=Decimal("0.85")) -> dict:
    """Apply the Lab 07 worksheet view and conviction rules to a price."""
    price_value, low_value = _decimal(price), _decimal(low_case_value)
    multiple = _decimal(safety_price_multiple)
    margin, view, price_pass = None, "not computed", None
    if price_value is not None and price_value > 0 and low_value is not None:
        margin = (low_value - price_value) / price_value * Decimal("100")
        view = "more than price" if margin > 0 else "less than price"
        if multiple is not None:
            price_pass = price_value <= multiple * low_value
    states = [price_pass, liquidity_supported, no_material_unknowns]
    conviction = "low" if False in states else ("high" if all(state is True for state in states) else "not computed")
    return {
        "margin_of_safety_percent": str(margin) if margin is not None else None,
        "view": view,
        "conviction": conviction,
        "conditions": {
            "price_at_or_below_low_case_threshold": _status(price_pass),
            "purchase_size_within_liquidity_limit": _status(liquidity_supported),
            "no_material_unknowns": _status(no_material_unknowns),
        },
    }


def credit_scenario(cash, defined_debt, cash_decline_percent, debt_increase_percent) -> dict:
    """Calculate stress balances; no credit rating or distress threshold is applied."""
    cash_value, debt_value = _decimal(cash), _decimal(defined_debt)
    cash_change, debt_change = _decimal(cash_decline_percent), _decimal(debt_increase_percent)
    stressed_cash = cash_value * (Decimal("1") - cash_change / Decimal("100")) if cash_value is not None and cash_change is not None else None
    stressed_debt = debt_value * (Decimal("1") + debt_change / Decimal("100")) if debt_value is not None and debt_change is not None else None
    net_debt = stressed_debt - stressed_cash if stressed_debt is not None and stressed_cash is not None else None
    return {
        "stressed_cash_usd": str(stressed_cash) if stressed_cash is not None else None,
        "stressed_defined_debt_usd": str(stressed_debt) if stressed_debt is not None else None,
        "stressed_net_debt_usd": str(net_debt) if net_debt is not None else None,
    }


def _worksheet_path(directories: list[Path]) -> Path | None:
    candidates = [path for directory in directories for path in directory.glob("worksheet-*.md") if path.is_file()]
    return max(candidates, key=lambda path: path.stat().st_mtime) if candidates else None


def _worksheet_text(report: str, directories: list[Path]) -> str:
    path = _worksheet_path(directories)
    if path:
        try:
            return path.read_text(encoding="utf-8")
        except OSError:
            pass
    match = re.search(r"(?ms)^## Worksheet view\s*\n(.*?)(?=^## (?!Worksheet view)|\Z)", report)
    return match.group(1).strip() if match else ""


def _number_after(pattern: str, text: str) -> Decimal | None:
    match = re.search(pattern, text, re.I | re.M)
    return _decimal(match.group(1)) if match else None


def _price_inputs(worksheet: str, rules: dict) -> dict | None:
    if not worksheet:
        return None
    target = re.split(r"(?im)^## Live release view\s*$", worksheet, maxsplit=1)[0]
    price = _number_after(r"(?:Dated|Market) market price:\s*\$?([\d,]+(?:\.\d+)?)\s+USD per share", target)
    low_case = _number_after(r"Low[- ]case value per share:\s*([\d,]+(?:\.\d+)?)\s+USD per share", target)
    if price is None or price <= 0 or low_case is None:
        return None
    date_match = re.search(r"(?:Dated|Market) market price:.*?\bon\s+(\d{4}-\d{2}-\d{2})", target, re.I)
    median = _number_after(r"Median daily dollar volume:\s*([\d,]+(?:\.\d+)?)\s+USD", target)
    purchase = _number_after(r"Client purchase:\s*([\d,]+(?:\.\d+)?)\s+USD", target)
    liquidity_supported: bool | None = None
    liquidity_match = re.search(r"Liquidity support:\s*(supported|unsupported|not known|unavailable)", target, re.I)
    if liquidity_match:
        liquidity_supported = liquidity_match.group(1).casefold() == "supported"
    live_text = _section_text(_sections(worksheet), r"Live release view")
    liquidity_rule = re.search(r"purchase size within liquidity limit:\s*(pass|fail|unknown)", live_text, re.I)
    no_unknowns_rule = re.search(r"no material[^:]*:\s*(pass|fail|unknown)", live_text, re.I)
    if liquidity_supported is None and liquidity_rule:
        liquidity_supported = _status_bool(liquidity_rule.group(1))
    debt_section = _section_text(_sections(target), r"Debt and parent")
    items = re.findall(r"(?im)^\s*-\s*(?:Debt raised|Cash use|Parent liabilities|Parent restrictions|Debt covenants):\s*(.+)$", debt_section)
    if items:
        no_material_unknowns = not any(re.search(r"not known|unknown|unavailable", item, re.I) for item in items)
    else:
        no_material_unknowns = _status_bool(no_unknowns_rule.group(1)) if no_unknowns_rule else None
    multiple = _decimal(rules.get("safety_price_multiple")) or Decimal("0.85")
    participation = _decimal(rules.get("max_volume_participation"))
    return {
        "baseline_price_usd": str(price),
        "price_date": date_match.group(1) if date_match else None,
        "low_case_value_per_share_usd": str(low_case),
        "safety_price_multiple": str(multiple),
        "max_volume_participation": str(participation) if participation is not None else None,
        "median_daily_dollar_volume_usd": str(median) if median is not None else None,
        "client_purchase_size_usd": str(purchase) if purchase is not None else None,
        "liquidity_supported": liquidity_supported,
        "no_material_unknowns": no_material_unknowns,
        "baseline_calculation": price_scenario(price, low_case, liquidity_supported, no_material_unknowns, multiple),
    }


def _accession_url(cik, accession) -> str | None:
    if cik is None or accession is None:
        return None
    cik_text = re.sub(r"\D", "", str(cik)).lstrip("0")
    accession_text = re.sub(r"\D", "", str(accession))
    if not cik_text or len(accession_text) < 10:
        return None
    return f"https://www.sec.gov/Archives/edgar/data/{cik_text}/{accession_text}/{accession_text}-index.htm"


def _chart_series(label: str, unit: str, observations: list[dict]) -> dict | None:
    valid = []
    for row in observations:
        value = _decimal(row.get("value"))
        if value is not None and row.get("date"):
            valid.append({**row, "value": str(value)})
    if len(valid) < 2:
        return None
    valid = sorted(valid, key=lambda row: row["date"])[-2:]
    if valid[0]["date"] == valid[1]["date"] or valid[0].get("unit") != valid[1].get("unit"):
        return None
    return {"label": label, "unit": unit, "observations": valid}


def _equity_charts(facts: dict | None) -> list[dict]:
    if not facts:
        return []
    cik = (facts.get("company") or {}).get("cik")
    labels = {
        "total_revenue": "Revenue", "operating_income": "Operating income", "net_income": "Net income",
        "cash_and_cash_equivalents": "Cash and cash equivalents",
        "long_term_debt_noncurrent": "Long-term debt, noncurrent", "diluted_eps": "Diluted earnings per share",
    }
    charts = []
    for key, label in labels.items():
        concept = (facts.get("concepts") or {}).get(key) or {}
        current, prior = concept.get("current") or {}, concept.get("prior") or {}
        if not current or not prior or current.get("end") == prior.get("end"):
            continue
        unit = str(concept.get("unit") or current.get("unit") or "reported units")
        observations = []
        for name, row in (("Prior", prior), ("Current", current)):
            period = f"{row.get('start')} to {row.get('end')}" if row.get("start") else f"As of {row.get('end')}"
            observations.append({"date": str(row.get("end") or ""), "period": period, "value": row.get("val"),
                                 "unit": unit, "filed": row.get("filed"), "form": row.get("form") or name,
                                 "source_url": _accession_url(cik, row.get("accn"))})
        series = _chart_series(label, unit, observations)
        if series:
            charts.append(series)
        if len(charts) >= 4:
            break
    return charts


def _credit_bundle(directories: list[Path]) -> tuple[dict | None, dict | None, dict | None]:
    for directory in directories:
        facts = _load_json(directory, "facts.json")
        if not facts or "metrics_by_filing" not in facts:
            continue
        calculations = _load_json(directory, "calculations.json") or {}
        flags = _load_json(directory, "financial_flags.json") or {}
        return facts, calculations, flags
    return None, None, None


def _credit_charts(facts: dict | None, calculations: dict | None) -> list[dict]:
    if not facts:
        return []
    cik = (facts.get("company") or {}).get("cik")
    by_filing = facts.get("metrics_by_filing") or {}
    calculated = calculations or {}
    filings = []
    for form, metrics in by_filing.items():
        ends = [row.get("end") for row in metrics.values() if isinstance(row, dict) and row.get("end")]
        if ends:
            filings.append((max(ends), form, metrics))
    filings.sort(key=lambda row: row[0])
    if len(filings) < 2:
        return []
    cash_rows = []
    debt_rows = []
    for end, form, metrics in filings:
        cash = metrics.get("cash") or {}
        if cash.get("unit") == "USD":
            cash_rows.append({"date": end, "period": f"{form}, as of {end}", "value": cash.get("value"), "unit": "USD",
                              "filed": cash.get("filed"), "form": form, "source_url": _accession_url(cik, cash.get("accession"))})
        debt = (calculated.get(form) or {}).get("defined_debt_usd")
        source = metrics.get("debt_current") or metrics.get("debt_noncurrent") or {}
        if debt is not None:
            debt_rows.append({"date": end, "period": f"{form}, as of {end}", "value": debt, "unit": "USD",
                              "filed": source.get("filed"), "form": form, "source_url": _accession_url(cik, source.get("accession"))})
    charts = []
    cash = _chart_series("Cash and cash equivalents", "USD", cash_rows)
    debt = _chart_series("Defined long-term debt", "USD", debt_rows)
    if cash:
        charts.append(cash)
    if debt:
        charts.append(debt)
    return charts


def _credit_scenario(facts: dict | None, calculations: dict | None, flags: dict | None) -> dict | None:
    if not facts:
        return None
    by_filing = facts.get("metrics_by_filing") or {}
    filings = []
    for form, metrics in by_filing.items():
        ends = [row.get("end") for row in metrics.values() if isinstance(row, dict) and row.get("end")]
        if ends:
            filings.append((max(ends), form, metrics))
    filings.sort(key=lambda row: row[0])
    if not filings:
        return None
    latest_end, latest_form, latest_metrics = filings[-1]
    prior_end, prior_form, prior_metrics = filings[-2] if len(filings) > 1 else (None, None, {})
    latest_cash, prior_cash = latest_metrics.get("cash") or {}, prior_metrics.get("cash") or {}
    calculation_rows = calculations or {}
    debt = (calculation_rows.get(latest_form) or {}).get("defined_debt_usd")
    prior_debt = (calculation_rows.get(prior_form) or {}).get("defined_debt_usd") if prior_form else None
    cash_value, debt_value = _decimal(latest_cash.get("value")), _decimal(debt)
    if cash_value is None and debt_value is None:
        return None
    company = facts.get("company") or {}
    latest_debt_source = latest_metrics.get("debt_current") or latest_metrics.get("debt_noncurrent") or {}
    prior_debt_source = prior_metrics.get("debt_current") or prior_metrics.get("debt_noncurrent") or {}
    flag_rows = [row for row in (flags or {}).get("flags", []) if isinstance(row, dict)]
    prior_cash_value, prior_debt_value = _decimal(prior_cash.get("value")), _decimal(prior_debt)
    latest_accession = latest_cash.get("accession") or latest_debt_source.get("accession")
    prior_accession = prior_cash.get("accession") or prior_debt_source.get("accession")
    def has_period_flag(prefix: str, allowed_concepts: set[str], current_total: Decimal | None,
                        prior_total: Decimal | None) -> bool:
        if not prior_end or current_total is None or prior_total is None:
            return False
        for flag in flag_rows:
            if not str(flag.get("key") or "").startswith(prefix):
                continue
            inputs = [row for row in flag.get("inputs", []) if isinstance(row, dict)]
            current_inputs = [row for row in inputs if row.get("slot") == "current"]
            prior_inputs = [row for row in inputs if row.get("slot") == "prior"]
            if not current_inputs or not prior_inputs:
                continue
            if any(row.get("end") != latest_end or row.get("unit") != "USD" for row in current_inputs):
                continue
            if any(row.get("end") != prior_end or row.get("unit") != "USD" for row in prior_inputs):
                continue
            if not set(row.get("concept") for row in inputs).issubset(allowed_concepts):
                continue
            current_sum = sum((_decimal(row.get("value")) or Decimal("0") for row in current_inputs), Decimal("0"))
            prior_sum = sum((_decimal(row.get("value")) or Decimal("0") for row in prior_inputs), Decimal("0"))
            if current_sum == current_total and prior_sum == prior_total:
                return True
        return False

    cash_flag = has_period_flag("declining_cash", {"cash_and_cash_equivalents"}, cash_value, prior_cash_value)
    debt_flag = has_period_flag("rising_debt", {"long_term_debt_current", "long_term_debt_noncurrent"}, debt_value, prior_debt_value)
    return {
        "latest_form": latest_form, "latest_period_end": latest_end,
        "latest_filed": latest_cash.get("filed") or latest_debt_source.get("filed"),
        "latest_source_url": _accession_url(company.get("cik"), latest_accession),
        "cash_usd": str(cash_value) if cash_value is not None else None,
        "prior_cash_usd": str(prior_cash_value) if prior_cash_value is not None else None,
        "prior_period_end": prior_end,
        "prior_source_url": _accession_url(company.get("cik"), prior_accession),
        "defined_debt_usd": str(debt_value) if debt_value is not None else None,
        "prior_defined_debt_usd": str(prior_debt_value) if prior_debt_value is not None else None,
        "cash_flag_available": cash_flag,
        "debt_flag_available": debt_flag,
    }


def _company(report: str, facts: dict | None, credit_facts: dict | None) -> tuple[str, str]:
    for data in (facts, credit_facts):
        company = (data or {}).get("company") or {}
        if company.get("name") or company.get("ticker"):
            return str(company.get("name") or company.get("ticker") or "Company unavailable"), str(company.get("ticker") or "Unavailable")
    match = re.search(r"(?im)^#\s+(?:Credit Challenge Desk:\s*)?(.+?)\s+\(([A-Z0-9][A-Z0-9.\-]{0,14})\)\s*$", report)
    return (match.group(1), match.group(2)) if match else ("Company unavailable", "Unavailable")


def _analysis_date(report: str, facts: dict | None, credit_facts: dict | None) -> str:
    match = re.search(r"(?im)^\*\*Analysis date:\*\*\s*(\d{4}-\d{2}-\d{2})\s*$|^Analysis date:\s*(\d{4}-\d{2}-\d{2})\s*$", report)
    if match:
        return match.group(1) or match.group(2)
    return str((facts or {}).get("as_of") or (credit_facts or {}).get("as_of") or "Unavailable")


def _recommendation(report: str) -> tuple[str, str]:
    section = _section_text(_sections(report), r"Investment Recommendation")
    match = re.search(r"(?im)^\s*\*\*(Buy|Hold|Sell)\*\*\s*(?:[—–-]\s*)?(.*)$", section)
    return (match.group(1).title(), _plain(match.group(2))) if match else ("Unavailable in this report", "")


def _question(report: str, worksheet: str, kind: str, recommendation: str) -> str:
    match = re.search(r"(?im)^\s*>?\s*\*\*The question:\*\*\s*(.+)$", report)
    if match:
        return _plain(match.group(1))
    match = re.search(r"(?im)^\s*Evidence in the next filing that would change the view:\s*(.+)$", worksheet)
    if match:
        return "What evidence in the next filing could change the saved worksheet view? " + _plain(match.group(1))
    if recommendation != "Unavailable in this report":
        return f"What evidence would change the report's saved {recommendation} recommendation?"
    if kind == "credit":
        return "What do the available filings show about the issuer's reported financial cushion and potential pressure?"
    return "What evidence would change the conclusion in the saved report?"


def _resolution(report: str, kind: str, recommendation: str, thesis: str) -> str:
    if recommendation != "Unavailable in this report":
        return f"Saved analyst recommendation: {recommendation}. {thesis}".strip()
    judge = _section_text(_sections(report), r"Credit Review Judge|Judge's assessment|Judge")
    paragraphs = [line.strip() for line in judge.splitlines() if line.strip() and not line.startswith("#")]
    if paragraphs:
        return _plain(paragraphs[0])
    if re.search(r"The desk does not assign a credit rating or predict default", report, re.I):
        return "The desk does not assign a credit rating or predict default."
    if kind == "credit":
        return "A credit resolution is unavailable in the saved report."
    return "A Buy, Hold, or Sell recommendation is unavailable in the saved report."


def _risks(report: str) -> list[str]:
    result = []
    for _, heading, body in _sections(report):
        risk_heading = bool(re.search(r"risk|pressure|evidence gaps|financial flags|credit interpretation", heading, re.I))
        if not risk_heading and not re.search(r"(?im)^\s*[-*]\s*Risk:", body):
            continue
        for line in body.splitlines():
            if line.strip().startswith(("- ", "* ")):
                value = _plain(line)
                if value and not re.search(r"unsupported claim removed|no flag applies only", value, re.I):
                    result.append(value)
    return list(dict.fromkeys(result))[:5]


def _evidence(report: str) -> list[tuple[str, str]]:
    result = []
    for _, heading, body in _sections(report):
        if re.search(r"verification table|audit appendix|source log|^appendix$", heading, re.I):
            continue
        for line in body.splitlines():
            row = line.strip()
            if row.startswith(("- ", "* ")) and re.search(r"(?:10-K|10-Q|8-K|EX-99\.1|SEC|FRED|accession|\]\(https?://|https?://)", row, re.I):
                if not re.search(r"unsupported claim removed|no verifiable filing-line source", row, re.I):
                    result.append((heading, row[2:].strip()))
    return result[:6]


def _source_links(report: str) -> list[tuple[str, str]]:
    result, seen = [], set()
    for match in re.finditer(r"https?://[^\s)<>]+", report):
        url = match.group(0).rstrip(".,;]")
        if url in seen:
            continue
        seen.add(url)
        parts = urlsplit(url)
        result.append((f"{parts.netloc}{parts.path[:50]}", url))
        if len(result) >= 16:
            break
    return result


def _json_for_script(data: dict) -> str:
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def _render_markdown(markdown: str) -> str:
    markdown = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", markdown)
    tokens = MARKDOWN.parse(markdown)
    for token in tokens:
        for child in token.children or []:
            if child.type != "link_open":
                continue
            href = child.attrGet("href") or ""
            scheme = urlsplit(href).scheme.casefold()
            if scheme and scheme not in {"http", "https", "mailto"}:
                child.attrSet("href", "#")
                continue
            child.attrSet("target", "_blank")
            child.attrSet("rel", "noopener noreferrer")
    return MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})


def _money(value, decimals=2) -> str:
    number = _decimal(value)
    return f"USD {number:,.{decimals}f}" if number is not None else "Unavailable"


def _chart_svg(series: dict) -> str:
    observations = series["observations"]
    values = [_decimal(row["value"]) for row in observations]
    low, high = min(values), max(values)
    if high == low:
        y1 = y2 = 50.0
    else:
        span = high - low
        y1 = 82 - float((values[0] - low) / span) * 64
        y2 = 82 - float((values[1] - low) / span) * 64
    aria = html.escape("; ".join(f"{row['period']}: {row['value']} {series['unit']}" for row in observations), quote=True)
    out = [f'<svg class="spark" viewBox="0 0 360 110" role="img" aria-label="{html.escape(series["label"], quote=True)}: {aria}">',
           f'<title>{html.escape(series["label"])}</title>', '<line x1="34" y1="82" x2="326" y2="82" class="axis"/>',
           f'<path d="M 52,{y1:.1f} L 308,{y2:.1f}" class="trend"/>']
    for x, y, row in ((52, y1, observations[0]), (308, y2, observations[1])):
        label = html.escape(f"{row['period']}: {row['value']} {series['unit']}; filed {row.get('filed') or 'date unavailable'}", quote=True)
        out.append(f'<circle cx="{x}" cy="{y:.1f}" r="6" class="point" tabindex="0" aria-label="{label}"><title>{label}</title></circle>')
    out.append("</svg>")
    return "".join(out)


def _chart_cards(charts: list[dict]) -> str:
    if not charts:
        return ""
    cards = []
    for series in charts:
        rows = []
        for row in series["observations"]:
            if row.get("source_url"):
                source = (f'<a href="{html.escape(row["source_url"], quote=True)}" target="_blank" rel="noopener noreferrer">'
                          f'{html.escape(row.get("form") or "SEC filing")}, filed {html.escape(row.get("filed") or "date unavailable")}</a>')
            else:
                source = "Unavailable"
            rows.append('<tr><th scope="row">' + html.escape(row["period"]) + '</th><td>' + html.escape(row["value"]) + " " + html.escape(series["unit"]) + '</td><td>' + source + '</td></tr>')
        cards.append('<article class="chart-card"><h3>' + html.escape(series["label"]) + '</h3>' + _chart_svg(series)
                     + '<table><caption>Comparable reported values</caption><thead><tr><th>Period</th><th>Exact value</th><th>Source</th></tr></thead><tbody>'
                     + "".join(rows) + '</tbody></table></article>')
    return ('<section class="panel" aria-labelledby="charts-title"><h2 id="charts-title">Comparable dated values</h2>'
            '<p>Focus a point with the keyboard or hover over it for the exact value. The table lists the same values.</p><div class="charts">'
            + "".join(cards) + '</div></section>')


def _price_section(data: dict | None, recommendation: str) -> str:
    if not data:
        return '<section class="panel"><h2>Share price scenario</h2><p>Unavailable. The saved report does not include a complete worksheet price and low-case value pair.</p></section>'
    baseline = float(_decimal(data["baseline_price_usd"]))
    low_case = float(_decimal(data["low_case_value_per_share_usd"]))
    low, high = max(0.01, baseline * 0.25), max(baseline * 2, baseline + 1)
    multiple = float(_decimal(data.get("safety_price_multiple")) or Decimal("0.85"))
    baseline_result = price_scenario(baseline, low_case, data.get("liquidity_supported"),
                                     data.get("no_material_unknowns"), multiple)
    baseline_margin = _decimal(baseline_result.get("margin_of_safety_percent"))
    baseline_mos_text = f"{baseline_margin:.2f}%" if baseline_margin is not None else "Unavailable"
    liquidity = _status(data.get("liquidity_supported"))
    unknowns = _status(data.get("no_material_unknowns"))
    liquidity_detail = "unavailable"
    if data.get("client_purchase_size_usd") is not None and data.get("median_daily_dollar_volume_usd") is not None:
        participation = _decimal(data.get("max_volume_participation")) or Decimal("0.10")
        maximum = _decimal(data["median_daily_dollar_volume_usd"]) * participation
        liquidity_detail = f"Client purchase {_money(data['client_purchase_size_usd'])}; maximum under the worksheet rule {_money(maximum)}."
    date = " on " + html.escape(data["price_date"]) if data.get("price_date") else ""
    return (
        '<section class="panel" aria-labelledby="price-title"><h2 id="price-title">Share price scenario</h2>'
        '<p>Scenario only. This changes the worksheet comparison and conviction calculation. It does not change the saved analyst recommendation.</p>'
        '<div class="locked-rec"><strong>Saved analyst recommendation:</strong> <span data-recommendation-locked="true">' + html.escape(recommendation) + '</span> <span>(unchanged)</span></div>'
        '<label for="share-price">Assumed share price (USD per share)</label><div class="slider-row"><input id="share-price" type="range" min="' + f"{low:.2f}" + '" max="' + f"{high:.2f}" + '" step="0.01" value="' + f"{baseline:.2f}" + '" aria-describedby="price-help"><output id="share-price-output" for="share-price">' + f"${baseline:,.2f}" + '</output></div>'
        '<p id="price-help">Saved dated market price' + date + ': <strong>' + f"${baseline:,.2f}" + '</strong>. Low-case value per share: <strong>' + f"${low_case:,.2f}" + '</strong>.</p>'
        '<div class="metrics-grid"><div><span>Margin of safety</span><strong id="mos-output">' + baseline_mos_text + '</strong></div><div><span>Worksheet view</span><strong id="view-output">' + html.escape(baseline_result["view"]) + '</strong></div><div><span>Worksheet conviction</span><strong id="conviction-output">' + html.escape(baseline_result["conviction"]) + '</strong></div></div>'
        '<details><summary>View and conviction rules</summary><ul><li>Margin of safety = (low-case value per share - assumed price) / assumed price × 100.</li>'
        '<li>View is “more than price” when margin is above 0%; otherwise it is “less than price.”</li><li>Price condition: assumed price ≤ ' + f"{multiple * 100:.1f}" + '% of low-case value per share.</li>'
        '<li>Liquidity condition: ' + html.escape(liquidity_detail) + ' Status from the saved worksheet: ' + html.escape(liquidity) + '.</li>'
        '<li>No material unknowns condition: ' + html.escape(unknowns) + ' under the saved worksheet conviction rule.</li>'
        '<li>High conviction requires all three conditions to pass. Any failed condition gives low conviction. An unknown condition gives “not computed” unless another condition fails.</li></ul></details></section>'
    )


def _credit_section(data: dict | None) -> str:
    if not data:
        return '<section class="panel"><h2>Credit stress scenarios</h2><p>Unavailable. The saved report does not contain a usable cash or defined-debt baseline.</p></section>'
    cash, debt = _decimal(data.get("cash_usd")), _decimal(data.get("defined_debt_usd"))
    prior_cash, prior_debt = _decimal(data.get("prior_cash_usd")), _decimal(data.get("prior_defined_debt_usd"))
    cash_slider = ('<label for="cash-decline">Cash decline scenario (0% to 100%)</label><div class="slider-row"><input id="cash-decline" type="range" min="0" max="100" step="1" value="0" aria-describedby="stress-note"><output id="cash-decline-output" for="cash-decline">0%</output></div>' if cash is not None else '<p>Cash scenario: unavailable; the report has no valid cash baseline.</p>')
    debt_slider = ('<label for="debt-increase">Defined-debt increase scenario (0% to 100%)</label><div class="slider-row"><input id="debt-increase" type="range" min="0" max="100" step="1" value="0" aria-describedby="stress-note"><output id="debt-increase-output" for="debt-increase">0%</output></div>' if debt is not None else '<p>Defined-debt scenario: unavailable; the report does not establish its defined debt measure.</p>')
    latest = f"{html.escape(str(data.get('latest_form') or 'Filing'))}, period ended {html.escape(str(data.get('latest_period_end') or 'Unavailable'))}, filed {html.escape(str(data.get('latest_filed') or 'Unavailable'))}"
    source = f'<a href="{html.escape(data["latest_source_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Source filing</a>' if data.get("latest_source_url") else "Source filing unavailable"
    previous = f"Previous period ended {html.escape(str(data['prior_period_end']))}" if data.get("prior_period_end") else "Previous comparable filing unavailable"
    if data.get("prior_source_url"):
        previous += f' · <a href="{html.escape(data["prior_source_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Source filing</a>'
    cash_text = _money(cash / Decimal("1000000")) + " million" if cash is not None else "Unavailable"
    debt_text = _money(debt / Decimal("1000000")) + " million" if debt is not None else "Unavailable"
    baseline_result = credit_scenario(cash, debt, 0, 0)
    stressed_net_debt = _money(_decimal(baseline_result["stressed_net_debt_usd"]) / Decimal("1000000")) + " million" if baseline_result["stressed_net_debt_usd"] is not None else "Unavailable"
    cash_flag_text = "Unavailable"
    if data.get("cash_flag_available") and prior_cash is not None and cash is not None:
        cash_flag_text = ("triggered: reported cash is below the prior reported balance" if cash < prior_cash
                          else "no flag: reported cash is not below the prior reported balance")
    debt_flag_text = "Unavailable"
    if data.get("debt_flag_available") and prior_debt is not None and debt is not None:
        debt_flag_text = ("triggered: reported defined debt is above the prior reported balance" if debt > prior_debt
                          else "no flag: reported defined debt is not above the prior reported balance")
    return (
        '<section class="panel" aria-labelledby="credit-title"><h2 id="credit-title">Credit stress scenarios</h2>'
        '<p id="stress-note">Scenarios apply percentage changes to reported balances. They are not forecasts, ratings, or distress thresholds. The page does not assign a “serious credit issues” threshold.</p>'
        '<p>Latest reported baseline: ' + latest + '. ' + source + '. ' + previous + '.</p>'
        '<div class="scenario-controls">' + cash_slider + debt_slider + '</div>'
        '<div class="metrics-grid"><div><span>Stressed cash (USD millions)</span><strong id="stressed-cash">' + html.escape(cash_text) + '</strong></div>'
        '<div><span>Stressed defined debt (USD millions)</span><strong id="stressed-debt">' + html.escape(debt_text) + '</strong></div>'
        '<div><span>Stressed defined net debt (USD millions)</span><strong id="stressed-net-debt">' + html.escape(stressed_net_debt) + '</strong></div></div>'
        '<h3>Related directional flags</h3><p>These checks use the report’s own direction rules and prior reported balances. They do not measure severity.</p>'
        '<ul><li>Declining cash: <strong id="cash-flag">' + html.escape(cash_flag_text) + '</strong></li>'
        '<li>Rising defined debt: <strong id="debt-flag">' + html.escape(debt_flag_text) + '</strong></li></ul>'
        '<details><summary>Reported balances and scenario formulas</summary><ul><li>Reported cash: ' + html.escape(cash_text) + '.</li>'
        '<li>Reported defined debt: ' + html.escape(debt_text) + '.</li><li>Stressed cash = reported cash × (1 - cash decline percentage).</li>'
        '<li>Stressed defined debt = reported defined debt × (1 + debt increase percentage).</li><li>Stressed defined net debt = stressed defined debt - stressed cash.</li>'
        '<li>Declining-cash check: stressed cash &lt; prior cash. Prior cash: ' + (html.escape(_money(prior_cash / Decimal("1000000")) + " million") if prior_cash is not None else "Unavailable") + '.</li>'
        '<li>Rising-debt check: stressed defined debt &gt; prior defined debt. Prior defined debt: ' + (html.escape(_money(prior_debt / Decimal("1000000")) + " million") if prior_debt is not None else "Unavailable") + '.</li></ul></details></section>'
    )


def strip_leading_brief_link(report: str) -> str:
    report = report.lstrip()
    return ANCHOR_RE.sub("", report, count=1).lstrip() if ANCHOR_RE.match(report) else report


def _brief_anchor(report: str) -> str:
    report = strip_leading_brief_link(report)
    return '<a href="' + quote(BRIEF_NAME, safe="._-") + '" target="_blank" rel="noopener noreferrer">Open interactive investor brief</a> ' + BRIEF_MARKER + "\n\n" + report


def prefix_brief_link(markdown: str, prefix: str) -> str:
    """Prefix the generated brief link when an appendix is inlined in One Desk."""
    return ANCHOR_RE.sub(lambda match: match.group(0).replace(match.group(1), prefix.rstrip("/") + "/" + match.group(1)), markdown)


def _brief_html(report: str, report_path: Path, kind: str, directories: list[Path]) -> str:
    facts, _ = _find_json(directories, "facts.json", lambda row: "concepts" in row)
    credit_facts, credit_dir = _find_json(directories, "facts.json", lambda row: "metrics_by_filing" in row)
    credit_calculations = _load_json(credit_dir, "calculations.json") if credit_dir else None
    credit_flags = _load_json(credit_dir, "financial_flags.json") if credit_dir else None
    rules = _worksheet_rules()
    worksheet = _worksheet_text(report, directories)
    price_data = _price_inputs(worksheet, rules)
    stress_data = _credit_scenario(credit_facts, credit_calculations, credit_flags)
    company_data = facts or credit_facts
    company = (company_data or {}).get("company") or {}
    title_match = re.search(r"(?im)^#\s+(?:Credit Challenge Desk:\s*)?(.+?)\s+\(([A-Z0-9][A-Z0-9.\-]{0,14})\)\s*$", report)
    company_name = str(company.get("name") or (title_match.group(1) if title_match else "Company unavailable"))
    ticker = str(company.get("ticker") or (title_match.group(2) if title_match else "Unavailable"))
    date_match = re.search(r"(?im)^\*\*Analysis date:\*\*\s*(\d{4}-\d{2}-\d{2})\s*$|^Analysis date:\s*(\d{4}-\d{2}-\d{2})\s*$", report)
    analysis_date = date_match.group(1) or date_match.group(2) if date_match else str((facts or credit_facts or {}).get("as_of") or "Unavailable")
    recommendation, thesis = _recommendation(report)
    sections = _sections(report)
    resolution = _resolution(report, kind, recommendation, thesis)
    question = _question(report, worksheet, kind, recommendation)
    risks, evidence = _risks(report), _evidence(report)
    charts = _equity_charts(facts) + _credit_charts(credit_facts, credit_calculations)
    sources = _source_links(report)
    if recommendation != "Unavailable in this report":
        situation = f"{company_name} ({ticker}); analysis date {analysis_date}. The brief shows the recommendation saved in the report."
    else:
        situation = f"{company_name} ({ticker}); analysis date {analysis_date}. This brief summarizes the saved {kind.replace('-', ' ')} report."
    complication = risks[0] if risks else "Unavailable in the saved report."
    evidence_html = "".join('<details class="evidence"><summary>' + html.escape(heading or "Saved evidence") + '</summary>' + _render_markdown(body) + '</details>' for heading, body in evidence)
    evidence_html = evidence_html or '<p>Unavailable in the saved report.</p>'
    risk_html = "<ul>" + "".join("<li>" + html.escape(item) + "</li>" for item in risks) + "</ul>" if risks else '<p>Unavailable in the saved report.</p>'
    source_html = "".join('<li><a href="' + html.escape(url, quote=True) + '" target="_blank" rel="noopener noreferrer">' + html.escape(label) + '</a></li>' for label, url in sources)
    source_html = "<ul class=\"source-list\">" + source_html + "</ul>" if source_html else '<p>Unavailable in the saved report.</p>'
    calc_details = []
    if worksheet:
        calculation_text = _section_text(_sections(worksheet), r"Owner cash flow and value range|Debt and parent|Liquidity|Live release view|Not known")
        if calculation_text:
            calc_details.append('<details><summary>Worksheet calculations and inputs</summary>' + _render_markdown(calculation_text[:18000]) + '</details>')
    if credit_facts:
        credit_text = _section_text(sections, r"What the filings show|Financial flags|Credit interpretation")
        if credit_text:
            calc_details.append('<details><summary>Credit calculations and reported flags</summary>' + _render_markdown(credit_text[:18000]) + '</details>')
    calc_html = "".join(calc_details) or '<p>Unavailable in the saved report.</p>'
    appendix = quote(report_path.name, safe="._-")
    type_label = {"equity": "Equity report", "credit": "Credit report", "one-desk": "One Desk report"}.get(kind, "Investor report")
    script_data = _json_for_script({"priceScenario": price_data, "creditScenario": stress_data})
    css = ":root{color-scheme:light;--ink:#172534;--muted:#536476;--line:#d5dde5;--surface:#fff;--wash:#f2f6f9;--accent:#155e75;--accent2:#d97706}*{box-sizing:border-box}body{margin:0;background:var(--wash);color:var(--ink);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}header{padding:2.4rem max(1rem,calc((100vw - 1120px)/2));background:#123244;color:#fff}header .eyebrow{font-size:.82rem;letter-spacing:.12em;text-transform:uppercase;color:#b7d9e4}h1{line-height:1.12;margin:.35rem 0;font-size:clamp(2rem,5vw,3.3rem)}header p{margin:.35rem 0;color:#e4eef2}a{color:#075985;text-underline-offset:3px}header a{color:#d9f0ff}.wrap{max-width:1120px;margin:1.25rem auto;padding:0 1rem}.scqr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.9rem}.panel,.scqr article,.chart-card{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:1rem 1.15rem;box-shadow:0 2px 7px #1232440d}.scqr article{border-top:4px solid var(--accent)}h2{font-size:1.3rem;margin:.1rem 0 .7rem}h3{font-size:1.05rem;margin:.8rem 0 .4rem}.panel{margin:1rem 0}.muted,small{color:var(--muted)}.pill{display:inline-block;border:1px solid #aac5d1;border-radius:999px;padding:.2rem .65rem;margin:.35rem .3rem .1rem 0;font-size:.9rem}.locked-rec{padding:.7rem;background:#eef6f8;border-left:4px solid var(--accent);margin:.8rem 0}label{display:block;font-weight:650;margin-top:.7rem}.slider-row{display:flex;align-items:center;gap:1rem}.slider-row input{width:100%;accent-color:var(--accent)}output{font-variant-numeric:tabular-nums;font-weight:700;min-width:7rem;text-align:right}.metrics-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem;margin:1rem 0}.metrics-grid>div{background:#f2f6f9;border:1px solid var(--line);border-radius:10px;padding:.8rem}.metrics-grid span{display:block;font-size:.85rem;color:var(--muted)}.metrics-grid strong{display:block;margin-top:.25rem;font-size:1.08rem;overflow-wrap:anywhere}details{border-top:1px solid var(--line);padding:.65rem 0;margin-top:.5rem}summary{cursor:pointer;font-weight:650}summary:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #f59e0b;outline-offset:3px}.charts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem}.chart-card{box-shadow:none}.spark{width:100%;height:auto;overflow:visible}.axis{stroke:#9eacb8;stroke-width:1}.trend{fill:none;stroke:var(--accent);stroke-width:3}.point{fill:var(--accent2);stroke:#fff;stroke-width:2;cursor:help}.point:focus{stroke:#172534;stroke-width:4}.chart-card table{width:100%;border-collapse:collapse;font-size:.87rem}.chart-card caption{text-align:left;font-weight:650;margin:.35rem 0}.chart-card th,.chart-card td{border-bottom:1px solid var(--line);padding:.4rem;text-align:left;vertical-align:top;overflow-wrap:anywhere}.scenario-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}.source-list{columns:2}.footer{font-size:.9rem;color:var(--muted);margin:1.5rem 0 2.5rem}ul{padding-left:1.35rem}li{margin:.35rem 0}blockquote{border-left:3px solid var(--line);padding-left:.8rem;color:var(--muted)}@media(max-width:720px){.wrap{margin:.7rem auto}.scqr,.charts,.scenario-controls{grid-template-columns:1fr}.metrics-grid{grid-template-columns:1fr}.slider-row{align-items:flex-start;flex-direction:column;gap:.3rem}.slider-row output{text-align:left}.source-list{columns:1}header{padding:1.5rem 1rem}.chart-card{padding:.8rem}.chart-card table{font-size:.78rem}}"
    js = """(() => {
const data=JSON.parse(document.getElementById('brief-data').textContent);
const fmtUsd=value=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(value);
const fmtPct=value=>Number.isFinite(value)?value.toFixed(2)+'%':'Unavailable';
const fmtMillions=value=>Number.isFinite(value)?(value/1000000).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})+' million':'Unavailable';
const renderPrice=()=>{const s=data.priceScenario,slider=document.getElementById('share-price');if(!s||!slider)return;const price=Number(slider.value),low=Number(s.low_case_value_per_share_usd);document.getElementById('share-price-output').textContent=fmtUsd(price);const valid=Number.isFinite(price)&&price>0&&Number.isFinite(low),margin=valid?(low-price)/price*100:NaN,view=valid?(margin>0?'more than price':'less than price'):'not computed',pricePass=valid?price<=Number(s.safety_price_multiple)*low:null,states=[pricePass,s.liquidity_supported,s.no_material_unknowns],conviction=states.includes(false)?'low':states.every(value=>value===true)?'high':'not computed';document.getElementById('mos-output').textContent=fmtPct(margin);document.getElementById('view-output').textContent=view;document.getElementById('conviction-output').textContent=conviction;};
const renderCredit=()=>{const s=data.creditScenario;if(!s)return;const cashSlider=document.getElementById('cash-decline'),debtSlider=document.getElementById('debt-increase'),cashPct=cashSlider?Number(cashSlider.value):0,debtPct=debtSlider?Number(debtSlider.value):0,cash=s.cash_usd===null?NaN:Number(s.cash_usd)*(1-cashPct/100),debt=s.defined_debt_usd===null?NaN:Number(s.defined_debt_usd)*(1+debtPct/100),cashOutput=document.getElementById('cash-decline-output'),debtOutput=document.getElementById('debt-increase-output');if(cashOutput)cashOutput.textContent=cashPct+'%';if(debtOutput)debtOutput.textContent=debtPct+'%';document.getElementById('stressed-cash').textContent=fmtMillions(cash);document.getElementById('stressed-debt').textContent=fmtMillions(debt);document.getElementById('stressed-net-debt').textContent=Number.isFinite(cash)&&Number.isFinite(debt)?fmtMillions(debt-cash):'Unavailable';const priorCash=s.prior_cash_usd===null?NaN:Number(s.prior_cash_usd),priorDebt=s.prior_defined_debt_usd===null?NaN:Number(s.prior_defined_debt_usd);document.getElementById('cash-flag').textContent=s.cash_flag_available&&Number.isFinite(cash)&&Number.isFinite(priorCash)?(cash<priorCash?'triggered: stressed cash is below the prior reported balance':'no flag: stressed cash is not below the prior reported balance'):'Unavailable';document.getElementById('debt-flag').textContent=s.debt_flag_available&&Number.isFinite(debt)&&Number.isFinite(priorDebt)?(debt>priorDebt?'triggered: stressed defined debt is above the prior reported balance':'no flag: stressed defined debt is not above the prior reported balance'):'Unavailable';};
['share-price','cash-decline','debt-increase'].forEach(id=>{const node=document.getElementById(id);if(node)node.addEventListener('input',id==='share-price'?renderPrice:renderCredit);});renderPrice();renderCredit();
})();"""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; img-src \'none\'; connect-src \'none\'; object-src \'none\'; base-uri \'none\'">'
        '<title>' + html.escape(company_name + " investor brief") + '</title><style>' + css + '</style></head><body>'
        '<header><div class="eyebrow">' + html.escape(type_label) + '</div><h1>' + html.escape(company_name) + ' (' + html.escape(ticker) + ')</h1>'
        '<p>Analysis date: ' + html.escape(analysis_date) + '</p><p><span class="pill">Saved recommendation: ' + html.escape(recommendation) + '</span></p>'
        '<p><a href="' + appendix + '" target="_blank" rel="noopener noreferrer">Open the full Markdown appendix in a new tab</a></p></header>'
        '<main class="wrap"><section class="scqr" aria-label="Situation, Complication, Question, Resolution">'
        '<article><h2>Situation</h2><p>' + html.escape(situation) + '</p></article><article><h2>Complication</h2><p>' + html.escape(complication) + '</p></article>'
        '<article><h2>Question</h2><p>' + html.escape(question) + '</p></article><article><h2>Resolution</h2><p>' + html.escape(resolution) + '</p></article></section>'
        '<section class="panel"><h2>Brief summary</h2><p>' + html.escape(resolution) + '</p></section>'
        + (_price_section(price_data, recommendation) if kind in {"equity", "one-desk"} else "")
        + (_credit_section(stress_data) if kind in {"credit", "one-desk"} else "")
        + _chart_cards(charts) + '<section class="panel"><h2>Key evidence</h2>' + evidence_html + '</section>'
        + '<section class="panel"><h2>Risks and evidence gaps</h2>' + risk_html + '</section>'
        + '<section class="panel"><h2>Calculation details</h2>' + calc_html + '</section>'
        + '<section class="panel"><h2>Source links</h2>' + source_html + '</section>'
        + '<p class="footer">This brief summarizes the saved report. Read the Markdown appendix for verification tables, source logs, and unresolved evidence.</p></main>'
        + '<script id="brief-data" type="application/json">' + script_data + '</script><script>' + js + '</script></body></html>\n'
    )


def generate_investor_brief(report_path: str | Path, *, kind: str,
                            data_dirs: list[str | Path] | None = None,
                            html_path: str | Path | None = None) -> Path:
    """Write a self-contained brief and add its new-tab link to the Markdown report."""
    report_path = Path(report_path).resolve()
    report = report_path.read_text(encoding="utf-8")
    clean_report = strip_leading_brief_link(report)
    directories = _unique_dirs([report_path.parent, *(data_dirs or [])])
    output = Path(html_path).resolve() if html_path else report_path.with_name(BRIEF_NAME)
    output.write_text(_brief_html(clean_report, report_path, kind, directories), encoding="utf-8", newline="\n")
    linked = _brief_anchor(clean_report)
    if linked != report:
        report_path.write_text(linked, encoding="utf-8", newline="\n")
    return output

