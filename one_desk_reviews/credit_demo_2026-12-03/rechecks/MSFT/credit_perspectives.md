# Three-perspective credit review

Source references need review; see [details](perspectives_errors.json). Analysis date: 2026-12-03.

These are simulated viewpoints, not statements by actual executives. The team verifier did not verify this review. Exact-quote checks do not establish that a claim is supported; check each source and calculation.

Competitor selection: generic rival CFO (generic). See [selection evidence](competitor_selection.json).

## Simulated company CFO

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### Findings

- **fact**: Cash and cash equivalents were $20,935 million at 30 Jun 2026. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "20935000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Defined long‑term debt (current + non‑current) was $40,294 million at 30 Jun 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Net debt (defined debt – cash) = $40,294 m – $20,935 m = $19,359 million for FY 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **fact**: Operating income for FY 2026 (2025‑07‑01 to 2026‑06‑30) was $155,237 million. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "155237000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Interest expense for FY 2026 (2025‑07‑01 to 2026‑06‑30) was $3,051 million. ([saved source](facts.json); quote: “      "interest_expense": {
        "tag": "us-gaap:InterestExpenseNonoperating",
        "value": "3051000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Interest‑coverage ratio (operating income ÷ interest expense) = $155,237 m ÷ $3,051 m = **50.9×** for FY 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **fact**: Operating cash flow for FY 2026 (2025‑07‑01 to 2026‑06‑30) was $182,935 million. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "182935000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Capital expenditures for FY 2026 (2025‑07‑01 to 2026‑06‑30) were $115,948 million. ([saved source](facts.json); quote: “      "capex": {
        "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "value": "115948000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Operating cash flow less capex = $182,935 m – $115,948 m = **$66,987 million** surplus for FY 2026. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
    "operating_cash_flow_less_capex_usd": "66987000000"
”)
- **fact**: Operating cash flow for Q3 2026 (2026‑07‑01 to 2026‑09‑30) was $58,000 million. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "182935000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Capital expenditures for Q3 2026 were $39,367 million. ([saved source](facts.json); quote: “      "capex": {
        "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "value": "115948000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Operating cash flow less capex for Q3 2026 = $58,000 m – $39,367 m = **$18,633 million** surplus. ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
    "operating_cash_flow_less_capex_usd": "18633000000"
”)
- **fact**: Interest‑coverage ratio for Q3 2026 (45,915 m ÷ 870 m) = **52.8×**. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)
- **fact**: Cash declined by $9,307 million from $30,242 million (30 Jun 2025) to $20,935 million (30 Jun 2026). ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-9307000000",
      "status": "triggered",
      "calculation": "20935000000 - 30242000000 = -9307000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **calculation**: Total defined long‑term debt fell from $43,151 million (30 Jun 2025) to $40,294 million (30 Jun 2026), a reduction of $2,857 million. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Debt reduction calculation: Prior debt = $2,999 m (current) + $40,152 m (non‑current) = $43,151 m (E071 + E076). Current debt = $9,227 m (current) + $31,067 m (non‑current) = $40,294 m (E003 + E008). Change = $40,294 m – $43,151 m = **‑$2,857 m**. ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "9227000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)

### Challenge

- **judgment**: The “Declining cash” flag (‑$9.3 bn) may overstate liquidity risk because the remaining cash balance of $20.9 bn still exceeds the quarterly operating‑cash‑flow‑minus‑capex surplus ($18.6 bn) and provides ample headroom for short‑term obligations, dividend payments, and share‑repurchase programmes. **Source check failed; unverified.**
- **judgment**: The “Rising debt” flag is misleading; the underlying data show a net reduction of $2.9 bn in defined long‑term debt over the year, indicating decreasing leverage rather than an upward trend. **Source check failed; unverified.**

### Future Pressure

- **unverifiable**: Schedule and magnitude of principal repayments on the defined long‑term debt over the next 3‑5 years are not disclosed in the available filings.
- **unverifiable**: Off‑balance‑sheet commitments (operating leases, revolving credit facilities, pension obligations, or other contingent liabilities) are not quantified in the extracted data, leaving a potential blind spot for total leverage.
- **judgment**: If future capital spending accelerates faster than operating cash‑flow growth, the FY 2026 cash‑flow‑minus‑capex surplus of $66.9 bn could be eroded, tightening liquidity cushions. **Source check failed; unverified.**
- **scenario**: Macro‑economic slowdown or adverse foreign‑exchange movements could compress operating income, which would reduce both the interest‑coverage ratio and the operating‑cash‑flow‑minus‑capex buffer.

### Unresolved questions

