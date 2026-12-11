"""Five-year history of annual 10-K values, built by code from SEC XBRL company facts.

No model writes or changes these numbers. For each fiscal year the table takes the value
from the latest 10-K that reports that year, so a restated year shows the restated value.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal

YEARS = 5
ANNUAL_FORMS = {"10-K"}
# Measures in table order: (key in the data desk's CONCEPTS, label in the table).
MEASURES = (
    ("total_revenue", "Revenue"),
    ("operating_income", "Operating income"),
    ("net_income", "Net income"),
    ("cash_from_operations", "Cash from operations"),
    ("additions_to_property_and_equipment", "Capital spending"),
)
HEADING = "## Five-year history"
NOT_REPORTED = "not reported"


def _annual(record: dict, as_of: str) -> bool:
    if record.get("form") not in ANNUAL_FORMS or record.get("filed", "9999") > as_of:
        return False
    if not record.get("start") or not record.get("end"):
        return False
    days = (date.fromisoformat(record["end"]) - date.fromisoformat(record["start"])).days
    return 330 <= days <= 380


def _records(facts: dict, tag: str, as_of: str) -> list[dict]:
    units = facts.get("us-gaap", {}).get(tag, {}).get("units", {})
    return [record for record in units.get("USD", []) if _annual(record, as_of)]


def _year_ends(facts: dict, revenue_tags: list[str], fiscal_end: str, as_of: str) -> list[str]:
    """The latest fiscal year end and up to four earlier ones, at least 300 days apart."""
    ends = sorted({record["end"] for tag in revenue_tags for record in _records(facts, tag, as_of)
                   if record["end"] <= fiscal_end}, reverse=True)
    if fiscal_end not in ends:
        return []
    picked = [fiscal_end]
    for end in ends:
        if len(picked) == YEARS:
            break
        if (date.fromisoformat(picked[-1]) - date.fromisoformat(end)).days >= 300:
            picked.append(end)
    return sorted(picked)


def _value(facts: dict, tags: list[str], end: str, as_of: str) -> dict | None:
    """The first tag (in priority order) that reports this year; the latest filing wins."""
    for tag in tags:
        matches = [record for record in _records(facts, tag, as_of) if record["end"] == end]
        if matches:
            record = max(matches, key=lambda item: (item["filed"], item["accn"]))
            return {"end": end, "val": str(record["val"]), "tag": f"us-gaap:{tag}",
                    "accn": record["accn"], "filed": record["filed"], "form": record["form"]}
    return None


def build(facts: dict, fiscal_end: str, concepts: dict, as_of: str, source_url: str = "") -> dict:
    """Return the five-year table as plain data (Decimal values saved as strings)."""
    ends = _year_ends(facts, concepts["total_revenue"][0], fiscal_end, as_of)
    measures = {key: {"label": label, "values": [_value(facts, concepts[key][0], end, as_of) for end in ends]}
                for key, label in MEASURES}

    def number(key: str, index: int) -> Decimal | None:
        item = measures[key]["values"][index]
        return None if item is None else Decimal(item["val"])

    margin, free_cash_flow, revenue_change = [], [], []
    for index in range(len(ends)):
        revenue, income = number("total_revenue", index), number("operating_income", index)
        margin.append(None if revenue in (None, 0) or income is None else str(round(income / revenue * 100, 2)))
        cash, spending = number("cash_from_operations", index), number("additions_to_property_and_equipment", index)
        free_cash_flow.append(None if cash is None or spending is None else str(cash - spending))
        prior = number("total_revenue", index - 1) if index else None
        revenue_change.append(None if revenue is None or prior in (None, 0)
                              else str(round((revenue - prior) / prior * 100, 2)))
    return {"source": "SEC XBRL company facts (annual 10-K values)", "source_url": source_url,
            "as_of": as_of, "fiscal_year_ends": ends, "measures": measures,
            "derived": {"operating_margin_percent": margin, "free_cash_flow": free_cash_flow,
                        "revenue_change_percent": revenue_change}}


def _millions(value: str | None) -> str:
    return NOT_REPORTED if value is None else f"{Decimal(value) / Decimal(1_000_000):,.1f}"


def _percent(value: str | None) -> str:
    return NOT_REPORTED if value is None else f"{Decimal(value):,.2f}%"


def render_markdown(data: dict | None) -> str:
    """The report section. It says so when the table could not be built."""
    ends = (data or {}).get("fiscal_year_ends") or []
    if not ends:
        reason = (data or {}).get("error") or "annual 10-K values were not found in the SEC company facts"
        return f"{HEADING}\n\nUnavailable: {reason}.\n"
    measures, derived = data["measures"], data["derived"]
    rows = [
        ("Revenue (USD millions)", [_millions(item and item["val"]) for item in measures["total_revenue"]["values"]]),
        ("Revenue change from the prior year", ["—"] + [_percent(value) for value in derived["revenue_change_percent"][1:]]),
        ("Operating income (USD millions)", [_millions(item and item["val"]) for item in measures["operating_income"]["values"]]),
        ("Operating margin", [_percent(value) for value in derived["operating_margin_percent"]]),
        ("Net income (USD millions)", [_millions(item and item["val"]) for item in measures["net_income"]["values"]]),
        ("Cash from operations (USD millions)", [_millions(item and item["val"]) for item in measures["cash_from_operations"]["values"]]),
        ("Capital spending: property and equipment (USD millions)", [_millions(item and item["val"]) for item in measures["additions_to_property_and_equipment"]["values"]]),
        ("Free cash flow (USD millions)", [_millions(value) for value in derived["free_cash_flow"]]),
    ]
    lines = [HEADING, "",
             f"Built by code from {data['source']}. No model wrote these numbers. When a later 10-K restates "
             "a year, the table uses the latest filing.", "",
             "| Measure | " + " | ".join(f"FY ended {end}" for end in ends) + " |",
             "|---|" + "---:|" * len(ends)]
    lines += [f"| {label} | " + " | ".join(cells) + " |" for label, cells in rows]
    lines += ["", "Calculations: operating margin = operating income ÷ revenue × 100; free cash flow = cash from "
              "operations − capital spending on property and equipment (other capital spending, such as "
              "capitalized software, is not included); revenue change = (this year − prior year) ÷ prior year × 100. "
              "\"—\" means the prior year is outside the table.", "", "Sources:", ""]
    for index, end in enumerate(ends):
        filings = sorted({(item["accn"], item["filed"]) for measure in measures.values()
                          if (item := measure["values"][index])})
        listed = "; ".join(f"10-K {accn}, filed {filed}" for accn, filed in filings) or NOT_REPORTED
        lines.append(f"- FY ended {end}: {listed}")
    tags = []
    for key, label in MEASURES:
        used = sorted({item["tag"] for item in measures[key]["values"] if item})
        if used:
            tags.append(f"{label}: {', '.join(used)}")
    if tags:
        lines += ["", "XBRL tags used: " + "; ".join(tags) + "."]
    if data.get("source_url"):
        lines += ["", f"[SEC company facts]({data['source_url']})"]
    return "\n".join(lines) + "\n"
