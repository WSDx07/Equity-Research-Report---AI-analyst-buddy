"""Opt-in draft evidence capture/adapters; reuse the existing SEC and Yahoo readers."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from option2_renderer import ROOT, SavedRun, iso, number, shift_months


def save(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def worksheet_price_payload(payload, ticker, cik):
    """Reuse the team's Yahoo/official reader contract (78d9fc9).

    The draft collector omitted the envelope when_issued field. Derive only that
    missing envelope flag from explicit, matching row flags; never change basis.
    The existing worksheet validator still checks price/volume/date validity.
    """
    rows = payload.get("bars")
    basis = payload.get("basis")
    if payload.get("ticker", "").upper() != ticker.upper() or basis not in {"yahoo_close_fallback", "official_unadjusted"} or payload.get("session") != "regular" or not isinstance(rows, list) or not rows:
        raise ValueError("Draft bars lack a supported matching regular-session source")
    if ("when_issued" in payload and payload["when_issued"] is not False) or any(row.get("when_issued") is not False or row.get("session") != "regular" or row.get("basis") != basis or row.get("ticker", "").upper() != ticker.upper() for row in rows):
        raise ValueError("Draft bars do not establish regular-way non-when-issued observations")
    if payload.get("cik") and str(payload["cik"]).zfill(10) != str(cik).zfill(10):
        raise ValueError("Draft bars CIK conflicts with the saved financial facts")
    return dict(payload, cik=str(cik).zfill(10), when_issued=False)


class SecCapture:
    """Cache one live run's public SEC responses, never credential headers."""
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        if not self.folder.is_relative_to(ROOT / "ui_drafts"):
            raise ValueError("Draft source cache must stay inside this worktree's ui_drafts")
        self.folder.mkdir(parents=True, exist_ok=True)
        self.manifest = self.folder / "sec_manifest.json"

    def entries(self):
        return json.loads(self.manifest.read_text(encoding="utf-8")) if self.manifest.exists() else {}

    def get(self, url):
        records = self.entries()
        for item in records.values():
            if item.get("status") in {401, 403, 429} and urlsplit(item["url"]).hostname == urlsplit(url).hostname:
                raise RuntimeError(f"SEC source stopped after HTTP {item['status']}; no repeated request to this host")
        item = records.get(url)
        if item and item.get("status") == 200:
            raw = (self.folder/item["file"]).read_bytes()
            if hashlib.sha256(raw).hexdigest() != item["sha256"]:
                raise ValueError("SEC cache hash mismatch")
            return raw

    def put(self, url, raw):
        if not str(urlsplit(url).hostname).endswith("sec.gov"):
            raise ValueError("Only public SEC responses belong in this cache")
        name = hashlib.sha256(url.encode()).hexdigest()[:24]+".txt"
        (self.folder/name).write_bytes(raw)
        records = self.entries()
        records[url] = {"url": url, "file": name, "sha256": hashlib.sha256(raw).hexdigest(), "status": 200, "retrieved_at": datetime.now(timezone.utc).isoformat()}
        save(self.manifest, records)

    def failure(self, url, status):
        records = self.entries()
        records[url] = {"url": url, "status": status, "attempts": 1, "retrieved_at": datetime.now(timezone.utc).isoformat()}
        save(self.manifest, records)


