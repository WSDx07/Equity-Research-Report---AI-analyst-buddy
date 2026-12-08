"""Build a one-page PNG summary from a saved One Desk run."""
from __future__ import annotations

import html
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

VIEWPORT = {"width": 1536, "height": 1024}
RATINGS = ("Strong Buy", "Moderate Buy", "Buy", "Outperform", "Hold", "Neutral",
           "Underperform", "Sell", "Strong Sell", "Not Rated")
SOURCE_RE = re.compile(r"[—–-]\s*((?:10-K|10-Q|8-K|EX-99\.1|Form\s+10)[^:]*?line\s+\d+)\s*:", re.I)


def _load_json(path: Path | None) -> dict[str, Any]:
    if not path or not path.is_file():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def _load_text(path: Path | None) -> str:
    try:
        return path.read_text(encoding="utf-8") if path and path.is_file() else ""
    except OSError:
        return ""


def _local(run_dir: Path, candidate: Any) -> Path | None:
    if not candidate:
        return None
    path = Path(str(candidate))
    if not path.is_absolute():
        path = run_dir / path
    try:
        path = path.resolve()
        return path if path.is_relative_to(run_dir.resolve()) and path.is_file() else None
    except (OSError, RuntimeError):
        return None


def _clean(value: Any, limit: int = 220) -> str:
    text = str(value or "")
    for bad, good in {"â€™": "’", "â€œ": "“", "â€": "”", "â€‘": "‑",
                      "â€“": "–", "â€”": "—", "Ã—": "×"}.items():
        text = text.replace(bad, good)
    text = re.sub(r"\[([^\]]+)\]\((?:<)?[^)]+(?:>)?\)", r"\1", text)
    text = re.sub(r"[*_#]", "", text)
    text = re.sub(r"\s+", " ", text).strip(" \t\r\n-:;")
    if len(text) > limit:
        text = (text[:limit - 1].rsplit(" ", 1)[0] or text[:limit - 1]) + "…"
    return text


def _section(markdown: str, title: str) -> str:
    headings = list(re.finditer(r"^(#{1,6})\s+(.+?)\s*#*\s*$", markdown, re.M))
    for i, match in enumerate(headings):
        if match.group(2).strip().casefold() == title.casefold():
            level = len(match.group(1))
            end = next((h.start() for h in headings[i + 1:] if len(h.group(1)) <= level), len(markdown))
            return markdown[match.end():end].strip()
    return ""


def _items(markdown: str, heading: str, limit: int = 3, citations: bool = False) -> list[dict[str, str]]:
    result = []
    for line in _section(markdown, heading).splitlines():
        line = line.strip()
        if not line.startswith("- "):
            continue
        line = line[2:]
        if line.casefold().startswith(("unsupported claim removed", "insight:", "judgment:")):
            continue
        source = SOURCE_RE.search(line)
        if citations and not source:
            continue
        source_text = source.group(1) if source else "Saved report"
        if source:
            line = line[:source.start()]
        result.append({"text": _clean(line, 205), "source": source_text})
        if len(result) >= limit:
            break
    return result


def _recommendation(report: str) -> tuple[str, str]:
    section = _section(report, "Investment Recommendation")
    options = "|".join(re.escape(r) for r in sorted(RATINGS, key=len, reverse=True))
    match = re.search(r"\*\*(" + options + r")\*\*", section, re.I)
    if not match:
        return "", ""
    rating = next((r for r in RATINGS if r.casefold() == match.group(1).casefold()), match.group(1))
    body = re.sub(r"^\s*(?:[—–:-]\s*)?", "", section[match.end():])
    body = re.split(r"\n(?:The advisor['’]s thesis|Deciding metric unavailable:|[-*]\s*Risk:|Insight:)",
                    body, maxsplit=1, flags=re.I)[0]
    return rating, _clean(body, 390)


def _decimal(value: Any) -> Decimal | None:
    try:
        return None if value is None or isinstance(value, bool) else Decimal(str(value).replace(",", ""))
    except (InvalidOperation, ValueError):
        return None


