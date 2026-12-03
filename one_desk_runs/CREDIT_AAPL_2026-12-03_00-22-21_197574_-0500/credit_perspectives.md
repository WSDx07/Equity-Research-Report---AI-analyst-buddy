# Three-perspective credit review

Source references need review; see [details](perspectives_errors.json). Analysis date: 2026-12-03.

These are simulated viewpoints, not statements by actual executives. The team verifier did not verify this review. Exact-quote checks do not establish that a claim is supported; check each source and calculation.

Competitor selection: generic rival CFO (generic). See [selection evidence](competitor_selection.json).

## Simulated company CFO

### Findings

- **judgment**: Apple’s operating cash flow far exceeds capital spending, providing a strong internal financing source. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": "78114000000",
    "net_debt_usd": "41809000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": null,
    "operating_cash_flow_less_capex_usd": "136056000000"
”)
- **judgment**: The net‑debt‑to‑operating‑cash‑flow ratio of roughly 0.3 indicates low leverage relative to cash generation. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "82347000000",
    "net_debt_usd": "42803000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": null,
”)
- **judgment**: Debt levels have declined year‑over‑year, contradicting any narrative of rising leverage. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)
- **judgment**: Cash balances have modestly increased, reinforcing liquidity. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "36305000000",
        "unit": "USD",
        "start": null,
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)

### Challenge

- **calculation**: Operating cash flow after capex for FY2026 = $145,097 M (cash from operations) – $9,041 M (capex) = $136,056 M. This excess cash flow is a robust liquidity source that can be used to service debt, fund dividends, share buy‑backs, or strategic investments. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": "78114000000",
    "net_debt_usd": "41809000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": null,
    "operating_cash_flow_less_capex_usd": "136056000000"
”)
- **calculation**: Operating income for FY2026 = $158,063 M. Margin = Operating income / Revenue (revenue not disclosed in evidence). The high operating profit demonstrates strong earnings generation capacity. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "158063000000",
        "unit": "USD",
        "start": "2025-09-28",
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)
- **fact**: Cash and cash equivalents at 2026‑09‑26 = $36,305 M, up from $35,934 M a year earlier (increase of $371 M). The balance provides a sizeable cash buffer. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "36305000000",
        "unit": "USD",
        "start": null,
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)
- **fact**: Defined long‑term debt at 2026‑09‑26 = $9,906 M (current) + $68,208 M (non‑current) = $78,114 M. ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "9906000000",
        "unit": "USD",
        "start": null,
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)
- **calculation**: Net debt at 2026‑09‑26 = $78,114 M debt – $36,305 M cash = $41,809 M. Relative to operating cash flow ($136,056 M) this net‑debt/CF ratio is only 0.31, indicating low leverage pressure. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "82347000000",
    "net_debt_usd": "42803000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": null,
”)
- **calculation**: Rising‑debt flag shows a decrease of $12,564 M in total defined debt from 2025‑09‑27 ($90,678 M) to 2026‑09‑26 ($78,114 M). The trend actually reflects debt reduction, not a risk. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)
- **calculation**: Operating cash flow after capex for the nine‑month period to 2026‑06‑27 = $116,996 M – $6,799 M = $110,197 M, again showing strong cash generation across quarters. ([saved source](calculations.json); quote: “    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": null,
    "operating_cash_flow_less_capex_usd": "136056000000"
  },
  "10-Q": {
    "defined_debt_usd": "82347000000",
”)
- **fact**: Current portion of debt as of 2026‑06‑27 = $11,007 M, higher than $9,906 M at year‑end, but total debt still declined year‑over‑year (see E039). The increase is a timing effect of quarterly reporting, not a structural risk. ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "11007000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-27",
        "filed": "2026-07-31",
