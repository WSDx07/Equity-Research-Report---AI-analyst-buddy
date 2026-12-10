# Three perspectives on credit risk

**Macy's, Inc. (M)**  |  Analysis date: 2026-12-09

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** generic rival CFO. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Macy’s generates ample operating cash‑flow surplus (> $1 bn annually) that more than offsets its modest cash‑balance decline, indicating it currently has sufficient liquidity to meet near‑term obligations, though future cash needs must be watched. [Source E028](financial_flags.json) · [Source E041](financial_flags.json)

### What supports this view

- Operating income of $1,030 million covered interest expense of $139 million for the fiscal year ended 2026‑01‑31, giving an interest‑coverage ratio of 7.41×. [Source E020](calculations.json) · [Source E004](facts.json) · [Source E011](facts.json)
- Operating cash flow of $1,430 million exceeded capital expenditures of $373 million in the same year, leaving a cash‑flow surplus of $1,057 million. [Source E028](financial_flags.json) · [Source E005](facts.json) · [Source E006](facts.json)
- Quarter‑to‑date (2026‑02‑01 to 2026‑10‑31) operating cash flow of $586 million beat capex of $260 million, providing a $326 million surplus. [Source E022](calculations.json) · [Source E014](facts.json) · [Source E015](facts.json)
- Cash balances were $1,246 million at 2026‑01‑31 and $1,220 million at 2026‑10‑31, a decline of $26 million over the nine‑month period, but still a sizable liquidity cushion. [Source E003](facts.json) · [Source E012](facts.json) · [Source E041](financial_flags.json)

### What this view questions

- The “declining cash” flag may exaggerate risk because the annual cash‑flow surplus of $1,057 million and the quarterly surplus of $326 million comfortably offset the modest $26 million drop in cash balances, leaving ample liquidity. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E034](financial_flags.json) · [Source E028](financial_flags.json) · [Source E022](calculations.json) · [Source E041](financial_flags.json)
- Any claim that Macy’s defined debt is rising is unsupported; the filing does not provide prior‑period long‑term debt values, so the “rising debt” flag lacks evidence. [Source E035](financial_flags.json)

### What could change

- Financing cash flow was negative $‑229 million in the most recent quarter with zero debt‑issuance proceeds, meaning the company must rely on operating cash‑flow surplus or existing cash reserves to fund financing activities. **Scenario.** [Source E017](facts.json) · [Source E018](facts.json)
- If market interest rates rise further, interest expense could increase above the $139 million reported, reducing the 7.41× interest‑coverage margin and tightening the ability to meet debt‑service costs. **Scenario.** [Source E011](facts.json)

### What we still need to know

- What is the total defined debt (principal) outstanding as of 2026‑10‑31, given the missing long‑term debt components in the filed data?
- When are the principal amounts of Macy’s existing debt scheduled to mature, and what portion is due in 2027‑2028?
- What is the amount of cash that Macy’s expects to allocate to its “Bold New Chapter” luxury‑store upgrade program during fiscal 2027?

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Cash balances fell $60 m from $1.306 bn (2025‑02‑01) to $1.246 bn (2026‑01‑31), and a further $26 m to $1.220 bn (2026‑10‑31). **Source check failed; unverified.** dollar amount $26m is not present in the cited passage; dollar amount $1.220bn is not present in the cited passage; a cash-change calculation does not by itself establish the cash balance or buffer. [Source E034](financial_flags.json)

### What supports this view

- Net debt increased by $344 m in FY 2026 (debt repayments $844 m minus proceeds $500 m). **Source check failed; unverified.** dollar amount $344m is not present in the cited passage. [Source E009](facts.json) · [Source E010](facts.json)
- Operating income dropped sharply to $30 m in the quarter ending 2026‑10‑31, eroding the cushion behind the 7.4× interest‑coverage ratio reported for the prior year. [Source E013](facts.json)
- Macy’s “Bold New Chapter” luxury turnaround faces sector‑wide headwinds, as peer Dillard’s modest sales growth shows limited room for expansion in a shrinking department‑store market. [Source E021](calculations.json)
- The company’s financing cash flow was –$852 m in FY 2026, indicating substantial outflows (e.g., debt repayments) that offset operating cash flow surplus. [Source E008](facts.json)
- Debt issuance was zero in the latest quarter, suggesting no new financing to replenish cash or refinance existing obligations. [Source E018](facts.json)

### What this view questions

