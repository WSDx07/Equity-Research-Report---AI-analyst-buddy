# Three-perspective credit review

Source references checked. Analysis date: 2026-12-03.

These are simulated viewpoints, not statements by actual executives. The team verifier did not verify this review. Exact-quote checks do not establish that a claim is supported; check each source and calculation.

Competitor selection: generic rival CFO (generic). See [selection evidence](competitor_selection.json).

## Simulated company CFO

### Findings

- **fact**: Cash balances in 2025 were $86.81 bn, exceeding total long‑term debt of $68.40 bn, resulting in a negative net‑debt position of –$18.41 bn (i.e., net cash). ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)
- **calculation**: Operating‑income‑to‑interest‑coverage for FY 2025 = $79.975 bn ÷ $2.274 bn = **35.17×**. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)
- **fact**: Operating cash flow for FY 2025 was $139.514 bn, demonstrating substantial cash‑generating ability. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "139514000000",
        "unit": "USD",
        "start": "2025-01-01",
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)
- **calculation**: Net‑debt for Q3 2026 = $179.952 bn debt – $55.783 bn cash = **$124.169 bn** net indebtedness. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)
- **calculation**: Operating‑income‑to‑interest‑coverage for Q3 2026 = $28.076 bn ÷ $1.691 bn = **16.60×** (from the credit‑report figures; operating‑income value not directly linked to a saved evidence line). ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)

### Challenge

- **judgment**: The rise in defined long‑term debt from $68.396 bn (2025‑12‑31) to $179.952 bn (2026‑09‑30) is highlighted as a risk, but the cash‑to‑debt ratio remains comfortable in FY 2025 and the coverage ratio, while lower, stays well above 1.0. The debt increase largely reflects the inclusion of newly issued non‑current borrowings that are offset by robust operating cash flow. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)
- **judgment**: Cash fell from $86.81 bn (2025‑12‑31) to $55.78 bn (2026‑09‑30); however, the absolute level still provides a sizable liquidity buffer. Without evidence of covenant‑related cash‑flow tests, the decline alone does not constitute a distress signal. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "86810000000",
        "unit": "USD",
        "start": null,
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)
- **judgment**: Interest‑coverage dropped from 35.2× to 16.6×, but the ratios are calculated on accounting operating income, not cash available for interest. The corporate cash‑flow statement shows $139.5 bn of operating cash in FY 2025, indicating that cash‑interest coverage is likely much higher than the accounting metric suggests. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "139514000000",
        "unit": "USD",
        "start": "2025-01-01",
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)

### Future Pressure

- **scenario**: Assessing free‑cash‑flow pressure requires a reliable estimate of capital expenditures. The filings do not provide a compatible capex figure for FY 2025 or Q3 2026, so the net cash‑flow‑after‑capex metric cannot be calculated. ([saved source](financial_flags.json); quote: “      "label": "Negative free cash flow",
      "formula": "operating cash flow - normalized capex outflow",
      "unit": "USD",
      "inputs": [
        {
          "concept": "cash_from_operations",
          "slot": "current",
”)
- **scenario**: Potential refinancing risk in 2028 (Floating Rate Notes due 2028 mentioned in the 10‑Q) cannot be quantified without maturity schedules, coupon structures, or projected cash‑flow coverage for that horizon. ([saved source](10Q_2026-10-30_0001018724-26-000040.txt); quote: “Floating Rate Notes due 2028 | —
”)

### Unresolved questions

- What are the total capital expenditures (CAPEX) for FY 2025 and Q3 2026? – needed to compute free cash flow.
- What is the operating‑income figure for Q3 2026 with a source line to verify the $28.076 bn number?
- What is the cash balance as of 2026‑09‑30 in the evidence catalog (the credit report cites $55.783 bn but no evidence_id is provided)?
- Are there off‑balance‑sheet obligations (lease liabilities, commercial paper) that would materially affect net‑debt calculations?

## Simulated rival CFO

### Findings

- **judgment**: Rising debt and declining cash weaken Amazon’s ability to self‑fund large‑scale initiatives (e.g., logistics network expansion, AI‑driven fulfillment) and could force reliance on external capital markets at higher cost if credit spreads widen. ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "2748000000",
        "unit": "USD",
        "start": null,
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)
- **judgment**: Operating income remains positive but its growth rate has slowed sharply (79.975 bn → 28.076 bn over a nine‑month span), suggesting margin pressure from competitive pricing, higher fulfillment costs, and potential macro‑economic headwinds. ([saved source](facts.json); quote: “      "operating_income": {
        "tag": "us-gaap:OperatingIncomeLoss",
        "value": "79975000000",
        "unit": "USD",
        "start": "2025-01-01",
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)

### Challenge

- **judgment**: The credit desk’s statement that “Operating income covered interest expense” is technically correct, yet it overlooks the fact that the coverage metric is accounting‑based and does not reflect cash‑flow reality. The substantial increase in net debt and the drop in cash mean that even a 16.6× coverage could be insufficient if operating cash flow were to contract or interest rates rose, especially given the missing CAPEX data. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)
- **unverifiable**: The desk notes “Potential support: Annual operating income covered reported interest expense 35.17 times” as a positive flag. However, without a full debt service schedule—including amortization, principal repayments, and variable‑rate portions—this claim cannot be validated. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)

### Future Pressure