- What is the detailed repayment schedule (amounts and maturities) for the defined long‑term debt through the next 3‑5 years?
- Are there material off‑balance‑sheet obligations (e.g., operating leases, revolving credit facilities, pension liabilities) that would affect net leverage and liquidity?
- What proportion of the $20.9 bn cash balance is restricted, escrowed, or earmarked for specific purposes, reducing the amount truly available for discretionary use?
- How much of the cash decline from 2025 to 2026 is attributable to share‑repurchases, acquisitions, or other discretionary cash uses versus operating cash‑flow dynamics?

## Simulated rival CFO

### Findings

- **calculation**: The decline is confirmed by the prior‑period cash figure (E059) and the latest cash figure (E013). This sizeable drawdown raises questions about the sources of cash outflows that are not captured in the credit‑review (e.g., dividends, share‑repurchases, acquisitions, tax payments). ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "20935000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: The FY‑end debt numbers are drawn from E003 (current) and E008 (non‑current). The Q3‑end current debt figure is disclosed in the credit report but not saved as a separate evidence entry, so the exact change cannot be fully verified. Nonetheless, the trend suggests a reduction in the defined debt component. ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "9227000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: High coverage is a positive signal, but it is based on accrual operating income, not cash available to service debt. No cash‑interest‑coverage metric is provided, leaving a gap in assessing actual debt‑service capacity. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "155237000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: The surplus (E037) is large, yet the credit‑review does not explain how the remainder was allocated (e.g., share buybacks, dividends, acquisitions, tax). Without that breakdown, the net cash position may be overstated. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "182935000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: [Judgment] The Q3 coverage remains strong, but again the metric is accrual‑based. No data on cash interest paid during the quarter is available, which limits confidence in cash‑interest coverage. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)

### Challenge

- **unverifiable**: [Challenge] The analysis only considers “defined long‑term debt” (current + non‑current). It omits other material borrowings such as commercial paper, revolving credit facilities, operating‑lease liabilities, and contingent obligations that may have increased. Because the evidence for total debt components is missing, the claim that debt is not rising cannot be fully substantiated. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)
- **scenario**: [Challenge] The high coverage is based on operating income, not cash‑generated earnings. A scenario where cash collections lag (e.g., higher accounts receivable, changes in working capital) could reduce cash‑interest coverage dramatically, even while operating income stays high. The credit‑review does not provide a cash‑interest‑coverage ratio, creating an evidence gap. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "155237000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)

### Future Pressure

- **judgment**: If the surplus is consistently used for capital returns (share buy‑backs, dividends) or strategic M&A, the cash buffer may erode, limiting flexibility for debt refinancing or weathering market downturns. The absence of a detailed cash‑use schedule hampers assessment of future liquidity pressure. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "20935000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **unverifiable**: [Scenario] Should the company rely on sizeable revolving credit facilities or issue additional short‑term commercial paper, net debt could rise, tightening covenant ratios. Without evidence on total debt, this remains a potential risk. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)

### Unresolved questions

- What proportion of the FY cash surplus ($66.987 bn) was used for share repurchases, dividend payments, acquisitions, tax settlements, or other financing activities?
- What are the outstanding balances of commercial paper, revolving credit facilities, and operating‑lease liabilities that are excluded from the ‘defined long‑term debt’ measure?
- What are the maturities and covenant thresholds for the existing debt portfolio, and are any upcoming maturities expected to require refinancing under potentially tighter market conditions?
- How does Microsoft’s cash‑interest‑coverage ratio (cash interest paid vs. cash generated) compare to the accrual‑based interest‑coverage presented?
- What is the outlook for capital expenditures and capex intensity in the cloud and AI segments, where competitive pressure is intensifying?
- How are emerging competitive threats (e.g., AWS, Google Cloud, OpenAI) expected to affect operating margins and cash generation in the next 12‑24 months? (No evidence of competitive analysis is present.)

## Credit Review Judge

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### Findings