”)
- **unverifiable**: Interest expense and interest coverage ratio are not disclosed in the provided evidence; therefore the claim that interest coverage is “unknown” cannot be quantified. ([saved source](financial_flags.json); quote: “      "label": "Negative free cash flow",
      "formula": "operating cash flow - normalized capex outflow",
      "unit": "USD",
      "inputs": [
        {
          "concept": "cash_from_operations",
          "slot": "current",
”)
- **unverifiable**: Details on debt maturities, covenant compliance, and non‑debt obligations (e.g., operating leases, capitalised software) are absent, leaving a gap in assessing future refinancing risk. ([saved source](financial_flags.json); quote: “          "slot": "current",
          "value": "145097000000",
          "unit": "USD",
          "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
          "start": "2025-09-28",
          "end": "2026-09-26",
          "accession": "0000320193-26-000026",
”)
- **unverifiable**: The potential impact of macro‑economic factors (inflation, foreign‑exchange volatility) on earnings and cash flow is not quantifiable from the current data set. ([saved source](financial_flags.json); quote: “          "concept": "cash_from_operations",
          "slot": "current",
          "value": "145097000000",
          "unit": "USD",
          "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
          "start": "2025-09-28",
          "end": "2026-09-26",
”)

### Future Pressure

- **scenario**: If interest rates rise materially, the cost of refinancing the $78 B debt portfolio could increase, compressing the currently generous cash‑flow cushion. ([saved source](financial_flags.json); quote: “      "label": "Negative free cash flow",
      "formula": "operating cash flow - normalized capex outflow",
      "unit": "USD",
      "inputs": [
        {
          "concept": "cash_from_operations",
          "slot": "current",
”)
- **scenario**: Higher capex requirements for new product lines or supply‑chain investments could reduce the operating‑cash‑flow‑after‑capex surplus. ([saved source](financial_flags.json); quote: “          "concept": "cash_from_operations",
          "slot": "current",
          "value": "145097000000",
          "unit": "USD",
          "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
          "start": "2025-09-28",
          "end": "2026-09-26",
”)
- **scenario**: Potential regulatory changes (e.g., privacy, digital‑services taxes) could affect net margins and therefore operating cash generation. ([saved source](financial_flags.json); quote: “          "slot": "current",
          "value": "145097000000",
          "unit": "USD",
          "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
          "start": "2025-09-28",
          "end": "2026-09-26",
          "accession": "0000320193-26-000026",
”)

### Unresolved questions

- What is the total interest expense for FY2026 and the resulting interest‑coverage ratio? (Evidence on interest expense is missing.)
- What are the exact maturities and coupon structures of the outstanding notes (1.625% 2026, 2.0% 2027, etc.) and the schedule of principal repayments? (Only note titles are listed; no amount breakdown.)
- Are there significant off‑balance‑sheet obligations (operating leases, purchase‑order financing, contingent liabilities) that would affect net debt? (Not disclosed.)
- What is the composition of the cash balance (restricted cash, marketable securities) that could affect liquidity flexibility? (Only cash & cash equivalents shown.)
- How do foreign‑currency exposures impact reported cash and debt figures? (No foreign‑currency breakdown provided.)

## Simulated rival CFO

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### Findings

- **judgment**: The modest cash increase offers little cushion against any unexpected cash drain. A cash buffer of only ~1 % of total debt (~$78 bn) is thin for a company with large, multi‑year bond issuances. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "371000000",
      "status": "no_flag",
      "calculation": "36305000000 - 35934000000 = 371000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **judgment**: While headline debt fell, the reduction is largely a bookkeeping effect (re‑classification of current vs non‑current) rather than genuine deleveraging. The prior‑period debt figures (non‑current $78.328 bn, current $12.35 bn) are from the 2025 balance sheet (E071‑E077). ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)
- **judgment**: The excess cash flow is presented as a strength, but the filing provides no breakdown of how the $136 bn surplus was allocated – e.g., share buy‑backs, dividends, acquisitions, or increased working‑capital requirements. Without that detail the cash‑flow “cushion” may be overstated. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "136056000000",
      "status": "no_flag",
      "calculation": "145097000000 - 9041000000 = 136056000000 USD",
      "note": "Investigate operating cash flow, working capital, and capex; no cause has been established."
    },
”)
- **judgment**: Operating income appears robust, yet interest expense is not disclosed in the provided extracts, preventing any calculation of interest coverage. The credit report explicitly states interest coverage is unknown. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "158063000000",
        "unit": "USD",
        "start": "2025-09-28",
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)

### Challenge

- **scenario**: We challenge the implication that this automatically translates into debt‑service capacity. The filing does not disclose cash used for dividends ($X bn), share repurchases ($Y bn), or other financing activities. Without those figures, the net cash available for debt service cannot be verified. **Source check failed; unverified.**

### Future Pressure

- **unverifiable**: The schedule of upcoming principal repayments (2027‑2035) is missing, creating uncertainty about refinancing risk, especially if market conditions tighten. **Source check failed; unverified.**
- **unverifiable**: Without interest expense we cannot compute an interest‑coverage ratio, a key metric for credit risk. This gap prevents a clear assessment of the issuer’s ability to meet near‑term interest obligations. **Source check failed; unverified.**
- **unverifiable**: These could materially increase effective leverage and are not captured in the defined‑debt metric used in the report. **Source check failed; unverified.**
- **unverifiable**: If a large portion of the $36.3 bn cash balance is tied up in restricted cash or non‑liquid assets, the usable liquidity cushion would be smaller. **Source check failed; unverified.**

### Unresolved questions

- What is the amount of interest expense for FY‑2026 and Q2‑2026?
- What are the scheduled principal repayments of the 1.625 % Notes due 2026, 2.00 % Notes due 2027, etc.? (see E098‑E103 for note terms but not amounts)
- How much cash was used for dividends and share repurchases during FY‑2026?
- What is the composition of cash and cash equivalents (restricted vs unrestricted, marketable securities)?
- Are there any covenant breaches or upcoming covenant tests tied to leverage or cash‑flow coverage?
- What is the total amount of off‑balance‑sheet obligations (operating leases, contingent liabilities) that could affect net debt?

## Credit Review Judge

### Findings

- **judgment**: Operating cash flow ($145,097 M) exceeds capital spending ($9,041 M) by $136,056 M for FY2026, providing a sizeable internal financing source. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": "78114000000",
    "net_debt_usd": "41809000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": null,
    "operating_cash_flow_less_capex_usd": "136056000000"
”)
- **judgment**: Operating income for FY2026 is $158,063 M, indicating strong earnings generation. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "158063000000",
        "unit": "USD",
        "start": "2025-09-28",
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)
- **judgment**: Cash and cash equivalents at 2026‑09‑26 are $36,305 M, up $371 M YoY, reinforcing liquidity. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "36305000000",
        "unit": "USD",
        "start": null,
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)
- **judgment**: Defined long‑term debt at 2026‑09‑26 totals $78,114 M ($9,906 M current + $68,208 M non‑current). ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "9906000000",
        "unit": "USD",
        "start": null,
        "end": "2026-09-26",
        "filed": "2026-11-03",
