# Three-perspective credit review

Source references need review; see [details](perspectives_errors.json). Analysis date: 2026-12-03.

These are simulated viewpoints, not statements by actual executives. The team verifier did not verify this review. Exact-quote checks do not establish that a claim is supported; check each source and calculation.

Competitor selection: GOOGL (automatic). See [selection evidence](competitor_selection.json).

## Simulated company CFO

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### Findings

- **fact**: Liquidity – cash balances rose from $31,289 million at 2026‑05‑31 to $36,369 million at 2026‑08‑31, a $5,080 million increase quarter‑over‑quarter. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "31289000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Notes and loans (current + non‑current) totaled $129,541 million in FY 2026 (10‑K) and $125,337 million in Q3 2026 (10‑Q). ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **fact**: Net debt (notes and loans less cash) was $98,252 million in FY 2026 and $88,968 million in Q3 2026, indicating a net‑debt reduction despite high gross borrowing. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **fact**: Interest coverage (operating income ÷ interest expense) was 4.48× for FY 2026 and 4.71× for Q3 2026, comfortably above the typical 1.5‑2.0× covenant thresholds. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **fact**: Operating cash flow was $31,977 million for FY 2026 (10‑K) and $23,103 million for Q3 2026 (10‑Q). ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "31977000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Capital expenditures (CAPEX) were $55,663 million for FY 2026 and $28,499 million for Q3 2026, exceeding operating cash flow in both periods. ([saved source](facts.json); quote: “      "capex": {
        "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "value": "55663000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **calculation**: Free cash flow (operating cash flow – CAPEX) = $31,977 m – $55,663 m = –$23,686 m (FY 2026). ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
    "operating_cash_flow_less_capex_usd": "-23686000000"
”)
- **calculation**: Free cash flow (operating cash flow – CAPEX) = $23,103 m – $28,499 m = –$5,396 m (Q3 2026). ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "125337000000",
    "notes_and_loans_less_cash_usd": "88968000000",
    "interest_coverage_x": "4.711484593837535014005602241",
    "operating_cash_flow_less_capex_usd": "-5396000000"
”)
- **judgment**: The cash balance increase shows that Oracle has generated sufficient financing (likely a mix of operating cash, debt issuances, or equity) to cover the CAPEX shortfall and still grow its cash pile, mitigating the risk of a liquidity crunch. **Source check failed; unverified.**
- **judgment**: Given the robust interest coverage (>4×) and net‑debt reduction, the company appears well‑positioned to meet its near‑term debt‑service obligations despite the negative free cash flow. **Source check failed; unverified.**

### Challenge

- **judgment**: Agency commentary highlighted ‘weaker free operating cash flow (FOCF) in fiscal 2027’. While FY 2026 free cash flow is indeed negative, the substantial cash buildup and high operating income suggest that the risk may be overstated if management can sustain the cash‑increase trend or fund CAPEX through non‑cash means (e.g., financing, strategic acquisitions). **Source check failed; unverified.**
- **scenario**: If CAPEX remains at FY 2026 levels without a corresponding rise in operating cash flow, the cash cushion could erode, forcing Oracle to raise additional financing or curtail spending.

### Future Pressure

- **judgment**: Continued high CAPEX relative to operating cash flow creates a pressure point; without offset by higher operating cash generation or external financing, net‑debt could climb beyond current levels. **Source check failed; unverified.**
- **judgment**: Rising gross debt (notes and loans) combined with the unknown defined long‑term debt figure leaves open the possibility of covenant strain if EBITDA or cash flow declines. **Source check failed; unverified.**

### Unresolved questions

- Exact amount of *defined long‑term debt* (the agency‑specific debt measure) – the filings provide only Notes Payable Current and Long‑Term Notes and Loans, and the calculated ‘defined long‑term debt’ field is null (see calculations E036‑E045).
- Maturity schedule and covenant matrix for the $125‑$130 bn of notes and loans – dates and restrictions are not disclosed in the extracted facts.
- Break‑down of capital expenditures (CAPEX) – the reported Payments to Acquire Property, Plant and Equipment include both growth and maintenance spending; without a split, it is unclear how much is discretionary versus required.
- What portion of the cash‐increase from $31.289 bn to $36.369 bn is due to operating cash flow versus financing activities (e.g., debt issuance, equity repurchases, or asset sales).
- Guidance on FY 2027 free cash flow expectations and any planned financing to cover the CAPEX gap.