def collect_market(ticker, folder):
    """One history operation and one quote operation; stop Yahoo on a failure."""
    from equity_desk.yahoo_bars import fetch_yahoo_bars
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now(ZoneInfo("America/New_York"))
    status = {"ticker": ticker, "started_at": now.isoformat(), "attempts": [], "limitations": []}
    source = f"https://finance.yahoo.com/quote/{ticker}/history/"
    try:
        import yfinance as yf
        private_cache = folder/"yahoo_cache"
        private_cache.mkdir(exist_ok=True)
        (private_cache/".gitignore").write_text("*\n!.gitignore\n", encoding="utf-8")
        yf.set_tz_cache_location(str(private_cache))
        bars = fetch_yahoo_bars(ticker, shift_months(now.date(), -12).isoformat(), now.date().isoformat())
        save(folder/"bars.json", {"ticker": ticker, "basis": "yahoo_close_fallback", "session": "regular", "when_issued": False, "source": "Yahoo Finance via existing equity_desk.yahoo_bars.fetch_yahoo_bars; split-adjusted Close, not Adj Close", "bars": bars})
        status["attempts"].append({"operation": "existing Yahoo daily-bar reader", "status": "completed", "count": len(bars), "source_url": source})
    except Exception as exc:
        status["attempts"].append({"operation": "existing Yahoo daily-bar reader", "status": "failed; source stopped", "reason": f"{type(exc).__name__}: {exc}"[:500]})
        status["limitations"].append("Yahoo history failed; no second history call or quote retry. Supply dated saved bars or resolve the stated access/network error.")
        save(folder/"market_status.json", status)
        return status
    try:
        import yfinance as yf
        info = yf.Ticker(ticker).get_info()
        save(folder/"yahoo_quote_raw.json", info)
        if not info or str(info.get("symbol", "")).upper() != ticker:
            raise ValueError("Yahoo quote metadata is empty or has a different ticker")
        status["attempts"].append({"operation": "existing yfinance quote info", "status": "completed", "source_url": f"https://finance.yahoo.com/quote/{ticker}/"})
    except Exception as exc:
        status["attempts"].append({"operation": "existing yfinance quote info", "status": "failed; no retry", "reason": f"{type(exc).__name__}: {exc}"[:500]})
    status["completed_at"] = datetime.now(timezone.utc).isoformat()
    save(folder/"market_status.json", status)
    return status


def records(raw, tag, unit, cutoff):
    return [dict(r, tag="us-gaap:"+tag, unit=unit) for r in raw.get("facts", {}).get("us-gaap", {}).get(tag, {}).get("units", {}).get(unit, []) if iso(r.get("filed")) and iso(r["filed"]) <= cutoff and iso(r.get("end")) and iso(r["end"]) <= cutoff and number(r.get("val")) is not None]


def choose(rows, start, end):
    matches = [r for r in rows if iso(r.get("start")) == start and iso(r["end"]) == end]
    return max(matches, key=lambda r: (r["filed"], r.get("accn", ""))) if matches else None


def quarter_rows(rows):
    return [r for r in rows if iso(r.get("start")) and 70 <= (iso(r["end"])-iso(r["start"])).days <= 105]


def trailing_four(rows, end):
    parts = []
    for _ in range(4):
        matches = [r for r in quarter_rows(rows) if iso(r["end"]) == end]
        if not matches:
            return None
        chosen = max(matches, key=lambda r: (r["filed"], r.get("accn", "")))
        parts.append(chosen)
        end = iso(chosen["start"])-timedelta(days=1)
    if not 330 <= (iso(parts[0]["end"])-iso(parts[-1]["start"])).days <= 380:
        return None
    return {"value": str(sum(number(r["val"]) for r in parts)), "start": parts[-1]["start"], "end": parts[0]["end"], "filed": max(r["filed"] for r in parts), "components": list(reversed(parts)), "formula": "sum of four reported, contiguous, non-overlapping actual quarters; no annual-minus-YTD EPS"}


