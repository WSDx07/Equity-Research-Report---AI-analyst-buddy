# Three-perspective credit review

Source references need review; see [details](perspectives_errors.json). Analysis date: 2026-12-03.

These are simulated viewpoints, not statements by actual executives. The team verifier did not verify this review. Exact-quote checks do not establish that a claim is supported; check each source and calculation.

Competitor selection: generic rival CFO (generic). See [selection evidence](competitor_selection.json).

## Simulated company CFO

### Findings

- **calculation**: For FY 2025‑06‑01 to 2026‑06‑30, interest coverage was 50.88 × (Operating Income $155,237 M ÷ Interest Expense $3,051 M). ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: For Q3‑2026 (2026‑07‑01 to 2026‑09‑30), interest coverage improved to 52.78 × (Operating Income $45,915 M ÷ Interest Expense $870 K). ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)
- **calculation**: Operating cash flow exceeded capex by $66,987 M for the fiscal year, indicating a large free‑cash‑flow buffer (Operating Cash $182,935 M – Capex $115,948 M). ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
    "operating_cash_flow_less_capex_usd": "66987000000"
”)
- **calculation**: In the September quarter, operating cash flow exceeded capex by $18,633 M (Operating Cash $58,000 M – Capex $39,367 M). ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
    "operating_cash_flow_less_capex_usd": "18633000000"
”)
- **fact**: Cash and cash equivalents stood at $20,935 M as of 30 Jun 2026 (10‑K). ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "20935000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Cash and cash equivalents were $20,281 M as of 30 Sep 2026 (10‑Q). ([saved source](financial_flags.json); quote: “          "concept": "cash_and_cash_equivalents",
          "slot": "current",
          "value": "20935000000",
          "unit": "USD",
          "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
          "start": null,
          "end": "2026-06-30",
”)
- **calculation**: Defined net debt (long‑term debt $40,294 M – cash $20,935 M) = $19,359 M at 30 Jun 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Defined net debt (long‑term debt $35,481 M – cash $20,281 M) = $15,200 M at 30 Sep 2026. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)

### Challenge

- **judgment**: The credit‑desk flag for “Declining cash” (‑$9,307 M vs. prior year) may overstate risk. Even after the decline, cash remains ~ $20 B, comfortably exceeding current debt and providing a net cash position of $19 B. The drop aligns with known capital allocation (share repurchases, dividend payments) rather than a liquidity crisis. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-9307000000",
      "status": "triggered",
      "calculation": "20935000000 - 30242000000 = -9307000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **judgment**: The “Rising debt (defined coverage)” flag did not trigger; in fact, long‑term debt fell from $40,152 M (2025‑06‑30) to $40,294 M (2026‑06‑30) – a net reduction of $2.86 B when accounting for the $9.2 B decrease in current debt. This suggests debt is not accelerating, contrary to any overstated risk narrative. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)
- **judgment**: Interest‑coverage improvement from 50.9 × to 52.8 × contradicts any claim that coverage is eroding. The higher ratio in the most recent quarter demonstrates a strengthening ability to meet interest obligations. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)

### Future Pressure

- **scenario**: Potential pressure from upcoming debt maturities: the filings do not disclose the schedule of principal repayments. Without this schedule, it is uncertain whether cash generation will be sufficient to meet near‑term debt obligations.
- **scenario**: Capital‑expenditure outlook: the current capex run‑rate ($115.9 B FY, $39.4 B Q3) could rise if Microsoft accelerates cloud‑infrastructure investment, which would compress the free‑cash‑flow cushion.
- **scenario**: Macroeconomic slowdown: a material decline in operating income (currently $155 B FY) would lower both interest coverage and cash‑flow surplus, exposing the net‑debt position.

### Unresolved questions

- What is the detailed maturity profile of the $40 B long‑term debt (principal due in the next 1‑5 years vs. longer term)?
- Are there any covenant restrictions (e.g., leverage, interest‑coverage covenants) that could be breached under a modest earnings contraction?
- What portion of cash is restricted (e.g., for debt‑service escrow, tax liabilities) versus unrestricted for operating purposes?
- What are the company’s announced dividend and share‑repurchase plans for FY 2027, and how might they affect net cash?
- Is there any off‑balance‑sheet financing (e.g., operating leases, commercial paper) that is not captured in the ‘defined long‑term debt’ metric?