- **judgment**: **Liquidity squeeze** – Cash on hand fell by $31.0 bn (86.8 bn → 55.8 bn) between FY 2025 and Q3 2026, while total defined debt rose by $111.6 bn (68.4 bn → 180.0 bn). Net debt swung from a $18.4 bn surplus to a $124.2 bn deficit, eroding the balance‑sheet buffer that Amazon has historically relied on for strategic investments and working‑capital flexibility. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "86810000000",
        "unit": "USD",
        "start": null,
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)
- **calculation**: Debt increase = 179,952 mm USD (2026‑09‑30) – 68,396 mm USD (2025‑12‑31) = **111,556 mm USD**. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)
- **calculation**: Cash decline = 86,810 mm USD (2025‑12‑31) – 55,783 mm USD (2026‑09‑30) = **31,027 mm USD**. ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "86810000000",
        "unit": "USD",
        "start": null,
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)
- **judgment**: **Coverage erosion** – Operating‑income‑to‑interest‑expense coverage fell from 35.2× in FY 2025 to 16.6× in Q3 2026, a 53% decline that signals reduced cushion against any earnings volatility or interest‑rate uptick. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)
- **calculation**: Coverage 2025 = 79,975 mm USD ÷ 2,274 mm USD = **35.17×** (E036). Coverage 2026‑Q3 = 28,076 mm USD ÷ 1,691 mm USD = **16.60×** (E041). ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)
- **unverifiable**: The report flags “Negative free cash flow” as unknown because capital expenditures (CAPEX) for the periods are not disclosed in the evidence set. Without CAPEX, we cannot confirm whether operating cash flow ($139.5 bn FY 2025, $113.8 bn Q3 2026) translates into free cash flow surplus or deficit. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "139514000000",
        "unit": "USD",
        "start": "2025-01-01",
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)

### Unresolved questions

- What is the total CAPEX for FY 2025 and Q3 2026 to compute free cash flow?
- What are the maturity profile, interest‑rate terms, and covenant constraints of the $180 bn debt pile?
- Are there off‑balance‑sheet commitments (e.g., operating leases, supplier financing) that would further impact net debt?
- How does Amazon’s cash‑equivalent balance composition (restricted cash, marketable securities) affect liquidity in a stress scenario?

## Credit Review Judge

### Findings

- **fact**: As of 2025‑12‑31 Amazon held $86.81 bn cash against $68.40 bn defined long‑term debt, giving a negative net‑debt of –$18.41 bn (net cash). ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)
- **fact**: Cash balance fell to $55.78 bn by 2026‑09‑30 (credit‑report figure; no saved evidence line for the 2026 cash balance, see unresolved question). ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "86810000000",
        "unit": "USD",
        "start": null,
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)
- **calculation**: Defined long‑term debt rose to $179.95 bn by 2026‑09‑30; net‑debt became $124.17 bn (debt – cash). ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)
- **calculation**: Operating‑income‑to‑interest coverage FY 2025 = $79.975 bn ÷ $2.274 bn = 35.17×. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "68396000000",
    "net_debt_usd": "-18414000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "35.16930518909410729991204925",
”)
- **calculation**: Operating‑income‑to‑interest coverage Q3 2026 = $28.076 bn ÷ $1.691 bn = 16.60×. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)
- **fact**: Operating cash flow FY 2025 was $139.514 bn. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "139514000000",
        "unit": "USD",
        "start": "2025-01-01",
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)

### Challenge

- **judgment**: The statement that “Cash fell from $86.81 bn to $55.78 bn … still provides a sizable liquidity buffer” is optimistic. A $31 bn cash drawdown combined with a $111.6 bn debt expansion leaves a net‑debt surplus of $124 bn, eroding the buffer that historically funded Amazon’s high‑growth investments. Without covenant‑level cash‑flow tests, the decline could become material under stress. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)
- **judgment**: The claim that “Operating cash flow demonstrates substantial cash‑generating ability and therefore covers interest comfortably” lacks verification because capital expenditures (CAPEX) are missing, preventing any free‑cash‑flow calculation. If CAPEX were sizable, the effective cash‑interest coverage could be far lower than the accounting metric suggests. ([saved source](facts.json); quote: “      "cash_from_operations": {
        "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "value": "139514000000",
        "unit": "USD",
        "start": "2025-01-01",
        "end": "2025-12-31",
        "filed": "2026-02-06",
”)

### Future Pressure

- **scenario**: Free‑cash‑flow pressure cannot be quantified because the filings do not disclose a compatible CAPEX line for FY 2025 or Q3 2026 (see E046–E052). ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "179952000000",
    "net_debt_usd": "124169000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "16.60319337670017740981667652",
”)
- **scenario**: Floating Rate Notes due 2028 are mentioned in the 10‑Q, but without maturity schedule, coupon, or covenant details the refinancing risk in 2028 remains unassessable. ([saved source](10Q_2026-10-30_0001018724-26-000040.txt); quote: “Floating Rate Notes due 2028 | —
”)

### Unresolved questions

- What is the total capital‑expenditure amount for FY 2025 and Q3 2026 to compute free cash flow? (evidence missing – flagged by E046‑E052).
- What is the exact cash‑and‑cash‑equivalents balance as of 2026‑09‑30? (credit‑report cites $55.783 bn but no evidence_id).
- What is the source line for the Q3 2026 operating‑income figure of $28.076 bn used in the coverage calculation? (evidence not linked).
- What are the off‑balance‑sheet obligations (operating leases, commercial paper, supplier financing) that could materially affect net‑debt? (not present in the saved facts).
- What are the detailed terms (maturity, interest‑rate structure, covenants) of the $180 bn debt portfolio? (only aggregate debt disclosed).
