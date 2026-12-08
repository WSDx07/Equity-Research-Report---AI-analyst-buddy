# Three perspectives on credit risk

**Macy's, Inc. (M)**  |  Analysis date: 2026-12-08

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** generic rival CFO. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Operating income of $1,030 million for the fiscal year ended 2026‑01‑31. [Source E004](facts.json)

### What supports this view

- Interest expense of $139 million for the same period. [Source E011](facts.json)
- Interest‑coverage ratio = Operating income ÷ Interest expense = $1,030 m ÷ $139 m = **7.41×** (higher than 3× is typically considered comfortable). **Source check failed; unverified.** dollar amount $1,030m is not present in the cited passage; dollar amount $139m is not present in the cited passage. [Source E020](calculations.json)
- Cash provided by operating activities of $1,430 million for FY 2026. [Source E005](facts.json)
- Capital expenditures (payments to acquire PP&E) of $373 million for FY 2026. [Source E006](facts.json)
- Operating cash‑flow‑after‑capex = $1,430 m – $373 m = **$1,057 million** (positive surplus). **Source check failed; unverified.** dollar amount $1,430m is not present in the cited passage; dollar amount $373m is not present in the cited passage. [Source E021](calculations.json)

### What this view questions

- Cash balance fell from $1,306 million (2025‑02‑01) to $1,246 million (2026‑01‑31), a decline of **$60 million**. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E034](financial_flags.json)
- Cash balance further fell to $1,220 million by 2026‑10‑31, another **$26 million** drop. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E041](financial_flags.json)
- Defined debt components are missing, so the size of total debt and debt‑service schedule cannot be confirmed. **Unverifiable.** [Source E035](financial_flags.json)

### What could change

- If defined debt remains large or grows while cash continues to erode, net‑debt could turn positive, raising refinancing risk. **Scenario.** [Source E035](financial_flags.json)
- Zero debt‑issuance proceeds and zero repayments in Q3‑2026 mean the company relied on existing cash; without new financing, any unexpected cash need (e.g., covenant breach) could strain liquidity. **Scenario.** [Source E018](facts.json)

### What we still need to know

- What is the total amount of long‑term debt (including current portion) and its maturities? The filing does not disclose a complete debt schedule (see missing values in E035).
- What liquidity facilities (revolving credit, commercial paper) are available, and what are their covenant limits? No evidence in the supplied filings.
- How much restricted cash or marketable securities are held that are not captured by the cash‑and‑cash‑equivalents flag (E029‑E033)?
- takeaway: The evidence shows Macy’s generated a strong operating cash surplus ($1.06 bn) and a comfortable interest‑coverage ratio (7.4×), but cash has been slipping and the size of its debt remains unclear, leaving liquidity risk a key uncertainty for investors.

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Cash balance has slipped from $1.246 bn at FY 2026‑01‑31 to $1.220 bn at 2026‑10‑31, a $26 m decline that triggered the “declining cash since the last 10‑K” flag. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E041](financial_flags.json)

### What supports this view

- Operating income collapsed in the most recent quarter to $30 m (2026‑08‑02 to 2026‑10‑31) versus $1.030 bn for the prior fiscal year, indicating a severe earnings slowdown. **Source check failed; unverified.** dollar amount $1.030bn is not present in the cited passage. [Source E013](facts.json)
- Net debt likely increased because debt repayments ($844 m) far exceeded debt proceeds ($500 m) during FY 2025‑02‑02 to 2026‑01‑31, creating a $344 m net debt addition. **Source check failed; unverified.** dollar amount $344m is not present in the cited passage. [Source E010](facts.json) · [Source E009](facts.json)
- Off‑price competitors (e.g., TJ Maxx, Ross) are gaining market share, while Macy’s is closing stores (14 planned closures) and expanding its Backstage off‑price concept, which could erode full‑line margins and brand strength. **Scenario.** [Source E042](financial_flags.json)

### What this view questions