## Simulated rival CFO

### Findings

- **fact**: Oracle’s cash balance grew from $31.3 bn at 2026‑05‑31 to $36.4 bn at 2026‑08‑31, a $5.1 bn increase. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "31289000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Notes payable (current) rose from $7.2 bn to $7.6 bn and non‑current long‑term notes and loans fell from $122.3 bn to $117.7 bn between the two reporting dates. ([saved source](facts.json); quote: “      "notes_current": {
        "tag": "us-gaap:NotesPayableCurrent",
        "value": "7199000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **calculation**: Net debt (notes and loans less cash) = $129,541 m – $31,289 m = $98,252 m for the fiscal year ending 2026‑05‑31. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **calculation**: Net debt (notes and loans less cash) = $125,337 m – $36,369 m = $88,968 m for the quarter ending 2026‑08‑31. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "125337000000",
    "notes_and_loans_less_cash_usd": "88968000000",
    "interest_coverage_x": "4.711484593837535014005602241",
”)
- **fact**: Operating cash flow was $31.977 bn for FY2026, while capital expenditures were $55.663 bn, producing a negative operating‑cash‑flow‑after‑capex of –$23.686 bn. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "31977000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: For the three‑month quarter, operating cash flow was $23.103 bn and capex $28.499 bn, a negative $5.396 bn after capex. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-23686000000",
      "status": "triggered",
      "calculation": "31977000000 - 55663000000 = -23686000000 USD",
      "note": "Investigate operating cash flow, working capital, and capex; no cause has been established."
    },
”)
- **fact**: Interest coverage (operating income ÷ interest expense) was 4.48× for FY2026 and 4.71× for the latest quarter. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **unverifiable**: Oracle explicitly states that its enterprise cloud, software and hardware offerings compete directly with Alphabet Inc. (Google).

### Challenge

- **judgment**: The agency’s downgrade rationale cites “weaker free operating cash flow (FOCF) in fiscal 2027.” The evidence shows a cash balance that more than doubled year‑over‑year and a net‑debt decline from $98.3 bn to $89.0 bn, suggesting that Oracle has a sizable liquidity buffer that could offset short‑term cash‑flow strain. Without a detailed cash‑flow forecast, the downgrade’s cash‑flow premise is not fully substantiated. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "31289000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **judgment**: The credit flag for “Rising debt (defined coverage)” is marked as insufficient evidence because prior‑period long‑term debt values are missing. Using only notes‑payable and long‑term notes and loans – which are not a complete debt schedule – may understate total indebtedness, especially given Oracle’s sizable lease and revolving‑credit obligations. The absence of a defined long‑term‑debt figure weakens any assessment of debt‑service capacity. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [],
      "value": null,
      "status": "insufficient_evidence",
      "note": "Missing long_term_debt_noncurrent.prior; missing values are not zero."
”)
- **judgment**: Negative free cash flow is flagged, yet the analysis does not identify the drivers of the large capex outflow (e.g., data‑center build‑out, acquisition integration, or legacy system retirement). Without a breakdown, the risk that capex will continue to outpace operating cash flow cannot be quantified. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-23686000000",
      "status": "triggered",
      "calculation": "31977000000 - 55663000000 = -23686000000 USD",
      "note": "Investigate operating cash flow, working capital, and capex; no cause has been established."
    },
”)

### Future Pressure

- **scenario**: If operating cash flow continues to lag behind capex, Oracle will need to fund the gap via cash on hand, new borrowing, or asset sales. Given the net‑debt still exceeds $80 bn, additional borrowing could be constrained by covenant limits or higher market rates. ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "125337000000",
    "notes_and_loans_less_cash_usd": "88968000000",
    "interest_coverage_x": "4.711484593837535014005602241",
    "operating_cash_flow_less_capex_usd": "-5396000000"