def _fact(facts: dict[str, Any], concept: str, slot: str = "current") -> tuple[Decimal | None, dict[str, Any]]:
    concept_row = (facts.get("concepts") or {}).get(concept) or {}
    row = concept_row.get(slot) or {} if isinstance(concept_row, dict) else {}
    if isinstance(row, dict):
        return _decimal(row.get("val", row.get("value"))), row
    return _decimal(row), {}


def _money(value: Decimal | None) -> str:
    if value is None:
        return "Unavailable"
    amount, suffix = abs(value), ""
    if amount >= Decimal("1000000000"):
        amount, suffix = amount / Decimal("1000000000"), "B"
    elif amount >= Decimal("1000000"):
        amount, suffix = amount / Decimal("1000000"), "M"
    elif amount >= Decimal("1000"):
        amount, suffix = amount / Decimal("1000"), "K"
    number = f"{amount:,.3f}".rstrip("0").rstrip(".")
    return ("−" if value < 0 else "") + "$" + number + suffix


def _reported_metric(report: str, label: str) -> str:
    match = re.search(r"^\|\s*" + re.escape(label) + r"\s*\|\s*([^|]+)", report, re.I | re.M)
    return _clean(match.group(1), 26) if match else ""


def _reported_money(report: str, label: str) -> str:
    match = re.search(r"^\|\s*" + re.escape(label) + r"\s*\|\s*([-+]?[\d,]+)\s*USD\b",
                      report, re.I | re.M)
    return _money(_decimal(match.group(1))) if match else ""


def _period_source(row: dict[str, Any], facts: dict[str, Any]) -> str:
    end = row.get("end") or facts.get("fiscal_year_end")
    if row.get("fp") == "FY" and end:
        period = f"FY ended {end}"
    elif row.get("start") and end:
        period = f"{row['start']} to {end}"
    elif end:
        period = f"as of {end}"
    else:
        period = "period in saved facts"
    if row.get("form") and row.get("filed"):
        period += f" • {row['form']} filed {row['filed']}"
    return period


def _metrics(facts: dict[str, Any], report: str) -> list[dict[str, str]]:
    revenue, rev_row = _fact(facts, "total_revenue")
    prior, _ = _fact(facts, "total_revenue", "prior")
    operating, _ = _fact(facts, "operating_income")
    cash, _ = _fact(facts, "cash_from_operations")
    capex, _ = _fact(facts, "additions_to_property_and_equipment")
    growth = (revenue - prior) / prior * 100 if revenue is not None and prior not in (None, 0) else None
    margin = operating / revenue * 100 if operating is not None and revenue not in (None, 0) else None
    fcf = cash - abs(capex) if cash is not None and capex is not None else None
    op_value, op_row = _fact(facts, "operating_income")
    cash_row = _fact(facts, "cash_from_operations")[1]
    capex_row = _fact(facts, "additions_to_property_and_equipment")[1]
    growth_table = _reported_metric(report, "Revenue growth")
    margin_table = _reported_metric(report, "Operating margin")
    fcf_table = _reported_money(report, "Free cash flow")
    fallback_revenue = _reported_money(report, "total revenue current")
    fcf_row = cash_row or capex_row
    return [
        {"label": "Revenue", "value": _money(revenue) if revenue is not None else fallback_revenue or "Unavailable",
         "detail": f"Reported USD • {_period_source(rev_row, facts)}" if revenue is not None else "From saved report" if fallback_revenue else "Missing in saved facts"},
        {"label": "Revenue growth", "value": f"{growth:.2f}%" if growth is not None else growth_table or "Unavailable",
         "detail": f"Calc: ({_money(revenue)} − {_money(prior)}) ÷ {_money(prior)} • USD • {_period_source(rev_row, facts)}"
         if growth is not None else "From saved report table" if growth_table else "Missing in saved facts"},
        {"label": "Operating margin", "value": f"{margin:.2f}%" if margin is not None else margin_table or "Unavailable",
         "detail": f"Calc: {_money(op_value)} ÷ {_money(revenue)} • USD • {_period_source(op_row, facts)}"
         if margin is not None else "From saved report table" if margin_table else "Missing in saved facts"},
        {"label": "Free cash flow", "value": _money(fcf) if fcf is not None else fcf_table or "Unavailable",
         "detail": f"Calc: {_money(cash)} − {_money(abs(capex))} • USD • {_period_source(fcf_row, facts)}"
         if fcf is not None else "From saved report table" if fcf_table else "Missing in saved facts"},
    ]


