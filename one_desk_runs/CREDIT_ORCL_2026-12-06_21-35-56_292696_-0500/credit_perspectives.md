# Three perspectives on credit risk

**ORACLE CORP (ORCL)**  |  Analysis date: 2026-12-06

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** GOOGL. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

### In plain English

Oracle holds a sizable cash buffer that covers all current notes and a large share of its long‑term borrowings, but ongoing negative free cash flow means it must keep raising capital to sustain its investment pace. [Source E013](facts.json)

### What supports this view

- Cash balance of $36.369 bn (2026‑08‑31) provides a strong liquidity cushion relative to short‑term obligations. [Source E013](facts.json)
- Interest‑coverage ratio of 4.71× demonstrates that operating earnings comfortably exceed interest costs. [Source E025](calculations.json)
- Financing cash inflows of $13.111 bn in the most recent quarter show the company can tap markets for liquidity. [Source E020](facts.json)
- Notes‑and‑loans‑less‑cash of $88.968 bn indicates net‑debt is still substantial despite cash holdings. [Source E025](calculations.json)

### What this view questions

- Cash on hand was $36.369 bn at 2026‑08‑31, which exceeds current notes payable of $7.625 bn and offsets a large portion of total notes and loans ($125.337 bn) to leave notes‑and‑loans‑less‑cash of $88.968 bn (see calculations). [Source E013](facts.json) · [Source E015](facts.json) · [Source E016](facts.json) · [Source E025](calculations.json)
- Operating income of $6.728 bn for the quarter 2026‑06‑01 to 2026‑08‑31 covered interest expense of $1.428 bn, yielding an interest‑coverage ratio of 4.71× (see calculations). [Source E014](facts.json) · [Source E022](facts.json) · [Source E025](calculations.json)
- Operating cash flow for the quarter was $23.103 bn, but capital expenditures were $28.499 bn, generating negative free cash flow of $‑5.396 bn (financial‑flags trigger). [Source E017](facts.json) · [Source E018](facts.json) · [Source E031](financial_flags.json)
- Financing cash flow for the quarter was positive $13.111 bn, indicating the company raised net cash through financing activities during the period. [Source E020](facts.json)

### What could change

- If the negative free‑cash‑flow trend persists, Oracle will need to rely on additional financing (debt or equity) to fund capital spending, increasing leverage. **Scenario.** [Source E031](financial_flags.json)
- Upcoming senior‑note maturities through 2046 (issued in 2026) could become more expensive to refinance if Treasury yields stay elevated, pressuring cash‑flow coverage. **Scenario.**

### What we still need to know

- When are the next principal repayments for the 2026 senior‑note issuances, and what amounts are due each year?
- What specific projects or investments are driving the $28.5 bn capital‑expenditure outflow, and can they be scaled back?
- How does Oracle intend to allocate the proceeds from its February 2026 $10 bn preferred‑stock offering and $20 bn ATM equity program?

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Oracle’s cash balance of $36.4 bn (2026‑08‑31) gives a sizeable cushion, yet persistent negative free‑cash‑flow (‑$5.4 bn in the latest quarter) and a large debt base mean the cushion is financing‑driven and could erode if operating cash does not improve. **Source check failed; unverified.** dollar amount $5.4bn is not present in the cited passage. [Source E013](facts.json) · [Source E031](financial_flags.json)

### What supports this view

- Cash grew from $10.8 bn on 2025‑05‑31 (E033) to $31.3 bn on 2026‑05‑31 (E035) – an increase of $20.5 bn (calculated as 31.289 bn − 10.786 bn). **Source check failed; unverified.** dollar amount $20.5bn is not present in the cited passage. [Source E035](financial_flags.json) · [Source E033](financial_flags.json)
- Cash rose further to $36.4 bn by 2026‑08‑31 (E013), a $5.1 bn increase from the 2026‑05‑31 balance (E035). **Source check failed; unverified.** dollar amount $5.1bn is not present in the cited passage. [Source E013](facts.json) · [Source E035](financial_flags.json)
- Notes payable and long‑term notes total $129.5 bn on 2026‑05‑31 (current $7.199 bn + non‑current $122.342 bn) and fell to $125.3 bn on 2026‑08‑31 (current $7.625 bn + non‑current $117.712 bn), a reduction of $4.2 bn. **Source check failed; unverified.** dollar amount $129.5bn is not present in the cited passage; dollar amount $125.3bn is not present in the cited passage; dollar amount $4.2bn is not present in the cited passage. [Source E005](facts.json) · [Source E006](facts.json) · [Source E015](facts.json) · [Source E016](facts.json)
- Operating cash flow exceeded capex by $‑23.7 bn for the year to 2026‑05‑31 (31.977 bn − 55.663 bn) and by $‑5.4 bn for the quarter to 2026‑08‑31 (23.103 bn − 28.499 bn), indicating negative free‑cash‑flow in both periods. [Source E007](facts.json) · [Source E008](facts.json) · [Source E017](facts.json) · [Source E018](facts.json)
- Interest‑coverage ratios remained above 4× (4.48× YTD, 4.71× Q) showing operating income comfortably exceeds interest expense, though the metric reflects accounting income, not cash. [Source E023](calculations.json) · [Source E025](calculations.json)

### What this view questions

