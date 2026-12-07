# Three perspectives on credit risk

**ORACLE CORP (ORCL)**  |  Analysis date: 2026-12-06

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** GOOGL. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Cash balances rose from $31.289 bn at 2026‑05‑31 to $36.369 bn at 2026‑08‑31, a $5.08 bn increase, giving the company a large liquidity cushion. [Source E003](facts.json) · [Source E013](facts.json) · [Source E044](financial_flags.json)

### What supports this view

- Total notes payable (current + non‑current) fell from $129.541 bn to $125.337 bn, a $4.204 bn reduction, reflecting debt repayments of $4.202 bn in the quarter. **Source check failed; unverified.** dollar amount $129.541bn is not present in the cited passage; dollar amount $125.337bn is not present in the cited passage; dollar amount $4.204bn is not present in the cited passage. [Source E005](facts.json) · [Source E006](facts.json) · [Source E015](facts.json) · [Source E016](facts.json) · [Source E021](facts.json)
- Interest coverage ratios are strong: FY 2025‑06‑01 → 2026‑05‑31 operating income $20.606 bn ÷ interest expense $4.599 bn = 4.48×; Q 2026‑06‑01 → 2026‑08‑31 operating income $6.728 bn ÷ interest expense $1.428 bn = 4.71×. [Source E004](facts.json) · [Source E012](facts.json) · [Source E014](facts.json) · [Source E022](facts.json)
- Financing cash flow was $13.111 bn in the quarter (2026‑06‑01 → 2026‑08‑31), showing net proceeds from recent financing activities and providing immediate cash to meet obligations. [Source E020](facts.json)

### What this view questions

- The agency’s narrative of “weaker cash flow” is overstated: cash grew $5.08 bn quarter‑over‑quarter and financing cash flow added $13.1 bn, indicating ample liquidity to meet near‑term needs. [Source E003](facts.json) · [Source E013](facts.json) · [Source E044](financial_flags.json) · [Source E020](facts.json)
- The concern about negative free cash flow is mitigated by the company’s sizable cash balance and strong financing inflows; the quarterly deficit ($‑5.396 bn) is far smaller than the full‑year deficit ($‑23.686 bn) and is covered by existing cash and financing. [Source E007](facts.json) · [Source E008](facts.json) · [Source E031](financial_flags.json)

### What could change

- If operating cash flow continues to lag behind capital spending, Oracle will need to rely on additional financing or draw down cash, increasing leverage. **Scenario.** [Source E007](facts.json) · [Source E008](facts.json) · [Source E031](financial_flags.json)
- The new high‑coupon notes (7‑8.65 % series) could become expensive to refinance if market rates rise further, putting pressure on future cash requirements. **Scenario.**

### What we still need to know

- What is Oracle’s defined long‑term (non‑current) debt balance, needed to compute a precise net‑debt figure?
- What are the maturity dates and covenant terms of the newly issued high‑coupon notes (7‑8.65 % series) that were announced in the November 2026 8‑K?
- Will operating cash flow improve enough to offset capital spending, or will the negative free‑cash‑flow trend persist?

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Cash balance rose from $31,289 million on 2026‑05‑31 to $36,369 million on 2026‑08‑31, a $5,080 million increase (calculated as 36,369‑31,289). [Source E003](facts.json) · [Source E013](facts.json) · [Source E044](financial_flags.json)

### What supports this view

- Net debt (notes payable + long‑term notes less cash) remained high at $98,252 million after the FY‑2026 filing and $88,968 million after the 2026‑08‑31 quarter, indicating a large debt burden despite higher cash. [Source E023](calculations.json) · [Source E025](calculations.json)
- Operating cash flow was insufficient to cover capital spending, with a shortfall of $23,686 million for FY 2025‑26 and $5,396 million for the three‑month quarter ending 2026‑08‑31 (calculated as cash from operations minus capex). [Source E031](financial_flags.json) · [Source E025](calculations.json)
- Interest coverage based on operating income was 4.48× for FY 2025‑26 and 4.71× for the most recent quarter, showing operating income exceeds interest expense but not indicating cash‑based coverage. [Source E023](calculations.json) · [Source E025](calculations.json)

### What this view questions

- The rise in cash does **not** eliminate liquidity risk because the firm still generates a negative cash‑flow‑after‑capex ($5.4 bn in the latest quarter) and must fund sizable debt repayments ($4.2 bn in the quarter). The cash increase merely offsets part of the financing need, not the operating shortfall. **Source check failed; unverified.** dollar amount $4.2bn is not present in the cited passage. [Source E044](financial_flags.json) · [Source E031](financial_flags.json) · [Source E025](calculations.json)
- Relying on the accounting‑based interest‑coverage ratio is misleading; the company’s cash‑interest coverage (cash from operations ÷ interest expense) is much lower (≈ 5.2× for FY 2025‑26 and ≈ 16.2× for the quarter, using cash‑flow numbers) and the metric is not presented in the filings. Therefore the ratio does **not** guarantee the ability to meet near‑term interest payments. [Source E023](calculations.json) · [Source E025](calculations.json)

