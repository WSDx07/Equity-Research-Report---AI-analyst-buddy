"""Deterministic investigation flags from the desk's saved structured facts only."""
from __future__ import annotations

import json
from datetime import date
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path


class EvidenceGap(ValueError):
    """A calculation cannot be supported by compatible saved inputs."""


TAGS = {
    "cash_from_operations": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
    "additions_to_property_and_equipment": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
    "cash_and_cash_equivalents": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
    "long_term_debt_noncurrent": "us-gaap:LongTermDebtNoncurrent",
    "long_term_debt_current": "us-gaap:LongTermDebtCurrent",
}
DEBT_SCOPE = "Current plus noncurrent long-term debt only; excludes other short-term borrowings, leases, guarantees, and other obligations."
NOTICE = "Investigation flags only: they do not prove financial distress or imply Buy/Sell. No flag applies only to the checked metric and dates. This is distinct from bond repayment risk and is not model verification."


def _day(value):
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError("Use YYYY-MM-DD.")
        return parsed
    except (TypeError, ValueError):
        raise EvidenceGap("A valid ISO date is missing.") from None


def _record(facts, name, slot, inputs, source_file, duration=False):
    if not isinstance(facts, dict) or not isinstance(facts.get("concepts"), dict):
        raise EvidenceGap("Structured concepts are unavailable.")
    item = facts["concepts"].get(name)
    if not isinstance(item, dict) or not isinstance(item.get(slot), dict):
        raise EvidenceGap(f"Missing {name}.{slot}; missing values are not zero.")
    record = item[slot]
    tag = record.get("tag", item.get("tag"))
    if item.get("tag") != TAGS[name] or tag != item["tag"]:
        raise EvidenceGap(f"Unsupported or changed definition for {name}.{slot}.")
    unit = record.get("unit", item.get("unit"))
    if unit != "USD" or item.get("unit") != unit:
        raise EvidenceGap(f"Incompatible units for {name}.{slot}; whole USD required.")
    if any(obj.get("scale") not in (None, 0, "0") or obj.get("currency", "USD") != "USD" for obj in (item, record)):
        raise EvidenceGap("Scaled or conflicting currency evidence is not supported.")
    if record.get("scope", item.get("scope", "consolidated")) != "consolidated" or record.get("dimensions") or item.get("dimensions"):
        raise EvidenceGap("Segmented or incompatible reporting scope is not supported.")
    if record.get("coverage", item.get("coverage", "consolidated")) != "consolidated":
        raise EvidenceGap("Consolidated coverage was not established.")
    if record.get("definition", item.get("definition", tag)) != tag:
        raise EvidenceGap("The declared definition conflicts with the supported concept.")
    end = _day(record.get("end"))
    as_of = _day(facts.get("as_of"))
    filed = _day(record.get("filed"))
    if end > as_of or filed > as_of or filed < end or not record.get("accn"):
        raise EvidenceGap("Dated filing/accession evidence is missing or unavailable as of the analysis date.")
    if duration:
        start = _day(record.get("start"))
        if start > end:
            raise EvidenceGap("The cash-flow period is reversed.")
    elif record.get("start"):
        raise EvidenceGap("Balance-sheet evidence must be an instant, not a duration.")
    expected_end = facts.get("fiscal_year_end" if slot == "current" else "prior_fiscal_year_end")
    if expected_end and record["end"] != expected_end:
        raise EvidenceGap(f"{name}.{slot} does not match the declared balance/reporting date.")
    raw = record.get("val")
    if raw is None or isinstance(raw, bool):
        raise EvidenceGap(f"Missing or invalid {name}.{slot} value.")
    try:
        value = Decimal(str(raw))
    except InvalidOperation:
        raise EvidenceGap(f"Invalid {name}.{slot} value.") from None
    if not value.is_finite() or (not duration and value < 0):
        raise EvidenceGap(f"Nonfinite or invalid balance for {name}.{slot}.")
    evidence = {
        "concept": name, "slot": slot, "value": str(value), "unit": unit,
        "tag": tag, "start": record.get("start"), "end": record["end"],
        "accession": record["accn"], "filed": record["filed"], "source_file": source_file,
        "definition": record.get("definition", item.get("definition", tag)),
        "coverage": record.get("coverage", item.get("coverage", "consolidated")),
    }
    inputs.append(evidence)
    return value, evidence, record, item


def _compatible(entries, duration=False):
    if len({e["unit"] for e in entries}) != 1 or len({e["coverage"] for e in entries}) != 1:
        raise EvidenceGap("Input units or coverage differ.")
    if duration and len({(e["start"], e["end"]) for e in entries}) != 1:
        raise EvidenceGap("Operating cash flow and capex periods differ.")


def _fcf(facts, inputs, source):
    cfo, a, _, _ = _record(facts, "cash_from_operations", "current", inputs, source, True)
    capex, b, record, item = _record(facts, "additions_to_property_and_equipment", "current", inputs, source, True)
    _compatible([a, b], duration=True)
    # The PaymentsToAcquire... concept defaults to positive payment magnitudes.
    # A negative signed cash-flow source must declare its convention; never abs blindly.
    convention = record.get("sign_convention", item.get("sign_convention", "positive_outflow"))
    if convention == "positive_outflow" and capex >= 0:
        outflow = capex
    elif convention == "negative_outflow" and capex <= 0:
        outflow = -capex
    else:
        raise EvidenceGap("Capex sign conflicts with its declared convention, or the convention is unsupported.")
    b.update(sign_convention=convention, normalized_outflow=str(outflow))
    result = cfo - outflow
    return result, result < 0, f"{cfo} - {outflow} = {result} USD", "Investigate operating cash flow, working capital, and capex; no cause has been established."