def _flag_rows(flags: dict[str, Any]) -> list[dict[str, str]]:
    statuses = {"triggered": "TRIGGERED", "no_flag": "NO FLAG ON CHECKED METRIC",
                "insufficient_evidence": "INSUFFICIENT EVIDENCE"}
    rows = flags.get("flags") or []
    if not isinstance(rows, list):
        return []
    return [{"label": _clean(row.get("label") or row.get("key"), 48),
             "status": statuses.get(str(row.get("status")), str(row.get("status", "unavailable")).upper()),
             "text": _clean(row.get("note") or row.get("calculation") or "No detail saved.", 125)}
            for row in rows[:3] if isinstance(row, dict)]


def _risk_rows(report: str) -> list[dict[str, str]]:
    result = []
    for line in _section(report, "Investment Recommendation").splitlines():
        match = re.match(r"\s*[-*]\s*Risk:\s*(.+)", line, re.I)
        if match:
            result.append({"text": _clean(match.group(1), 150), "source": "Advisor risk"})
        if len(result) == 3:
            break
    return result


def _date(metadata: dict[str, Any], facts: dict[str, Any], report: str, seeker: str) -> str:
    candidates = (facts.get("as_of"),
                  re.search(r"^Analysis date:\s*(\d{4}-\d{2}-\d{2})", report, re.M),
                  re.search(r"^Run date:\s*(\d{4}-\d{2}-\d{2})", seeker, re.M),
                  str(metadata.get("started_at", ""))[:10])
    for value in candidates:
        value = value.group(1) if isinstance(value, re.Match) else value
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value or "")):
            return str(value)
    return "Unavailable"


def _rows(items: list[dict[str, str]], empty: str, kind: str = "") -> str:
    if not items:
        return f'<div class="empty">{html.escape(empty)}</div>'
    rows = []
    for i, item in enumerate(items, 1):
        label = f'<b>{html.escape(item["label"])}</b> ' if item.get("label") else ""
        status = f'<span class="status">{html.escape(item["status"])}</span>' if item.get("status") else ""
        source = f'<small>{html.escape(item["source"])}</small>' if item.get("source") else ""
        rows.append(f'<article class="row {kind}"><i>{i:02d}</i><div><div class="row-text">{label}'
                    f'{html.escape(item.get("text", ""))}{status}</div>{source}</div></article>')
    return "".join(rows)


def _html(data: dict[str, Any]) -> str:
    metrics = "".join(f'<article><b>{html.escape(r["label"].upper())}</b><strong>{html.escape(r["value"])}</strong>'
                      f'<small>{html.escape(r["detail"])}</small></article>' for r in data["metrics"])
    flags = "".join(f'<article class="flag"><b>{html.escape(r["label"])}</b><span class="status">'
                    f'{html.escape(r["status"])}</span><small>{html.escape(r["text"])}</small></article>'
                    for r in data["flags"]) or '<div class="empty">No financial flags were saved for this run.</div>'
    artifacts = " · ".join(data["artifacts"]) or "No source artifacts found"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=1536, initial-scale=1"><title>{html.escape(data["name"])} — One Desk</title>