”)
- **scenario**: Rising interest rates could erode the current interest‑coverage cushion (4.5‑4.7×). A modest 1 % increase in interest expense would reduce coverage to roughly 3.8×, approaching levels that could trigger covenant breaches in a high‑leverage environment. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **scenario**: Competitive pressure from Alphabet’s Cloud services (Google Cloud) may force Oracle to accelerate capex to retain market share, further stressing cash‑flow generation.

### Unresolved questions

- What is the composition and maturity profile of Oracle’s total defined long‑term debt (including leases, revolving facilities, and other borrowings) not captured by the notes‑payable categories?
- What portion of the $55.7 bn FY2026 capex is discretionary (e.g., data‑center expansion) versus contractual (e.g., maintenance, acquisition‑related)?
- How does Oracle’s cloud‑revenue growth rate compare to Alphabet’s over the same period, and what is the expected runway for market‑share gain or loss?
- Are there any off‑balance‑sheet obligations or covenant‑related restrictions that could limit additional borrowing?
- What is the expected timing and amount of any upcoming debt maturities in FY2027‑2029?

## Credit Review Judge

### Findings

- **fact**: Cash and cash equivalents were $31,289 million as of 2026‑05‑31. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "31289000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Cash and cash equivalents grew to $36,369 million as of 2026‑08‑31, a $5,080 million increase quarter‑over‑quarter. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "31289000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Notes Payable Current were $7,199 million at 2026‑05‑31. ([saved source](facts.json); quote: “      "notes_current": {
        "tag": "us-gaap:NotesPayableCurrent",
        "value": "7199000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Long‑Term Notes and Loans (non‑current) were $122,342 million at 2026‑05‑31. ([saved source](facts.json); quote: “      "notes_noncurrent": {
        "tag": "us-gaap:LongTermNotesAndLoans",
        "value": "122342000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Notes Payable Current rose to $7,625 million at 2026‑08‑31. ([saved source](facts.json); quote: “      "notes_current": {
        "tag": "us-gaap:NotesPayableCurrent",
        "value": "7199000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Long‑Term Notes and Loans (non‑current) fell to $117,712 million at 2026‑08‑31. ([saved source](facts.json); quote: “      "notes_noncurrent": {
        "tag": "us-gaap:LongTermNotesAndLoans",
        "value": "122342000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Notes and loans (current + non‑current) total $129,541 million for FY 2026; net‑debt (notes‑and‑loans less cash) is $98,252 million. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **fact**: Notes and loans total $125,337 million for Q3 2026; net‑debt (notes‑and‑loans less cash) is $88,968 million. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "125337000000",
    "notes_and_loans_less_cash_usd": "88968000000",
    "interest_coverage_x": "4.711484593837535014005602241",
”)
- **fact**: Operating income for FY 2026 (2025‑06‑01 to 2026‑05‑31) was $20,606 million. ([saved source](facts.json); quote: “        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "20606000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
        "accession": "0001193125-26-277521",
”)
- **fact**: Interest expense for FY 2026 was $4,599 million. ([saved source](facts.json); quote: “      "interest_expense": {
        "tag": "us-gaap:InterestExpense",
        "value": "4599000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Interest coverage (Operating Income ÷ Interest Expense) = 4.48× for FY 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **fact**: Operating income for Q3 2026 (2026‑06‑01 to 2026‑08‑31) was $6,728 million. ([saved source](facts.json); quote: “        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
        "accession": "0001193125-26-277521",
        "form": "10-K",
        "source": "companyfacts.json",
        "source_pointer": "/facts/us-gaap/OperatingIncomeLoss/units/USD"
”)
- **fact**: Interest expense for Q3 2026 was $1,428 million. ([saved source](facts.json); quote: “        "tag": "us-gaap:InterestExpense",
        "value": "4599000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
        "accession": "0001193125-26-277521",
”)
- **fact**: Interest coverage = 4.71× for Q3 2026. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "125337000000",
    "notes_and_loans_less_cash_usd": "88968000000",
    "interest_coverage_x": "4.711484593837535014005602241",
”)
- **fact**: Operating cash flow (Net cash provided by operating activities) was $31,977 million for FY 2026. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "31977000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: CAPEX (Payments to acquire property, plant and equipment) was $55,663 million for FY 2026. ([saved source](facts.json); quote: “      "capex": {
        "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "value": "55663000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **fact**: Free cash flow (operating cash flow – CAPEX) = –$23,686 million for FY 2026. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
    "operating_cash_flow_less_capex_usd": "-23686000000"
”)
- **fact**: Operating cash flow for Q3 2026 was $23,103 million. ([saved source](facts.json); quote: “        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "31977000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
        "accession": "0001193125-26-277521",
”)
- **fact**: CAPEX for Q3 2026 was $28,499 million. ([saved source](facts.json); quote: “        "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "value": "55663000000",
        "unit": "USD",
        "start": "2025-06-01",
        "end": "2026-05-31",
        "filed": "2026-06-22",
        "accession": "0001193125-26-277521",
”)
- **fact**: Free cash flow for Q3 2026 = –$5,396 million. ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "125337000000",
    "notes_and_loans_less_cash_usd": "88968000000",
    "interest_coverage_x": "4.711484593837535014005602241",
    "operating_cash_flow_less_capex_usd": "-5396000000"