- The cash increase reported (E035, E013) is not broken down by source; the filing does not disclose how much came from operations versus financing, so the cash cushion may rely heavily on external funding. **Unverifiable.** [Source E031](financial_flags.json) · [Source E007](facts.json) · [Source E008](facts.json)
- Only notes payable and long‑term notes are detailed (E005‑E016). Other obligations such as lease liabilities or revolving credit facilities are not captured, meaning the net‑debt figure could be understated. **Unverifiable.** [Source E038](financial_flags.json)

### What could change

- Principal repayments of $4.2 bn in the latest quarter (E021) against ongoing negative free‑cash‑flow could tighten liquidity if operating cash generation does not improve. **Scenario.** [Source E021](facts.json) · [Source E011](facts.json)
- Alphabet’s recent senior‑note issuances at very low coupons (as low as 2.375 % for 2028 notes – E179) illustrate its ability to borrow cheaply, potentially pressuring Oracle, whose recent senior notes carry coupons around 7‑9 % (mentioned in 8‑K filings but not captured in the evidence set). **Scenario.** [Source E179](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E180](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E181](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E182](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E183](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E184](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E185](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E186](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E187](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E188](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E189](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E190](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E191](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E192](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E193](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E194](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E195](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E196](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E197](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E198](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E199](competitor/10Q_2026-10-29_0001652044-26-000084.txt) · [Source E200](competitor/10Q_2026-10-29_0001652044-26-000084.txt)

### What we still need to know

- What is the total amount of Oracle’s debt beyond the disclosed notes payable and long‑term notes (e.g., lease liabilities, revolving credit facilities)?
- How does Oracle plan to allocate the $10 bn proceeds from the 6.50 % mandatory convertible preferred‑stock offering – for capex, debt repayment, acquisitions, or other purposes?
- When do the highest‑coupon senior notes (7.00 %‑8.65 %) mature, and what cash‑flow coverage is forecasted for those dates under plausible revenue‑growth scenarios?

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Oracle holds a $36.4 bn cash buffer that comfortably meets short‑term debt, but a $5.4 bn quarterly free‑cash‑flow deficit and $89 bn net‑debt mean it still depends on market financing to stay liquid. **Source check failed; unverified.** dollar amount $5.4bn is not present in the cited passage; dollar amount $89bn is not present in the cited passage. [Source E013](facts.json)

### What supports this view

- Cash of $36.369 bn as of 31 Aug 2026 (E013) exceeds current notes payable of $7.625 bn (E015) and covers about 29 % of total notes and loans ($125.337 bn, derived from E015+E016). **Source check failed; unverified.** dollar amount $125.337bn is not present in the cited passage. [Source E013](facts.json) · [Source E015](facts.json) · [Source E016](facts.json)
- Operating income of $6.728 bn (E014) divided by interest expense of $1.428 bn (E022) gives an interest‑coverage ratio of 4.71× (calculation: 6,728 / 1,428 = 4.71). [Source E014](facts.json) · [Source E022](facts.json) · [Source E025](calculations.json)
- Operating cash flow of $23.103 bn (E017) was lower than capex of $28.499 bn (E018), producing negative free‑cash‑flow of $‑5.396 bn (calculation: 23,103 ‑ 28,499 = ‑5,396). [Source E017](facts.json) · [Source E018](facts.json) · [Source E025](calculations.json)
- Net‑debt (notes and loans less cash) equals $125.337 bn ‑ $36.369 bn = $88.968 bn (calculation: 125,337 ‑ 36,369 = 88,968). [Source E025](calculations.json) · [Source E013](facts.json) · [Source E015](facts.json) · [Source E016](facts.json)

### What this view questions

- The $25.6 bn cash increase from $10.786 bn (2025‑05‑31, E033) to $36.369 bn (2026‑08‑31, E013) is not broken down; the filings do not disclose how much came from operating cash versus financing activities, so the source of the cushion is unclear. **Unverifiable.** **Source check failed; unverified.** dollar amount $25.6bn is not present in the cited passage. [Source E033](financial_flags.json) · [Source E013](facts.json)
- Only notes payable and long‑term notes are detailed (E005‑E016). Other liabilities such as lease obligations or revolving credit facilities are absent, meaning the net‑debt figure could be understated. **Unverifiable.** [Source E038](financial_flags.json)

### What could change

- If the negative free‑cash‑flow trend continues (‑$5.4 bn in the latest quarter, flagged in E031), Oracle will need to raise additional financing, increasing leverage and refinancing risk. **Scenario.** [Source E031](financial_flags.json) · [Source E025](calculations.json)
- Senior‑note maturities extending to 2046 (issued in 2026) could become more expensive to refinance if Treasury yields stay elevated; the exact schedule and coupon mix are not captured in the available evidence. **Scenario.**

### What we still need to know

- What is the total amount of Oracle’s other liabilities (lease obligations, revolving credit facilities, etc.) that are not captured in the notes‑payable schedule?
- How does Oracle intend to allocate the $10 bn proceeds from the February 2026 6.50 % mandatory convertible preferred‑stock offering and the $20 bn ATM equity program?
- When do the highest‑coupon senior notes (7.00 %‑8.65 %) mature, and what cash‑flow coverage is expected for those dates under plausible revenue‑growth scenarios?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