- The claim that interest coverage remains healthy (7.4×) is questionable because the calculation uses accounting operating income, not cash‑based earnings, and we lack the defined debt balance needed to assess true coverage. [Source E004](facts.json)
- The assertion that operating cash flow comfortably exceeds capital spending ignores the large negative financing cash flow ($-852 m FY, $-229 m Q3), which reduces overall liquidity and may limit debt‑service capacity. [Source E008](facts.json) · [Source E017](facts.json)

### What could change

- Higher Treasury yields (5 % ten‑year) and a BBB spread of 1.21 % raise borrowing costs, increasing the burden of any new or refinanced debt. **Scenario.** [Source E044](agency_source.txt)
- Intensifying off‑price competition could force Macy’s to discount further or accelerate store closures, squeezing margins and cash flow needed for debt repayment. **Scenario.** [Source E042](financial_flags.json)

### What we still need to know

- What is the total defined long‑term debt balance (both current and non‑current) as of 2026‑01‑31 and 2026‑10‑31?
- When are the next significant debt maturities and what covenants could be at risk given the cash decline?
- How much of the reported cash ($1.220 bn) is restricted or earmarked for non‑debt purposes?
- kind

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Macy’s generated $1.03 billion of operating income for the fiscal year ending 31 Jan 2026. [Source E004](facts.json)

### What supports this view

- Interest expense for that year was $139 million. [Source E011](facts.json)
- Interest‑coverage ratio = Operating income ÷ Interest expense = **7.41×**. [Source E020](calculations.json)
- Operating cash‑flow‑after‑capex = $1,430 m – $373 m = **$1.057 billion** surplus. **Source check failed; unverified.** dollar amount $1.057billion is not present in the cited passage. [Source E005](facts.json) · [Source E006](facts.json)
- Cash declined by $60 million between 1 Feb 2025 and 31 Jan 2026. [Source E034](financial_flags.json)
- Cash fell another $26 million between 31 Jan 2026 and 31 Oct 2026. [Source E041](financial_flags.json)
- Quarterly operating income collapsed to $30 million in the most recent quarter. [Source E013](facts.json)
- Net debt‑related cash outflow = $844 m – $500 m = **$344 million** increase in debt balance (cash basis). **Source check failed; unverified.** dollar amount $344million is not present in the cited passage. [Source E010](facts.json) · [Source E009](facts.json)
- Financing activities used $852 million of cash in FY 2026, indicating substantial cash outflows for debt‑related activity. [Source E008](facts.json)

### What this view questions

- The CFO’s claim that a 7.4× interest‑coverage ratio proves ample debt‑service capacity is limited because the ratio uses accounting operating income, not cash‑based earnings, and we lack a defined‑debt figure to translate the coverage into a dollar amount of interest that can actually be paid. [Source E004](facts.json) · [Source E011](facts.json)
- The CFO’s focus on operating cash flow exceeding capex overlooks the large negative financing cash flow, which reduces overall liquidity and therefore weakens the argument that cash‑flow alone guarantees the ability to meet debt obligations. [Source E008](facts.json) · [Source E017](facts.json)

### What could change

- Higher Treasury yields (≈5 % ten‑year) combined with the BBB spread lift borrowing costs, meaning any new or refinanced debt will carry a larger interest expense and could strain cash resources. **Scenario.** [Source E044](agency_source.txt)
- Intensifying off‑price competition may force Macy’s to discount further or accelerate store closures, reducing margins and the cash needed for debt repayment. **Scenario.** [Source E042](financial_flags.json)

### What we still need to know

- What is the total amount of long‑term debt (current + non‑current) as of 2026‑01‑31 and 2026‑10‑31? The filings do not disclose a complete debt schedule (see missing values in E035/E042).
- When do the next significant debt maturities occur, and what covenant thresholds could be breached given the declining cash balances?
- How much of the reported cash ($1.220 bn at 2026‑10‑31) is restricted or earmarked for non‑debt purposes, which is not captured by the cash‑and‑cash‑equivalents flag (E029‑E033)?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