def financial_evidence(raw, run, close_date=None, extra_eps=()):
    """Normalize the actual companyfacts response retained by the existing reader."""
    if str(raw.get("cik", "")).zfill(10) != str(run.company.get("cik", "")).zfill(10):
        raise ValueError("Raw SEC company facts do not match the selected company")
    revenue_tag = str(run.financials.get("total_revenue", {}).get("tag") or "").split(":")[-1]
    rev = records(raw, revenue_tag, "USD", run.as_of)
    candidates = quarter_rows(rev)
    if not candidates:
        return {"limitations": ["SEC response has no compatible actual-quarter revenue facts under the annual total-revenue definition."]}
    current = max(candidates, key=lambda r: (r["end"], r["filed"]))
    start, end = iso(current["start"]), iso(current["end"])
    prior_start, prior_end = shift_months(start, -12), shift_months(end, -12)
    annual = run.fact("total_revenue")
    fiscal_start = iso(annual["end"])+timedelta(days=1) if annual else None
    source_url = run.facts["source"]
    q = {"start": str(start), "end": str(end), "prior_end": str(prior_end), "filed": current["filed"], "release_date": None, "currency": "USD", "document": {"form": "SEC XBRL", "filed": current["filed"], "url": source_url, "path": "supplemental:sec_companyfacts"}, "source_lines": {}, "revenue": str(current["val"]), "sources": {"revenue": current}, "ytd_months": None}
    metrics = {"revenue": (revenue_tag, "USD"), "operating_income": ("OperatingIncomeLoss", "USD"), "eps": ("EarningsPerShareDiluted", "USD/shares")}
    for key, (tag, unit) in metrics.items():
        rows = records(raw, tag, unit, run.as_of)
        for suffix, a, b in [("", start, end), ("_prior", prior_start, prior_end)]:
            r = choose(rows, a, b)
            if r:
                q[key+suffix] = str(r["val"]); q["sources"][key+suffix] = r; q["source_lines"][key] = tag
    if fiscal_start and fiscal_start <= start:
        months = (end.year-fiscal_start.year)*12+end.month-fiscal_start.month+1
        if months in {3, 6, 9}:
            a, b = choose(rev, fiscal_start, end), choose(rev, shift_months(fiscal_start, -12), prior_end)
            if a and b:
                q.update(revenue_ytd=str(a["val"]), revenue_prior_ytd=str(b["val"]), ytd_months=months)
                q["sources"].update(revenue_ytd=a, revenue_prior_ytd=b)
    # Direct quarterly CFO, otherwise difference of matching cumulative periods.
    cf = records(raw, "NetCashProvidedByUsedInOperatingActivities", "USD", run.as_of)
    for suffix, a, b in [("", start, end), ("_prior", prior_start, prior_end)]:
        direct = choose(cf, a, b)
        if direct:
            q["cash_flow"+suffix] = str(direct["val"]); q["sources"]["cash_flow"+suffix] = [direct]
        else:
            ytd_start = fiscal_start if not suffix else shift_months(fiscal_start, -12) if fiscal_start else None
            if ytd_start:
                cumulative, earlier = choose(cf, ytd_start, b), choose(cf, ytd_start, a-timedelta(days=1))
                if cumulative and earlier:
                    q["cash_flow"+suffix] = str(number(cumulative["val"])-number(earlier["val"]))
                    q["sources"]["cash_flow"+suffix] = [cumulative, earlier]
    out = {"quarter": q, "limitations": []}
    prior_ttm = trailing_four(rev, prior_end)
    if not prior_ttm and fiscal_start:
        older_start = shift_months(fiscal_start, -12)
        annual_end = older_start-timedelta(days=1)
        annual_row = choose(rev, shift_months(older_start, -12), annual_end)
        ytd = choose(rev, older_start, prior_end)
        older_ytd = choose(rev, shift_months(older_start, -12), shift_months(prior_end, -12))
        if annual_row and ytd and older_ytd:
            prior_ttm = {"value": str(number(annual_row["val"])+number(ytd["val"])-number(older_ytd["val"])), "start": str(shift_months(prior_end, -12)+timedelta(days=1)), "end": str(prior_end), "filed": max(r["filed"] for r in [annual_row, ytd, older_ytd]), "components": [annual_row, ytd, older_ytd], "formula": "prior annual + prior YTD - earlier comparable YTD, matching total-revenue definition"}
    if prior_ttm:
        out["revenue_ttm_prior"] = dict(prior_ttm, currency="USD", source_url=source_url)
    cutoff = min(run.as_of, close_date) if close_date else run.as_of
    eps_rows = records(raw, "EarningsPerShareDiluted", "USD/shares", cutoff)
    eps_rows += [r for r in extra_eps if iso(r.get("filed")) and iso(r["filed"]) <= cutoff]
    ends = sorted({iso(r["end"]) for r in quarter_rows(eps_rows)}, reverse=True)
    # An older complete chain is not today's trailing earnings. Stop at the
    # latest eligible quarter; never walk back years merely to fill the card.
    for candidate_end in ends[:1]:
        ttm = trailing_four(eps_rows, candidate_end)
        if ttm:
            out["trailing_eps"] = dict(ttm, basis="GAAP diluted", price_basis="split-adjusted close", unit="USD/share", source_url=source_url)
            break
    if "trailing_eps" not in out:
        missing = []
        expected = ends[0] if ends else None
        for _ in range(4):
            found = [r for r in quarter_rows(eps_rows) if iso(r["end"]) == expected]
            if found:
                selected = max(found, key=lambda r: r["filed"])
                expected = iso(selected["start"])-timedelta(days=1)
            elif expected:
                missing.append(str(expected))
                break  # Stop at the first established gap; do not guess dates.
        out["limitations"].append("Latest four contiguous GAAP diluted EPS quarters, filed by the selected close, are not established. Missing quarter ends: "+", ".join(missing)+". No older TTM, forward or net-income-derived EPS is substituted.")
    div = records(raw, "CommonStockDividendsPerShareDeclared", "USD/shares", run.as_of)
    payer = [r for r in div if number(r["val"]) > 0 and iso(r["end"]) >= shift_months(run.as_of, -12)]
    if payer:
        r = max(payer, key=lambda r: (r["end"], r["filed"]))
        out["dividend"] = {"status": "payer", "date": r["filed"], "period_end": r["end"], "value_per_share": r["val"], "evidence_text": "Reported positive cash dividends per share declared", "source_url": source_url, "source_record": r}
    return out