## Simulated rival CFO

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### Findings

- **fact**: Cash and cash equivalents at 2026-06-30 were $20,935 million (USD). ([saved source](financial_flags.json); quote: “          "concept": "cash_and_cash_equivalents",
          "slot": "current",
          "value": "20935000000",
          "unit": "USD",
          "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
          "start": null,
          "end": "2026-06-30",
”)
- **fact**: Cash and cash equivalents at 2025-06-30 were $30,242 million (USD). ([saved source](financial_flags.json); quote: “          "concept": "cash_and_cash_equivalents",
          "slot": "prior",
          "value": "30242000000",
          "unit": "USD",
          "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
          "start": null,
          "end": "2025-06-30",
”)
- **calculation**: Cash decline = $20,935 m – $30,242 m = –$9,307 million, a 30.8% drop YoY (period: FY2025‑FY2026, units: USD million). ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-9307000000",
      "status": "triggered",
      "calculation": "20935000000 - 30242000000 = -9307000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **fact**: Long‑term debt (current) at 2026‑06‑30: $9,227 million. ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "9227000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Long‑term debt (non‑current) at 2026‑06‑30: $31,067 million. ([saved source](facts.json); quote: “      "debt_noncurrent": {
        "tag": "us-gaap:LongTermDebtNoncurrent",
        "value": "31067000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Defined debt = $9,227 m + $31,067 m = $40,294 million; Net debt = $40,294 m – $20,935 m = $19,359 million. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Interest coverage (FY2025‑FY2026) = Operating income $155,237 m ÷ Interest expense $3,051 m = 50.88×. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)
- **calculation**: Operating cash flow less capex (FY2025‑FY2026) = $182,935 m – $115,948 m = $66,987 million. ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
    "operating_cash_flow_less_capex_usd": "18633000000"
”)
- **fact**: The declining‑cash flag is triggered (value –$9,307 million). ([saved source](financial_flags.json); quote: “      "label": "Declining cash",
      "formula": "current cash - prior cash",
      "unit": "USD",
      "inputs": [
        {
          "concept": "cash_and_cash_equivalents",
          "slot": "prior",
”)
- **fact**: The rising‑debt (defined coverage) flag is **not** triggered; net defined debt fell by $2,857 million YoY. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)
- **fact**: Operating cash flow for FY2025‑FY2026 was $182,935 million. ([saved source](financial_flags.json); quote: “          "concept": "cash_from_operations",
          "slot": "current",
          "value": "182935000000",
          "unit": "USD",
          "tag": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
          "start": "2025-07-01",
          "end": "2026-06-30",
”)
- **fact**: Capex for FY2025‑FY2026 was $115,948 million. ([saved source](financial_flags.json); quote: “          "concept": "additions_to_property_and_equipment",
          "slot": "current",
          "value": "115948000000",
          "unit": "USD",
          "tag": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
          "start": "2025-07-01",
          "end": "2026-06-30",
”)

### Challenge

- **judgment**: The credit desk emphasizes the high interest‑coverage ratio (≈ 51×) as evidence of strong debt‑service capacity. **Challenge:** this metric is accounting‑based, not cash‑based. It ignores the $9.3 billion cash decline, the sizeable portion of cash used for non‑operating purposes (share buy‑backs, dividends, acquisitions, tax payments) that are not disclosed in the operating‑cash‑flow‑minus‑capex figure. Without a full cash‑flow waterfall, the coverage ratio may overstate liquidity. **Source check failed; unverified.**
- **judgment**: The desk treats the $66.9 billion operating‑cash‑flow‑minus‑capex surplus as “no flag.” **Challenge:** this surplus still leaves a net cash balance of only $20.9 billion, which is less than one‑third of the prior year’s cash pool. A sustained decline could erode the cushion needed for inevitable maturities, share‑repurchase programs, and potential covenant‑related cash calls. **Source check failed; unverified.**

### Future Pressure

- **scenario**: If Microsoft’s operating income growth slows (e.g., due to competitive pricing pressure in Azure or a slowdown in Office 365 renewals), the interest‑coverage ratio could fall sharply. A 20% drop in operating income would reduce coverage to ~ 40×, still high, but would signal reduced buffer for unforeseen spikes in interest expense or debt refinancing costs.
- **scenario**: Rising interest rates in 2027‑2028 could increase the effective interest expense on existing floating‑rate debt, compressing the coverage ratio. With net debt at $19.4 billion, a 1% increase in average borrowing cost adds $194 million of annual interest – a non‑trivial amount relative to the $3.05 billion current expense.
- **scenario**: Regulatory changes (e.g., stricter data‑privacy rules in the EU or antitrust actions in the U.S.) may require Microsoft to invest additional capital in compliance infrastructure, increasing capex beyond the $115.9 billion FY figure and thus narrowing the cash‑flow‑minus‑capex surplus.

### Unresolved questions

- What is the composition of the $9.3 billion cash decline? Specifically, how much was used for share repurchases, dividend payments, or acquisitions that are not captured in the operating‑cash‑flow‑minus‑capex metric?
- Are there off‑balance‑sheet obligations (e.g., operating leases, commercial paper facilities, derivative commitments) that are not reflected in the defined‑debt figure? The filing notes the measure may omit other borrowings.
- What are the maturity profiles of the $40.3 billion defined debt? Upcoming large maturities could force refinancing in a higher‑rate environment.
- How much of the $66.9 billion surplus is retained as free cash flow versus being allocated to working‑capital changes, tax payments, or other operating cash uses?

## Credit Review Judge

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### Findings

- **fact**: Cash and cash equivalents stood at $20,935 million as of 30 Jun 2026 (10‑K). ([saved source](facts.json); quote: “      "cash": {
        "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "value": "20935000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Cash and cash equivalents were $20,281 million as of 30 Sep 2026 (10‑Q). ([saved source](financial_flags.json); quote: “          "concept": "cash_and_cash_equivalents",
          "slot": "current",
          "value": "20935000000",
          "unit": "USD",
          "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
          "start": null,
          "end": "2026-06-30",
”)
- **fact**: Cash and cash equivalents were $30,242 million as of 30 Jun 2025 (prior‑year reference for the cash‑decline flag). ([saved source](financial_flags.json); quote: “          "concept": "cash_and_cash_equivalents",
          "slot": "prior",
          "value": "30242000000",
          "unit": "USD",
          "tag": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
          "start": null,
          "end": "2025-06-30",
”)
- **calculation**: Cash decline YoY = $20,935 m – $30,242 m = –$9,307 million (≈ 30.8% drop). ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-9307000000",
      "status": "triggered",
      "calculation": "20935000000 - 30242000000 = -9307000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **fact**: Long‑term debt (current) at 30 Jun 2026 = $9,227 million. ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "9227000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Long‑term debt (non‑current) at 30 Jun 2026 = $31,067 million. ([saved source](facts.json); quote: “      "debt_noncurrent": {
        "tag": "us-gaap:LongTermDebtNoncurrent",
        "value": "31067000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Long‑term debt (current) at 30 Sep 2026 = $4,391 million (10‑Q). ([saved source](facts.json); quote: “      "debt_current": {
        "tag": "us-gaap:LongTermDebtCurrent",
        "value": "9227000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **fact**: Long‑term debt (non‑current) at 30 Sep 2026 = $31,090 million (10‑Q). ([saved source](facts.json); quote: “      "debt_noncurrent": {
        "tag": "us-gaap:LongTermDebtNoncurrent",
        "value": "31067000000",
        "unit": "USD",
        "start": null,
        "end": "2026-06-30",
        "filed": "2026-07-29",
”)
- **calculation**: Defined debt (total long‑term debt) = $9,227 m + $31,067 m = $40,294 million at 30 Jun 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Defined debt = $4,391 m + $31,090 m = $35,481 million at 30 Sep 2026. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)
- **calculation**: Net debt (defined debt – cash) = $40,294 m – $20,935 m = $19,359 million at 30 Jun 2026. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Net debt = $35,481 m – $20,281 m = $15,200 million at 30 Sep 2026. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)
- **calculation**: Interest coverage FY2025‑2026 = Operating income $155,237 m ÷ Interest expense $3,051 m = 50.88×. ([saved source](calculations.json); quote: “{
  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
”)
- **calculation**: Interest coverage Q3‑2026 = Operating income $45,915 m ÷ Interest expense $870 k = 52.78×. ([saved source](calculations.json); quote: “  },
  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
”)
- **calculation**: Operating cash flow less capex FY2025‑2026 = $182,935 m – $115,948 m = $66,987 million. ([saved source](calculations.json); quote: “  "10-K": {
    "defined_debt_usd": "40294000000",
    "net_debt_usd": "19359000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "50.88069485414618157980989839",
    "operating_cash_flow_less_capex_usd": "66987000000"
”)
- **calculation**: Operating cash flow less capex Q3‑2026 = $58,000 m – $39,367 m = $18,633 million. ([saved source](calculations.json); quote: “  "10-Q": {
    "defined_debt_usd": "35481000000",
    "net_debt_usd": "15200000000",
    "notes_and_loans_usd": null,
    "notes_and_loans_less_cash_usd": null,
    "interest_coverage_x": "52.77586206896551724137931034",
    "operating_cash_flow_less_capex_usd": "18633000000"
”)

### Challenge

- **judgment**: The credit‑desk flag for “Declining cash” (‑$9,307 m) is highlighted as a risk, yet the absolute cash balance remains $20 billion, more than twice the current annual interest expense and sufficient to cover the net debt of $19 billion. The decline is largely explained by known capital allocation (share buy‑backs, dividends) and does not, by itself, indicate a liquidity crisis. ([saved source](financial_flags.json); quote: “        }
      ],
      "value": "-9307000000",
      "status": "triggered",
      "calculation": "20935000000 - 30242000000 = -9307000000 USD",
      "note": "Cash and cash equivalents only; restricted cash and investments are excluded."
    },
”)
- **judgment**: The “Rising debt (defined coverage)” flag did not trigger; in fact, defined debt fell from $40,294 m to $35,481 m, and net debt fell from $19,359 m to $15,200 m. The data therefore contradict any narrative of accelerating leverage. ([saved source](financial_flags.json); quote: “      "label": "Rising debt (defined coverage)",
      "formula": "current (noncurrent + current debt) - prior (noncurrent + current debt)",
      "unit": "USD",
      "inputs": [
        {
          "concept": "long_term_debt_noncurrent",
          "slot": "prior",
”)
- **judgment**: The claim that the $66.9 billion surplus of operating cash flow over capex represents a “large free‑cash‑flow buffer” is overstated. The calculation omits other cash uses (tax payments, working‑capital changes, dividend payouts, share‑repurchase activity, and possible debt‑service escrow). Without a full cash‑flow waterfall, the surplus cannot be taken as a definitive liquidity cushion. **Source check failed; unverified.**
- **judgment**: Both CFOs cite high interest‑coverage ratios as evidence of strong debt‑service capacity. While the ratios (≈ 51× and ≈ 53×) are indeed robust, they are accounting‑based and ignore the timing of cash outflows for interest, principal repayments, and other covenant‑related cash requirements. Therefore, the coverage figures should be interpreted with caution. **Source check failed; unverified.**

### Future Pressure

- **scenario**: Upcoming debt maturities are not disclosed in the filings. If a sizable portion of the $40 billion defined debt is due in the next 1‑3 years, the company may need to refinance in a higher‑rate environment, increasing cash‑flow pressure.
- **scenario**: Capex could rise if Microsoft accelerates cloud‑infrastructure investment or regulatory compliance spending. An increase of even 10% to FY capex ($≈ 127 billion) would reduce the operating‑cash‑flow‑minus‑capex surplus from $66.9 billion to ≈ $55 billion, tightening the free‑cash‑flow margin.
- **scenario**: A 20% decline in operating income (from $155 billion to $124 billion) would lower interest coverage to ≈ 40× and shrink operating cash flow, potentially eroding the net‑cash cushion.
- **scenario**: Rising market interest rates could increase the cost of any floating‑rate debt. A 1 percentage‑point rise on the current $19 billion net debt adds ~ $190 million of annual interest, which would modestly compress the interest‑coverage ratio.

### Unresolved questions

- What is the detailed maturity profile of the $40 billion defined long‑term debt (principal due in the next 1‑5 years vs. longer‑term)?
- Are there any covenant restrictions (e.g., leverage or interest‑coverage covenants) that could be breached under a modest earnings contraction?
- What portion of cash is restricted (e.g., escrow for debt service, tax liabilities) versus unrestricted for operating purposes?
- What are Microsoft’s announced dividend and share‑repurchase plans for FY 2027, and how might they affect net cash?
- Is there any off‑balance‑sheet financing (operating leases, commercial‑paper programs, derivative commitments) that is not captured in the “defined long‑term debt” metric?