- **fact**: Cash and cash equivalents were $20,935 million at 30 Jun 2026. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "20935000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Defined long‑term debt (current + non‑current) was $40,294 million at 30 Jun 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Net debt (defined debt – cash) = $40,294 m – $20,935 m = $19,359 million for FY 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **fact**: Operating income for FY 2026 (2025‑07‑01 to 2026‑06‑30) was $155,237 million. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "155237000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Interest expense for FY 2026 (2025‑07‑01 to 2026‑06‑30) was $3,051 million. ([saved source](facts.json); quote: “      "interest_expense": {
        "tag": "us-gaap:InterestExpenseNonoperating",
        "value": "3051000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Interest‑coverage ratio (operating income ÷ interest expense) = $155,237 m ÷ $3,051 m = 50.9× for FY 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **fact**: Operating cash flow for FY 2026 (2025‑07‑01 to 2026‑06‑30) was $182,935 million. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "182935000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Capital expenditures for FY 2026 (2025‑07‑01 to 2026‑06‑30) were $115,948 million. ([saved source](facts.json); quote: “      "capex": {
        "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "value": "115948000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Operating cash flow less capex = $182,935 m – $115,948 m = $66,987 million surplus for FY 2026. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
    "operating_cash_flow_less_capex_usd": "66987000000"
”)
- **fact**: Operating cash flow for Q3 2026 (2026‑07‑01 to 2026‑09‑30) was $58,000 million. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "182935000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Capital expenditures for Q3 2026 were $39,367 million. ([saved source](facts.json); quote: “      "capex": {
        "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "value": "115948000000",
        "unit": "USD",
        "start": "2025-07-01",
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Operating cash flow less capex for Q3 2026 = $58,000 m – $39,367 m = $18,633 million surplus. ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
    "operating_cash_flow_less_capex_usd": "18633000000"
”)
- **calculation**: Interest‑coverage ratio for Q3 2026 = $45,915 m ÷ $870 m = 52.8×. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)
- **judgment**: Cash declined by $9,307 million from $30,242 million (30 Jun 2025) to $20,935 million (30 Jun 2026) [E069]. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-9307000000",
      "status": "triggered",
      "calculation": "20935000000 - 30242000000 = -9307000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **calculation**: Defined long‑term debt fell by $2,857 million from $43,151 million (30 Jun 2025) to $40,294 million (30 Jun 2026) [E036]. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)

### Challenge

- **judgment**: Overall, the credit picture for Microsoft Corp (MSFT) is strong: operating income and cash‑flow generation are large relative to debt, and interest‑coverage ratios exceed 50× on an accrual basis. However, the evidence is limited to defined long‑term debt and does not include total borrowings (e.g., commercial paper, revolving facilities) or off‑balance‑sheet commitments, leaving a gap in total leverage assessment. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **judgment**: Company‑CFO’s dismissal of the “Declining cash” flag understates the liquidity concern. The flag records a $9.3 bn reduction in cash (from $30.242 bn to $20.935 bn) [E069]. While the operating‑cash‑flow‑minus‑capex surplus ($66.9 bn) [E037] is larger than the cash balance, that surplus is a flow, not a stock, and does not directly replenish cash on hand. Therefore the cash decline still represents a net reduction in liquid assets that could constrain short‑term flexibility. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-9307000000",
      "status": "triggered",
      "calculation": "20935000000 - 30242000000 = -9307000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **judgment**: Rival‑CFO’s claim that the “Rising debt” flag is misleading is well‑supported. Defined long‑term debt fell from $43.151 bn (2025‑06‑30) to $40.294 bn (2026‑06‑30), a $2.857 bn decrease [E036] confirmed by the component calculations using E003, E008, E071, and E076. The flag’s label therefore misrepresents the actual trend. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **unverifiable**: Both CFOs cite “high coverage is a positive signal, but it is based on accrual operating income, not cash‑interest coverage.” The filings do not disclose cash interest paid or a cash‑interest‑coverage metric, so the adequacy of cash‑based debt service capacity cannot be confirmed.
- **unverifiable**: Rival‑CFO asserts that the cash surplus may have been used for share repurchases, dividends, acquisitions, or tax payments, but the filings do not break out cash‑flow uses beyond operating cash flow and capex. This allocation is therefore unverifiable with the provided data.

### Future Pressure

- **judgment**: If capital expenditures accelerate faster than operating cash‑flow growth, the FY 2026 cash‑flow‑minus‑capex buffer of $66.987 bn could shrink, reducing liquidity cushions for debt repayments and discretionary returns. **Source check failed; unverified.**
- **scenario**: A macro‑economic slowdown or adverse foreign‑exchange movement could compress operating income, lowering both the accrual‑based interest‑coverage ratio (currently 50.9× FY 2026 [E036] and 52.8× Q3 2026 [E041]) and the cash‑flow surplus, thereby increasing liquidity pressure.
- **unverifiable**: The schedule and magnitude of principal repayments on the defined long‑term debt over the next 3‑5 years are not disclosed, creating uncertainty about near‑term refinancing needs.
- **unverifiable**: Off‑balance‑sheet obligations (operating leases, revolving credit facilities, pension obligations) are not quantified, leaving a potential blind spot for total leverage and covenant compliance.

### Unresolved questions

- What is the detailed repayment schedule (amounts and maturities) for the defined long‑term debt through the next 3‑5 years?
- What are the outstanding balances of commercial paper, revolving credit facilities, and operating‑lease liabilities that are excluded from the ‘defined long‑term debt’ measure?
- What proportion of the $20.935 bn cash balance is restricted, escrowed, or earmarked for specific purposes, reducing the amount truly available for discretionary use?
- How much of the $9.307 bn cash decline from 2025 to 2026 is attributable to share‑repurchases, dividends, acquisitions, tax payments, or other financing activities?
- What is Microsoft’s cash‑interest‑coverage ratio (cash interest paid vs. cash generated) compared with the accrual‑based interest‑coverage presented?