def missing_eps_fallback(raw, run, cutoff):
    """At most one older earnings filing to resolve one missing Q4 EPS input.

    Reuse the SEC index/exhibit reader. Never derive Q4 EPS by subtracting YTD.
    """
    from equity_research_data_desk import Desk, text_from_html
    from option2_renderer import extract_quarters
    rows = records(raw, "EarningsPerShareDiluted", "USD/shares", cutoff)
    quarters = quarter_rows(rows)
    if not quarters:
        return [], {"status": "missing", "reason": "No dated actual-quarter EPS in the retained SEC response"}
    end = max(iso(r["end"]) for r in quarters)
    for _ in range(4):
        current = [r for r in quarters if iso(r["end"]) == end]
        if current:
            selected = max(current, key=lambda r: r["filed"])
            end = iso(selected["start"])-timedelta(days=1)
            continue
        filings = run.filings.get("filings", {}).get("filing_list", [])
        candidates = [r for r in filings if r.get("form") == "8-K" and "2.02" in str(r.get("items")) and iso(r.get("filingDate")) and end < iso(r["filingDate"]) <= min(end+timedelta(days=65), cutoff)]
        if not candidates:
            return [], {"status": "missing", "reason": f"Actual diluted EPS for quarter ended {end} is absent; no eligible saved earnings-filing index entry"}
        selected = min(candidates, key=lambda r: r["filingDate"])
        try:
            desk = Desk(run.ticker, [], None, None)
            details = desk.index_details(int(run.company["cik"]), selected)
            exhibits = [d for d in details["documents"] if d["type"] == "EX-99.1"]
            if not exhibits:
                return [], {"status": "missing", "reason": "Selected older earnings filing has no EX-99.1 document"}
            url = exhibits[0]["url"]
            text = text_from_html(desk.client.get(url))
            old = run.documents
            run.documents = [{"text": text, "form": "EX-99.1", "filed": selected["filingDate"], "url": url, "accession": selected["accessionNumber"], "path": "supplemental:older_earnings_release"}]
            try:
                extracted = extract_quarters(run)
            finally:
                run.documents = old
            q = next((q for q in extracted if iso(q["end"]) == end and q.get("eps") is not None), None)
            if not q:
                return [], {"status": "missing", "reason": f"Older exhibit opened, but its GAAP diluted quarter EPS could not be established for {end}", "source_url": url}
            return [{"start": q["start"], "end": q["end"], "val": str(q["eps"]), "filed": selected["filingDate"], "accn": selected["accessionNumber"], "form": "8-K", "source_url": url, "source_line": q["source_lines"]["eps"], "tag": "reported GAAP diluted EPS (earnings exhibit)", "unit": "USD/shares"}], {"status": "resolved", "source_url": url, "quarter_end": str(end), "attempts": 1}
        except Exception as exc:
            return [], {"status": "stopped", "reason": f"{type(exc).__name__}: {exc}"[:400], "attempts": 1}
    return [], {"status": "not needed"}