### What could change

- If Treasury yields continue to rise (two‑year yield was 4.86 % on 2026‑12‑03), the cost of refinancing existing floating‑rate debt could increase, pressuring cash flow because a portion of Oracle’s debt portfolio is likely tied to variable rates. **Scenario.** [Source E023](calculations.json)
- Alphabet’s aggressive expansion of Google Cloud and AI services, coupled with regulatory scrutiny of Microsoft that could shift market share to competitors, may intensify competitive pressure on Oracle’s cloud and SaaS offerings, potentially eroding revenue growth needed to fund the cash‑flow gap. **Scenario.** [Source E094](10K_2026-06-22_0001193125-26-277521.txt)

### What we still need to know

- What is the total amount of debt obligations beyond the disclosed notes payable and long‑term notes (e.g., lease liabilities, revolving credit facilities, and other borrowings)?
- What are the specific maturity dates and coupon rates of the $10 bn senior notes issued in November 2026, and how much of the debt is at floating versus fixed rates?
- What are Oracle’s internal cash‑flow forecasts for its cloud and AI segments that could offset the ongoing capex shortfall?

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Cash balances rose from $31.289 bn at 2026‑05‑31 to $36.369 bn at 2026‑08‑31, a $5.08 bn increase, expanding the liquidity cushion. [Source E003](facts.json) · [Source E013](facts.json) · [Source E044](financial_flags.json)

### What supports this view

- Total notes payable (current + non‑current) fell from $129.541 bn to $125.337 bn, a reduction of $4.204 bn, reflecting debt repayments of $4.202 bn in the quarter. **Source check failed; unverified.** dollar amount $129.541bn is not present in the cited passage; dollar amount $125.337bn is not present in the cited passage; dollar amount $4.204bn is not present in the cited passage. [Source E005](facts.json) · [Source E006](facts.json) · [Source E015](facts.json) · [Source E016](facts.json) · [Source E021](facts.json)
- Operating income exceeds interest expense, giving an interest‑coverage ratio of 4.48× for FY 2025‑26 and 4.71× for the most recent quarter. [Source E004](facts.json) · [Source E012](facts.json) · [Source E014](facts.json) · [Source E022](facts.json)
- Operating cash flow was insufficient to cover capital spending: a shortfall of $23.686 bn for FY 2025‑26 and $5.396 bn for the three‑month quarter ending 2026‑08‑31. **Source check failed; unverified.** dollar amount $5.396bn is not present in the cited passage. [Source E007](facts.json) · [Source E008](facts.json) · [Source E031](financial_flags.json)

### What this view questions

- The agency’s comment that Oracle’s cash flow is weakening is not reflected in the filed numbers: cash rose by $5.08 bn from 31.289 bn (2026‑05‑31) to 36.369 bn (2026‑08‑31) and financing activities generated a net inflow of $13.11 bn in the quarter, indicating ample liquidity to service near‑term debt. **Source check failed; unverified.** dollar amount $5.08bn is not present in the cited passage. [Source E003](facts.json) · [Source E013](facts.json) · [Source E020](facts.json)
- Even with the cash increase, Oracle still faces liquidity pressure because operating cash flow is insufficient to cover capital spending (‑$5.40 bn in the latest quarter) and the company must still repay $4.20 bn of debt, so the cash gain only partially offsets the cash‑flow shortfall. **Source check failed; unverified.** dollar amount $5.40bn is not present in the cited passage. [Source E007](facts.json) · [Source E008](facts.json) · [Source E021](facts.json) · [Source E031](financial_flags.json)

### What could change

- If operating cash flow continues to lag behind capital spending, Oracle will need to rely on additional financing or draw down cash, which would increase leverage. **Scenario.** [Source E007](facts.json) · [Source E008](facts.json) · [Source E031](financial_flags.json)
- The $10 bn senior‑note issuance announced in November 2026 carries high coupons (7 %‑8.65 %).  Should market rates rise further, refinancing those notes could become costly and strain cash available for other obligations. **Scenario.**

### What we still need to know

- What is Oracle’s defined long‑term (non‑current) debt balance, needed to compute a precise net‑debt figure?
- What are the maturity dates, covenant terms and floating‑rate portion of the $10 bn senior notes issued in November 2026?
- Will operating cash flow improve enough to offset capital spending, or will the negative free‑cash‑flow trend persist?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