def _trend(facts, inputs, source, debt=False):
    names = ("long_term_debt_noncurrent", "long_term_debt_current") if debt else ("cash_and_cash_equivalents",)
    totals, dated = {}, {}
    for slot in ("prior", "current"):
        entries, values = [], []
        for name in names:
            value, evidence, _, _ = _record(facts, name, slot, inputs, source)
            entries.append(evidence)
            values.append(value)
        _compatible(entries)
        if len({e["end"] for e in entries}) != 1:
            raise EvidenceGap("Debt components have different balance-sheet dates.")
        dated[slot] = entries
        totals[slot] = sum(values, Decimal(0))
    prior, current = dated["prior"], dated["current"]
    if prior[0]["end"] >= current[0]["end"]:
        raise EvidenceGap("Prior and current balance-sheet dates must be distinct and ordered.")
    _compatible(prior + current)
    if any(a["definition"] != b["definition"] for a, b in zip(prior, current)):
        raise EvidenceGap("The balance definitions differ between dates.")
    result = totals["current"] - totals["prior"]
    formula = f"{totals['current']} - {totals['prior']} = {result} USD"
    if debt:
        formula = "(current noncurrent + current portion) - (prior noncurrent + current portion): " + formula
    return result, result > 0 if debt else result < 0, formula, DEBT_SCOPE if debt else "Cash and cash equivalents only; restricted cash and investments are excluded."


def calculate_flags(facts, source_file="facts.json"):
    """Return three JSON-safe results. Reject incompatible evidence per metric."""
    flags = []
    for key, label, formula, calculation in (
        ("negative_fcf", "Negative free cash flow", "operating cash flow - normalized capex outflow", _fcf),
        ("declining_cash", "Declining cash", "current cash - prior cash", _trend),
        ("rising_debt", "Rising debt (defined coverage)", "current (noncurrent + current debt) - prior (noncurrent + current debt)", lambda f, i, s: _trend(f, i, s, debt=True)),
    ):
        inputs = []
        row = {"key": key, "label": label, "formula": formula, "unit": "USD", "inputs": inputs, "value": None}
        try:
            value, triggered, evaluated, note = calculation(facts, inputs, source_file)
            row.update(value=str(value), status="triggered" if triggered else "no_flag", calculation=evaluated, note=note)
        except (EvidenceGap, TypeError, KeyError, InvalidOperation) as exc:
            row.update(status="insufficient_evidence", note=str(exc))
        flags.append(row)
    return {"analysis_date": facts.get("as_of") if isinstance(facts, dict) else None, "notice": NOTICE, "flags": flags}


def from_saved_facts(path: Path, source_file="facts.json"):
    """Read only a saved JSON file; never collect data or read private settings."""
    try:
        facts = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, UnicodeError):
        facts = {}
    return calculate_flags(facts, source_file)


def render_financial_flags(result):
    def cell(value):
        return escape(str(value)).replace("|", "\\|").replace("\n", " ").replace("\r", " ")

    statuses = {"triggered": "Triggered", "no_flag": "No flag on checked metric", "insufficient_evidence": "Unavailable: insufficient evidence"}
    lines = ["## Financial flags", "", NOTICE,
             "Deterministic saved-fact calculations, added after model verification; original Verifier marks do not cover this section.",
             f"Analysis date: {cell(result.get('analysis_date') or 'unavailable')}. Balance comparisons use the dates below, not an assumed live balance.",
             "", "| Metric | Status | Calculation and evidence |", "|---|---|---|"]
    for row in result["flags"]:
        details = [row["formula"], row.get("calculation", "Result not computed."), row["note"]]
        for e in row["inputs"]:
            period = f"{e['start']} to {e['end']}" if e.get("start") else f"as of {e['end']}"
            detail = f"{e['concept']}.{e['slot']} = {e['value']} {e['unit']}, {period}; {e['tag']}; definition {e['definition']}; coverage {e['coverage']}; accession {e['accession']}, filed {e['filed']}"
            if "normalized_outflow" in e:
                detail += f"; {e['sign_convention']} -> capex outflow {e['normalized_outflow']} USD"
            details.append(detail)
        # Source path is caller-owned, never taken from a filing or model response.
        references = sorted({e["source_file"] for e in row["inputs"]})
        evidence = cell("; ".join(details))
        evidence += " " + " ".join(f"[Saved structured facts](<{cell(path)}>)" for path in references)
        lines.append(f"| {row['label']} | {statuses[row['status']]} | {evidence} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Render offline financial flags from saved facts; no collection or model calls.")
    parser.add_argument("facts", type=Path, help="Saved standard desk facts.json")
    args = parser.parse_args()
    print("# Offline financial-flags demonstration\n\nSaved evidence only; not a new live run, human sign-off, or model verification.\n")
    print(render_financial_flags(from_saved_facts(args.facts, source_file=args.facts.as_posix())), end="")