def supplement(run_folder, folder, *, allow_partial=False, offline=False, output_folder=None):
    """Reuse captured sources. Offline recovery never attempts the EPS fallback."""
    run = SavedRun(run_folder, allow_incomplete_worksheet=allow_partial)
    folder = Path(folder)
    output_folder = Path(output_folder) if output_folder else folder
    output_folder.mkdir(parents=True, exist_ok=True)
    evidence = {"schema_version": 1, "ticker": run.ticker, "analysis_date": str(run.as_of), "limitations": [], "source_selections": {}}
    bars_path = folder/"bars.json"
    if bars_path.exists():
        bars = json.loads(bars_path.read_text(encoding="utf-8"))["bars"]
        observations = [{"date": r["date"], "close_usd": r["close"], "session_closed_at": datetime.combine(iso(r["date"]), time(16), ZoneInfo("America/New_York")).isoformat()} for r in bars]
        evidence["prices"] = {"currency": "USD", "price_basis": "split-adjusted close", "source_url": f"https://finance.yahoo.com/quote/{run.ticker}/history/", "observations": observations}
    quote_path = folder/"yahoo_quote_raw.json"
    if quote_path.exists():
        quote = json.loads(quote_path.read_text(encoding="utf-8"))
        if quote.get("currency") != "USD" or str(quote.get("symbol", "")).upper() != run.ticker:
            evidence.pop("prices", None)
            evidence["limitations"].append("Quote metadata does not establish this ticker's USD trading currency; history is retained raw, not relabeled USD.")
        if quote.get("symbol", "").upper() == run.ticker and quote.get("currency") == "USD":
            stamp = quote.get("regularMarketTime")
            if isinstance(stamp, (int, float)):
                quoted = datetime.fromtimestamp(stamp, timezone.utc)
                evidence["market_cap"] = {"value": quote.get("marketCap"), "currency": "USD", "date": quoted.date().isoformat(), "quote_time": quoted.isoformat(), "source_url": f"https://finance.yahoo.com/quote/{run.ticker}/"}
                rate = number(quote.get("dividendRate"))
                if rate is not None and rate >= 0:
                    evidence["dividend"] = {"status": "payer" if rate > 0 else "zero_rate", "annual_rate": str(rate), "date": quoted.date().isoformat(), "quote_time": quoted.isoformat(), "source_url": f"https://finance.yahoo.com/quote/{run.ticker}/", "evidence_text": "Yahoo indicated annual dividendRate; zero is not a confirmed nonpayer policy"}
            indicated = number(quote.get("dividendYield"))
            if evidence.get("dividend", {}).get("status") == "payer" and indicated is not None and 0 <= indicated <= 100:
                evidence["dividend"].update(indicated_yield_percent=str(indicated), yield_field="dividendYield", yield_definition="Yahoo indicated annual dividend yield, percentage units; not trailingAnnualDividendYield")
            trailing = number(quote.get("trailingPE"))
            if trailing is not None and trailing != 0 and isinstance(stamp, (int, float)):
                evidence["provider_trailing_pe"] = {"value": str(trailing), "provider": "Yahoo Finance", "field": "trailingPE", "retrieval_date": "Saved session date; exact quote retrieval timestamp not retained", "ticker": run.ticker, "date": quoted.date().isoformat(), "quote_time": quoted.isoformat(), "source_url": f"https://finance.yahoo.com/quote/{run.ticker}/", "definition": "Provider-reported trailing P/E; GAAP/adjustment basis and precise trailing period not independently established. Not forwardPE and not independently verified."}
            evidence["source_selections"]["price_fields"] = {"quote_time": evidence.get("market_cap", {}).get("quote_time"), "current_regular_price": quote.get("regularMarketPrice"), "previous_session_close": quote.get("regularMarketPreviousClose"), "currentPrice": quote.get("currentPrice"), "policy": "Current/regular price and previous-session close are distinct. Display uses eligible dated history close; quote previousClose is not silently substituted."}
            eps_fields = {key: quote.get(key) for key in ("trailingEps", "epsTrailingTwelveMonths")}
            usable = [(key, number(value)) for key, value in eps_fields.items() if number(value) is not None]
            if usable and isinstance(stamp, (int, float)):
                field, eps = usable[0]
                evidence["provider_trailing_eps"] = {"value": str(eps), "provider": "Yahoo Finance", "field": field, "cached_fields": eps_fields, "ticker": run.ticker, "currency": "USD", "date": quoted.date().isoformat(), "quote_time": quoted.isoformat(), "source_url": f"https://finance.yahoo.com/quote/{run.ticker}/", "retrieval_date": "Saved session date; exact retrieval timestamp not retained", "definition": "Provider-reported trailing EPS in USD/share; GAAP/adjustment basis and exact earnings periods not independently established. Not forward EPS and not derived from price/P/E.", "field_disagreement": len({value for key, value in usable}) > 1}
            evidence["source_selections"]["Yahoo_PE_fields"] = {k: quote.get(k) for k in ["trailingPE", "trailingEps", "forwardPE", "forwardEps", "mostRecentQuarter", "regularMarketTime"]}
            evidence["source_selections"]["PE_policy"] = "Forward/adjusted PE is not used under trailing GAAP. Prefer dated close divided by sum of four compatible SEC GAAP diluted EPS quarters. Quote PE uses a potentially different price timestamp."
    close_date = max((iso(r["date"]) for r in evidence.get("prices", {}).get("observations", []) if iso(r["date"]) <= run.as_of), default=None)
    manifest_path = folder/"sec"/"sec_manifest.json"
    entries = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    target = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(run.company['cik']):010d}.json"
    record = entries.get(target)
    if record and record.get("status") == 200:
        source_path = (folder/"sec"/record["file"]).resolve()
        if not source_path.is_relative_to((folder/"sec").resolve()):
            raise ValueError("SEC manifest path escapes the saved cache")
        content = source_path.read_bytes()
        if hashlib.sha256(content).hexdigest() != record["sha256"]:
            raise ValueError("Captured SEC companyfacts hash mismatch")
        raw = json.loads(content)
        normalized = financial_evidence(raw, run, close_date)
        if "trailing_eps" not in normalized and close_date and not offline:
            extra, attempt = missing_eps_fallback(raw, run, min(close_date, run.as_of))
            normalized = financial_evidence(raw, run, close_date, extra)
            evidence["source_selections"]["missing_quarter_eps_fallback"] = attempt
        original_dividend = evidence.get("dividend")
        evidence.update(normalized)
        if original_dividend and original_dividend.get("status") == "payer":
            evidence["dividend"] = original_dividend
        evidence["source_selections"]["SEC_companyfacts"] = record
    else:
        evidence["limitations"].append("Original desk did not retain a successful companyfacts response; no supplemental repeat lookup was made.")
    from option2_news import collect_news
    news, audit = collect_news(run, folder, offline=offline)
    evidence["news"] = news
    evidence["source_selections"]["company_news"] = audit
    evidence["source_selections"]["offline_recovery"] = offline
    save(output_folder/"option2_evidence.json", evidence)
    return output_folder/"option2_evidence.json"