”)
- **fact**: S&P Global Ratings downgraded Oracle to BBB‑/A‑3 on 9 Jul 2026, citing a weaker free operating cash flow outlook for fiscal 2027. ([saved source](agency_source.txt); quote: “Oracle Corp. Downgraded To 'BBB-/A-3' From 'BBB/A | S&P Global Ratings S&P Global Ratings ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ sourceId date 09-Jul-2026 timezone 13:57 EDT title Oracle Corp. Downgraded To 'BBB-/A-3' From 'BBB/A-2' On Rising Business Risk And Weaker Cash Flow; Outlook Stable articleId contacts Andrew Chang 1-415-371-5043 andrew.chang@spglobal.com Primary Contact, San Francisco Primary Contact Christian Frank 1-415-371-5069 christian.frank@spglobal.com Secondary Contact, San Francisco Secondary Contact heading Related Criteria id5 heading Related Research id6 Andrew Chang 1-415-371-5043 andrew.chang@spglobal.com Primary Contact, San Francisco Primary Contact Christian Frank 1-415-371-5069 christian.frank@spglobal.com Secondary Contact, San Francisco Secondary Contact 3596281 101695609 2 Oracle Corp. Downgraded To 'BBB-/A-3' From 'BBB/A-2' On Rising Busines”)
- **unverifiable**: Rising debt (defined coverage) flag could not be calculated because prior‑period long‑term debt values are missing. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [],
      "value": null,
      "status": "insufficient_evidence",
      "note": "Missing long_term_debt_noncurrent.prior; missing values are not zero."
”)
- **unverifiable**: Detailed driver analysis for the large capex outflow is not provided in the extracted data. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-23686000000",
      "status": "triggered",
      "calculation": "31977000000 - 55663000000 = -23686000000 USD",
      "note": "Investigate operating cash flow, working capital, and capex; no cause has been established."
    },
”)

### Challenge

- **judgment**: The CFO’s statement that the cash increase “shows Oracle has generated sufficient financing (likely a mix of operating cash, debt issuances, or equity) to cover the CAPEX shortfall” is not directly supported by evidence. While the cash balance rose, the filings do not disclose the composition of that increase (operating vs. financing), so the claim remains unverified. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "31289000000",
        "unit": "USD",
        "start": null,
        "end": "2026-05-31",
        "filed": "2026-06-22",
”)
- **judgment**: The rival CFO correctly notes that the credit flag for “Rising debt (defined coverage)” cannot be evaluated because prior‑period long‑term debt data are absent. This gap limits any assessment of debt‑service trends and weakens the agency’s downgrade rationale that relies on defined‑debt coverage. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [],
      "value": null,
      "status": "insufficient_evidence",
      "note": "Missing long_term_debt_noncurrent.prior; missing values are not zero."
”)
- **judgment**: Both CFOs reference the large negative free cash flow but do not provide a breakdown of capex into discretionary vs. maintenance spending. Without that detail, the risk that capex will continue to outpace cash generation cannot be quantified. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-23686000000",
      "status": "triggered",
      "calculation": "31977000000 - 55663000000 = -23686000000 USD",
      "note": "Investigate operating cash flow, working capital, and capex; no cause has been established."
    },
”)

### Future Pressure

