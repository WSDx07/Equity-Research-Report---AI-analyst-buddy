"""Uncalibrated credit-screen primitives; not an issuer rating."""
from datetime import date
from decimal import Decimal, InvalidOperation


def _number(value):
    try:
        result = Decimal(str(value))
        return result if result.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def classify_agency_evidence(record, as_of, max_age_days=365):
    """Classify a proposed public rating action, without claiming current status."""
    if not isinstance(record, dict):
        return "unavailable"
    if record.get("scope") != "issuer":
        return "bond-specific or ambiguous"
    if str(record.get("status", "")).lower() == "withdrawn":
        return "withdrawn"
    if not all(record.get(k) for k in ("agency", "issuer", "rating", "rating_date", "outlook", "source")):
        return "ambiguous"
    try:
        rating_date, cutoff = date.fromisoformat(record["rating_date"]), date.fromisoformat(as_of)
    except (ValueError, TypeError):
        return "ambiguous"
    if rating_date > cutoff:
        return "after analysis date"
    if (cutoff - rating_date).days > max_age_days:
        return "stale"
    return "dated evidence; current status unconfirmed"


def select_filing_fact(raw, tag, filing, period):
    """Select an unambiguous USD fact from the exact filing and reporting period."""
    candidates = []
    for row in raw.get("facts", {}).get("us-gaap", {}).get(tag, {}).get("units", {}).get("USD", []):
        if row.get("accn", "").replace("-", "") != filing["accession"].replace("-", ""):
            continue
        if row.get("form") != filing["form"] or row.get("end") != filing["period_end"]:
            continue
        if row.get("filed") and row["filed"] != filing["filed"]:
            continue
        start = row.get("start")
        if period == "instant":
            if start:
                continue
        else:
            try:
                days = (date.fromisoformat(row["end"]) - date.fromisoformat(start)).days
            except (TypeError, ValueError):
                continue
            limits = {"annual": (330, 380), "quarter": (60, 110), "cumulative": (60, 300)}
            if period not in limits or not limits[period][0] <= days <= limits[period][1]:
                continue
        if _number(row.get("val")) is not None:
            candidates.append(row)
    if period == "cumulative" and candidates:
        earliest = min(row["start"] for row in candidates)
        candidates = [row for row in candidates if row["start"] == earliest]
    if len({(row.get("start"), str(row["val"])) for row in candidates}) != 1:
        return None
    row = candidates[0]
    return {"tag": "us-gaap:" + tag, "value": str(row["val"]), "unit": "USD",
            "start": row.get("start"), "end": row["end"], "filed": filing["filed"],
            "accession": filing["accession"], "form": filing["form"],
            "source": "companyfacts.json", "source_pointer": f"/facts/us-gaap/{tag}/units/USD"}