<style>
*{{box-sizing:border-box}}html,body{{margin:0;width:1536px;height:1024px;overflow:hidden}}
body{{font-family:Arial,Helvetica,sans-serif;color:#17191d;background:#fff}}
.top{{height:58px;padding:0 44px;display:flex;align-items:center;gap:22px;color:#fff;background:linear-gradient(105deg,#0737bb,#001fac)}}
.brand{{font-size:36px;font-weight:900;letter-spacing:1px}}.divider{{height:36px;border-left:2px solid white}}.desk{{font-size:22px;font-weight:800}}
.tag{{margin-left:auto;border:1px solid white;padding:8px 14px;font-size:14px;font-weight:800}}
main{{height:966px;padding:0 24px;display:grid;grid-template-rows:52px 46px 142px 94px 350px 178px 32px;gap:8px}}
.title{{display:flex;align-items:center;justify-content:space-between}}h1{{font-size:30px;margin:0;font-weight:900}}
.ticker{{color:#555;font-size:22px}}.date{{background:#0b38c7;color:white;padding:9px 16px;font-size:15px;font-weight:900}}
nav{{display:flex;align-items:stretch;gap:8px;border-bottom:3px solid #183fd3}}nav span{{min-width:172px;padding:12px 20px 9px;text-align:center;background:#e7e8eb;font-weight:900;font-size:15px}}nav .active{{background:#153bd0;color:#fff}}
.hero{{display:grid;grid-template-columns:34% 1fr;padding:10px 0;border-bottom:2px solid #1740da}}.decision{{background:#27292d;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;overflow:hidden}}
.decision strong{{font-size:42px;line-height:1;font-weight:900}}.decision small{{margin-top:8px;padding:0 12px;font-size:14px}}
.thesis{{padding:2px 20px;border-left:2px solid #aeb2b8;margin-left:20px;overflow:hidden}}.thesis h2{{font-size:27px;line-height:1.1;margin:0 0 7px}}.thesis p{{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;font-size:18px;line-height:1.34;margin:0;max-height:73px;overflow:hidden}}
.metrics{{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:2px solid #1740da;overflow:hidden}}.metrics article{{padding:4px 20px;border-right:1px solid #c7c9cc;overflow:hidden}}.metrics article:last-child{{border:0}}
.metrics b{{display:block;font-size:13px;color:#444;font-weight:900}}.metrics strong{{display:block;margin:2px 0;color:#0b35bb;font-size:28px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.metrics small{{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;color:#555;font-size:10px;line-height:1.15;max-height:23px;overflow:hidden}}
.grid{{display:grid;grid-template-columns:1.55fr 1fr;gap:24px;overflow:hidden}}.left{{display:grid;grid-template-rows:212px 128px;gap:10px;min-width:0}}
.panel{{background:#f3f4f5;min-width:0;overflow:hidden}}.heading{{height:34px;padding:7px 15px;background:#696a6b;color:#fff;font-size:18px;line-height:20px;font-weight:900}}
.rows{{padding:4px 10px}}.row{{min-height:53px;display:flex;align-items:center;gap:12px;padding:4px 8px;border-bottom:1px solid #dedfe1;overflow:hidden}}.row:last-child{{border:0}}
.row i{{display:flex;flex:0 0 35px;width:35px;height:29px;justify-content:center;align-items:center;background:#123bd2;color:#fff;font-size:14px;font-style:normal;font-weight:900}}
.row>div{{min-width:0;flex:1}}.row-text{{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;font-size:14px;line-height:1.23}}.row b{{font-weight:900}}
.row small{{display:block;margin-top:2px;color:#3653a3;font-size:10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.empty{{padding:14px 12px;color:#555;font-size:14px;line-height:1.35}}
.left>.panel:first-child .row{{min-height:51px;padding:3px 8px}}.left>.panel:first-child .row-text{{font-size:13px;line-height:1.2}}
.left>.panel:last-child .row{{min-height:38px;padding:3px 8px}}.left>.panel:last-child .row-text{{-webkit-line-clamp:2;font-size:12px;line-height:1.16}}.left>.panel:last-child .row small{{display:none}}
.right{{height:350px}}.right .row{{min-height:77px;align-items:flex-start;padding-top:11px}}.right .row-text{{-webkit-line-clamp:3;font-size:15px}}
.bottom{{overflow:hidden}}.bottom-heading{{height:34px;padding:7px 16px;background:#696a6b;color:#fff;font-size:18px;font-weight:900}}
.bottom-grid{{height:144px;padding-top:7px;display:grid;grid-template-columns:1.72fr 1fr;gap:20px}}.flags{{overflow:hidden}}
.flag{{min-height:39px;display:grid;grid-template-columns:210px 172px 1fr;align-items:center;gap:10px;padding:4px 10px;border-bottom:1px solid #dfe0e1;background:#f3f4f5}}
.flag b{{font-size:13px;line-height:1.15}}.status{{display:inline-block;max-width:100%;padding:3px 7px;background:#dce5ff;color:#0b37bc;font-size:10px;line-height:1.15;font-weight:900;text-align:center}}.flag small{{font-size:10px;line-height:1.2;max-height:27px;overflow:hidden}}
.risks{{padding:10px 15px;background:#e4eaff;border-left:2px solid #aeb2b8;overflow:hidden}}.risks .heading{{height:auto;padding:0 0 7px;color:#1339bd;background:transparent}}
.risks .row{{min-height:29px;padding:3px 0;gap:8px;background:transparent;border-color:#cad4f2}}.risks .row i{{flex-basis:25px;width:25px;height:22px;font-size:11px}}.risks .row-text{{-webkit-line-clamp:2;font-size:11px;line-height:1.18}}.risks small{{display:none}}
footer{{display:flex;align-items:center;padding:0 10px;border-top:2px solid #1740da;color:#4c4e52;font-size:10px;white-space:nowrap;overflow:hidden}}
</style></head><body>
<header class="top"><span class="brand">ONE DESK</span><span class="divider"></span><span class="desk">EQUITY RESEARCH</span><span class="tag">VISUAL SUMMARY • SAVED RUN</span></header><main>
<section class="title"><h1>{html.escape(data["name"])} <span class="ticker">| {html.escape(data["ticker"])}</span></h1><span class="date">{html.escape(data["date"])}</span></section>
<nav><span class="active">SUMMARY</span><span>FINANCIALS &amp; RISKS</span><span>SOURCES &amp; VERIFICATION</span><span>FULL REPORT</span></nav>
<section class="hero"><div class="decision"><strong>{html.escape(data["decision"])}</strong><small>{html.escape(data["decision_detail"])}</small></div><div class="thesis"><h2>{html.escape(data["headline"])}</h2><p>{html.escape(data["thesis"])}</p></div></section>
<section class="metrics">{metrics}</section>
<section class="grid"><div class="left"><section class="panel"><div class="heading">{html.escape(data["evidence_title"])}</div><div class="rows">{_rows(data["evidence"], "No report evidence is available.")}</div></section>
<section class="panel"><div class="heading">{html.escape(data["open_title"])}</div><div class="rows">{_rows(data["open"], data["open_empty"])}</div></section></div>
<section class="panel right"><div class="heading">{html.escape(data["developments_title"])}</div><div class="rows">{_rows(data["developments"], data["developments_empty"])}</div></section></section>
<section class="bottom"><div class="bottom-heading">{html.escape(data["bottom_title"])}</div><div class="bottom-grid"><div class="flags">{flags}</div>
<aside class="risks"><div class="heading">{html.escape(data["risks_title"])}</div><div class="rows">{_rows(data["risks"], data["risks_empty"], "risk")}</div></aside></div></section>
<footer>{html.escape(data["footer"])} &nbsp; • &nbsp; Artifacts: {html.escape(artifacts)}</footer></main></body></html>"""


def _build(run_dir: Path, metadata: dict[str, Any]) -> dict[str, Any]:
    facts_path = _local(run_dir, "team/facts.json") or _local(run_dir, "facts.json")
    flags_path = _local(run_dir, "team/financial_flags.json") or _local(run_dir, "financial_flags.json")
    verified_path = _local(run_dir, metadata.get("verified_report")) or _local(run_dir, "team/verified_report.md")
    final_path = _local(run_dir, metadata.get("report")) or _local(run_dir, "final_report.md")
    seeker_path = _local(run_dir, metadata.get("seeker_report"))
    if seeker_path is None:
        reports = sorted((run_dir / "seeker").glob("spinoff-screen-*.md"))
        seeker_path = reports[-1] if reports else None
    facts, flags = _load_json(facts_path), _load_json(flags_path)
    verified, final, seeker = _load_text(verified_path), _load_text(final_path), _load_text(seeker_path)
    report = verified or final
    company = facts.get("company") or {}
    ticker = str(metadata.get("ticker") or company.get("ticker") or "")
    empty = bool(metadata.get("empty_screen")) or (
        str(metadata.get("input", "")).casefold() == "screen" and not ticker and "None established" in seeker)
    incomplete = bool(metadata.get("error"))

    if empty:
        name, ticker_label = "U.S. spinoff screen", "SCREEN"
        decision, detail = "NO RANKED NAME", "Saved screen result • ticker stages not applicable"
        headline = "No candidate was established in this screen."
        thesis = "The saved seeker report has no ranked top name. No ticker was available for the pick, agent-team or worksheet stages."
        log = _load_json(_local(run_dir, "seeker/filing_reads.json"))
        filings = log.get("filings") if isinstance(log.get("filings"), list) else []
        run_match = re.search(r"^Run date:\s*(\d{4}-\d{2}-\d{2})", seeker, re.M)
        price_match = re.search(r"\bPrice date:\s*([^|\n]+)", seeker)
        metrics = [
            {"label": "Ranked names", "value": "0", "detail": "No ranked top name in saved screen"},
            {"label": "Ticker-dependent stages", "value": "N/A", "detail": "Pick, team and worksheet not applicable"},
            {"label": "Filing reads", "value": str(len(filings)), "detail": "From saved filing_reads.json"},
            {"label": "Price date", "value": _clean(price_match.group(1), 24) if price_match else "Unavailable",
             "detail": "Screen run " + run_match.group(1) if run_match else "From saved seeker report"},
        ]
        evidence = [{"text": "No ranked top name appears in the saved seeker report.", "source": "seeker report"},
                    {"text": "Pick, agent-team and worksheet stages were marked not applicable.", "source": "empty-screen state"}]
        open_items = _items(seeker, "Unranked", 2)
        developments, risks = [], []
        flag_rows = [{"label": "Saved state", "status": "EMPTY SCREEN",
                      "text": "No ranked name; ticker-dependent stages are not applicable."}]
        evidence_title, open_title = "SCREEN RESULT", "SCREEN REVIEW ITEMS"
        dev_title, dev_empty = "SAVED SCREEN DETAILS", "No company items apply to an empty screen."
        bottom, risks_title, risks_empty = "SCREEN STATUS & SAVED INPUTS", "TICKER-DEPENDENT STAGES", "Not applicable: no ticker was selected."
        open_empty = "No ranked candidate details were saved."
    else:
        name = str(company.get("name") or "")
        if not name:
            title_match = re.search(r"^#\s+(.+?)\s+\(([A-Z0-9.\-]+)\)", report, re.M)
            name = title_match.group(1) if title_match else ticker or "Equity research run"
        ticker_label = ticker or "TICKER UNAVAILABLE"
        rating, thesis = _recommendation(report)
        decision = rating or ("RUN INCOMPLETE" if incomplete else "RATING NOT FOUND")
        detail = "Run stopped during " + str(metadata.get("failed_part") or "processing") if incomplete else "Recommendation from saved investment report"
        if incomplete:
            thesis = _clean(metadata.get("error") or "The run ended before a full report was saved.", 390)
        if not thesis:
            for heading in ("Overview", "Market Positioning and Growth Outlook", "Valuation Insights"):
                paragraphs = re.split(r"\n\s*\n", _section(report, heading))
                thesis = next((_clean(p, 390) for p in paragraphs if p.strip() and not p.lstrip().startswith(("-", "|"))), "")
                if thesis:
                    break
        headline = "Investment view from the saved report."
        thesis = thesis or "No recommendation or summary text was found in the saved report."
        metrics = _metrics(facts, report)
        evidence = []
        for heading in ("Overview", "Market Positioning and Growth Outlook", "Valuation Insights",
                        "Future Developments and Strategic Recommendations"):
            evidence.extend(_items(report, heading, 3, citations=True))
            if len(evidence) >= 3:
                evidence = evidence[:3]
                break
        evidence = evidence or [{"text": "No cited report highlights were available in the saved verified report.",
                                 "source": "team/verified_report.md"}]
        open_items = _items(report, "Evidence gaps", 2) or [
            {"text": "See the saved report for evidence gaps and valuation limits.", "source": "verified_report.md"}]
        developments = _items(final, "Macro conditions, company developments, and decision impact", 3)
        flag_rows, risks = _flag_rows(flags), _risk_rows(report)
        risks = risks or [{"text": "No explicit advisor risk bullets were saved in the recommendation.",
                           "source": "Investment Recommendation"}]
        evidence_title, open_title = "REPORT EVIDENCE", "OPEN ITEMS"
        dev_title, dev_empty = "COMPANY DEVELOPMENTS", "No company-development items were saved in the final report."
        bottom, risks_title, risks_empty = "KEY RISKS & FINANCIAL FLAGS", "REPORTED RISKS", "No risk details were saved."
        open_empty = "No open items were saved."

    date = _date(metadata, facts, final or verified, seeker)
    date_label = ("SCREEN RUN • " if empty else "ANALYSIS DATE • ") + date
    if incomplete:
        date_label = "RUN INCOMPLETE • " + date
    artifacts = []
    for path in (facts_path, flags_path, verified_path, final_path, seeker_path):
        if path:
            label = path.relative_to(run_dir.resolve()).as_posix()
            if label not in artifacts:
                artifacts.append(label)
    return {
        "name": _clean(name, 72), "ticker": _clean(ticker_label, 28), "date": date_label,
        "decision": _clean(decision, 24), "decision_detail": _clean(detail, 84),
        "headline": headline, "thesis": _clean(thesis, 390), "metrics": metrics,
        "evidence": evidence[:3], "evidence_title": evidence_title, "open": open_items[:2],
        "open_title": open_title, "open_empty": open_empty, "developments": developments[:3],
        "developments_title": dev_title, "developments_empty": dev_empty, "flags": flag_rows[:3],
        "risks": risks[:3], "risks_title": risks_title, "risks_empty": risks_empty,
        "bottom_title": bottom, "artifacts": artifacts or ["run.json"],
        "footer": "Summary generated from saved run artifacts. See report files for sources and verification status.",
    }


def generate_report_card(run_dir: Path, metadata: dict[str, Any]) -> Path:
    """Save report_card.png beside the run's other artifacts."""
    run_dir = run_dir.resolve()
    output = run_dir / "report_card.png"
    document = _html(_build(run_dir, metadata))
    (run_dir / "report_card.html").write_text(document, encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Report card rendering requires Playwright and a Playwright browser.") from exc
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=True)
        except Exception:
            try:
                browser = playwright.chromium.launch(headless=True, channel="msedge")
            except Exception as exc:
                raise RuntimeError("Could not launch Playwright Chromium or Microsoft Edge; install Chromium with python -m playwright install chromium.") from exc
        try:
            page = browser.new_page(viewport=VIEWPORT, device_scale_factor=1)
            page.emulate_media(media="screen")
            page.set_content(document, wait_until="load")
            page.screenshot(path=str(output), full_page=False, animations="disabled")
        finally:
            browser.close()
    if not output.is_file():
        raise RuntimeError("Playwright completed without saving report_card.png")
    return output