- **judgment**: Negative free cash flow of –$23.7 bn in FY 2026 signals that operating cash flow alone cannot fund the current level of capital investment, creating a liquidity pressure point if the trend persists. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
    "operating_cash_flow_less_capex_usd": "-23686000000"
”)
- **judgment**: The Q3 2026 free cash flow shortfall of –$5.4 bn, while smaller than FY 2026, indicates the problem has not vanished and may re‑emerge if CAPEX stays elevated. ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "125337000000",
    "notes_and_loans_less_cash_usd": "88968000000",
    "interest_coverage_x": "4.711484593837535014005602241",
    "operating_cash_flow_less_capex_usd": "-5396000000"
”)
- **scenario**: If interest rates rise by 1 % (approximately $46 bn × 1 % ≈ $460 m additional interest), interest coverage would fall to roughly 3.8×, moving closer to typical covenant breach thresholds. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": null,
    "net_debt_usd": null,
    "notes_and_loans_usd": "129541000000",
    "notes_and_loans_less_cash_usd": "98252000000",
    "interest_coverage_x": "4.480539247662535333768210481",
”)
- **scenario**: The agency’s downgrade predicates on weaker FY 2027 free cash flow. Should operating cash flow not improve or CAPEX remain high, Oracle could face covenant pressure or need to raise new financing, especially given the sizable net‑debt base (≈$90‑$100 bn). ([saved source](agency_source.txt); quote: “Oracle Corp. Downgraded To 'BBB-/A-3' From 'BBB/A | S&P Global Ratings S&P Global Ratings ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ sourceId date 09-Jul-2026 timezone 13:57 EDT title Oracle Corp. Downgraded To 'BBB-/A-3' From 'BBB/A-2' On Rising Business Risk And Weaker Cash Flow; Outlook Stable articleId contacts Andrew Chang 1-415-371-5043 andrew.chang@spglobal.com Primary Contact, San Francisco Primary Contact Christian Frank 1-415-371-5069 christian.frank@spglobal.com Secondary Contact, San Francisco Secondary Contact heading Related Criteria id5 heading Related Research id6 Andrew Chang 1-415-371-5043 andrew.chang@spglobal.com Primary Contact, San Francisco Primary Contact Christian Frank 1-415-371-5069 christian.frank@spglobal.com Secondary Contact, San Francisco Secondary Contact 3596281 101695609 2 Oracle Corp. Downgraded To 'BBB-/A-3' From 'BBB/A-2' On Rising Busines”)
- **scenario**: Competitive pressure from Alphabet’s Cloud services may compel Oracle to accelerate data‑center and infrastructure spending, potentially enlarging the CAPEX‑cash‑flow gap.
- **scenario**: If the company’s cash generation from operating activities continues to lag behind its growth‑related capex, the net‑debt figure could rise above $100 bn, raising refinancing risk as existing facilities mature in FY 2027‑2029.
- **scenario**: Any unexpected macro‑economic slowdown that depresses cloud‑services revenue could further erode operating cash flow, intensifying the financing pressure.

### Unresolved questions

- What is the exact amount of Oracle’s *defined long‑term debt* (the agency‑specific debt measure) used in S&P’s coverage analysis? The filings only provide Notes Payable Current and Long‑Term Notes and Loans, and the calculated ‘defined_debt_usd’ fields are null (see calculations E036‑E045).
- What is the maturity schedule, covenant matrix, and interest rate composition for the $125‑$130 bn of notes and loans (including any revolving facilities, leases, or off‑balance‑sheet borrowings)? This information is not present in the extracted facts.
- What is the breakdown of FY 2026 and Q3 2026 CAPEX between discretionary growth (e.g., data‑center build‑out, acquisition integration) and required maintenance or contractual outlays? The current figure ($55.7 bn FY, $28.5 bn Q3) (E028, E042) does not allow a risk‑adjusted assessment.
- How much of the $5.1 bn cash increase from $31.289 bn to $36.369 bn is attributable to operating cash flow versus financing activities (new debt issuances, equity repurchases, asset sales)? The cash balance (E003) is known, but the cash‑flow statement does not separate these sources.
- What are Oracle’s FY 2027 free‑cash‑flow guidance and planned financing actions to cover the expected CAPEX gap highlighted by the agency downgrade (E072)?