- The headline operating cash‑flow‑minus‑capex of $1.057 bn (2025‑02‑02 to 2026‑01‑31) suggests ample liquidity, but cash balances have fallen $60 m year‑over‑year and $26 m since the last 10‑K, indicating the excess cash flow is being consumed elsewhere (e.g., debt repayments, dividends, working‑capital outflows). **Source check failed; unverified.** dollar amount $60m is not present in the cited passage; dollar amount $26m is not present in the cited passage; a cash-change calculation does not by itself establish the cash balance or buffer. [Source E028](financial_flags.json)
- An interest‑coverage ratio of 7.41× (operating income $1.030 bn ÷ interest expense $139 m) looks comfortable, yet quarterly operating income plummeted to $30 m in the latest 10‑Q, which would reduce coverage dramatically if the trend continues. **Source check failed; unverified.** dollar amount $1.030bn is not present in the cited passage; dollar amount $139m is not present in the cited passage; dollar amount $30m is not present in the cited passage. [Source E020](calculations.json)

### What could change

- Refinancing risk: Macy’s will need to roll over a portion of its debt in 2027; higher Treasury yields (10‑yr 5.01 %) and a BBB spread of 1.2 pp could increase borrowing costs, squeezing cash flow. **Scenario.** [Source E021](calculations.json)
- Consumer‑price pressure: CPI remains elevated (337.5 index) and core inflation is sticky, which may curb discretionary spending and limit the upside from the luxury‑pivot strategy. **Scenario.** [Source E021](calculations.json)

### What we still need to know

- What is the current total defined debt balance (including current and non‑current portions) as of 2026‑10‑31?
- How much restricted cash and short‑term investments are offsetting the declining cash‑and‑cash‑equivalents figure?
- What are the specific maturities and covenant terms of the debt that will need refinancing in 2027?

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Macy’s generates a large operating‑cash‑flow surplus (>$1 bn annually) that more than covers its modest cash‑balance decline, indicating it presently has enough liquidity for near‑term obligations, but future cash needs remain uncertain. [Source E028](financial_flags.json)

### What supports this view

- Operating income of $1,030 million covered interest expense of $139 million for the fiscal year ended 2026‑01‑31, giving an interest‑coverage ratio of 7.41×. [Source E020](calculations.json) · [Source E004](facts.json) · [Source E011](facts.json)
- Operating cash flow of $1,430 million exceeded capital expenditures of $373 million in the same year, leaving an operating‑cash‑flow surplus of $1,057 million. [Source E028](financial_flags.json) · [Source E005](facts.json) · [Source E006](facts.json)
- Quarter‑to‑date (2026‑02‑01 to 2026‑10‑31) operating cash flow of $586 million beat capex of $260 million, providing a $326 million surplus. [Source E022](calculations.json) · [Source E014](facts.json) · [Source E015](facts.json)
- Cash balances were $1,246 million at 2026‑01‑31 and $1,220 million at 2026‑10‑31, a decline of $26 million over the nine‑month period, but still a sizable liquidity cushion. [Source E003](facts.json) · [Source E012](facts.json) · [Source E041](financial_flags.json)

### What this view questions

- The claim that the cash‑flow surplus fully offsets the falling cash balance is overstated; financing cash flow was negative $‑852 million in FY 2026 and debt repayments ($844 million) far exceeded debt‑issuance proceeds ($500 million), draining cash despite the operating surplus. [Source E028](financial_flags.json) · [Source E008](facts.json) · [Source E009](facts.json) · [Source E010](facts.json)
- The rival CFO’s statement that “net debt increased by $344 m” is not supported – the filing provides debt proceeds of $500 m and repayments of $844 m, which would lower debt, and no prior‑period debt balance is available to compute a net‑debt change. **Source check failed; unverified.** dollar amount $344m is not present in the cited passage; dollar amount $500m is not present in the cited passage; dollar amount $844m is not present in the cited passage. [Source E035](financial_flags.json)

### What could change

- Financing cash flow was negative $‑229 million in the most recent quarter with zero debt‑issuance proceeds, meaning the company must rely on operating‑cash‑flow surplus or existing cash reserves to meet financing needs. **Scenario.** [Source E017](facts.json) · [Source E018](facts.json)
- Operating income fell sharply to $30 million in the quarter ending 2026‑10‑31, which would collapse the 7.41× interest‑coverage ratio if the trend continues, raising the risk of meeting debt‑service obligations. **Scenario.** [Source E013](facts.json) · [Source E041](financial_flags.json)

### What we still need to know

- What is the total defined debt (principal) outstanding as of 2026‑10‑31, given the missing long‑term debt components in the filed data?
- When are the principal amounts of Macy’s existing debt scheduled to mature, and what portion is due in 2027‑2028?
- What is the amount of cash that Macy’s expects to allocate to its “Bold New Chapter” luxury‑store upgrade program during fiscal 2027?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