”)
- **judgment**: Net debt ($41,809 M) is only ~0.31 × operating cash flow ($136,056 M), indicating low leverage pressure. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "82347000000",
    "net_debt_usd": "42803000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": null,
”)
- **judgment**: Total defined debt fell by $12,564 M from prior year (90,678 M → 78,114 M), confirming genuine deleveraging. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)

### Challenge

- **calculation**: Rival CFO’s statement that cash equals ~1 % of total debt is incorrect; cash ($36.3 B) / total debt ($78.1 B) ≈ 46 %. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "371000000",
      "status": "no_flag",
      "calculation": "36305000000 - 35934000000 = 371000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **scenario**: Company CFO’s claim that the $136 B cash‑flow‑after‑capex surplus is a free cushion is limited because the filing does not disclose how the surplus was allocated (dividends, buy‑backs, acquisitions, working‑capital changes).
- **unverifiable**: Both CFOs reference interest‑coverage ratios, but interest expense is not present in the supplied evidence; the ratio cannot be calculated.

### Future Pressure

- **scenario**: A material rise in market rates could increase the refinancing cost of the $78 B outstanding debt, eroding the current cash‑flow cushion. ([saved source](financial_flags.json); quote: “      "label": "Negative free cash flow",
      "formula": "operating cash flow - normalized capex outflow",
      "unit": "USD",
      "inputs": [
        {
          "concept": "cash_from_operations",
          "slot": "current",
”)
- **scenario**: Higher capex requirements for new product lines or supply‑chain upgrades could reduce the operating‑cash‑flow‑after‑capex surplus. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "136056000000",
      "status": "no_flag",
      "calculation": "145097000000 - 9041000000 = 136056000000 USD",
      "note": "Investigate operating cash flow, working capital, and capex; no cause has been established."
    },
”)
- **unverifiable**: The schedule of principal repayments (2027‑2035) is not disclosed, creating uncertainty about near‑term refinancing risk.

### Unresolved questions

- What is the total interest expense for FY2026 and Q2‑2026, and consequently the interest‑coverage ratio?
- What are the exact maturities, coupon amounts, and principal repayment schedule for each outstanding note (e.g., 1.625 % 2026, 2.00 % 2027, etc.)?
- How was the $136 B cash‑flow‑after‑capex surplus allocated – dividends, share repurchases, acquisitions, working‑capital, or other uses?
- What proportion of the $36.3 B cash balance is restricted or invested in marketable securities versus unrestricted cash?
- Are there material off‑balance‑sheet obligations (operating leases, purchase‑order financing, contingent liabilities) that would affect net‑debt calculations?
- What foreign‑currency exposure exists in the cash and debt figures, and how might FX movements impact liquidity?
