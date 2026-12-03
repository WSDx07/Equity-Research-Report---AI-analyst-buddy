# Three perspectives on credit risk

**AMAZON COM INC (AMZN)**  |  Analysis date: 2026-12-03

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** generic rival CFO. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Amazon’s 2025 balance sheet shows ample cash and a negative net‑debt position, giving it a strong buffer for debt service; however, the rapid rise in long‑term debt and the recent cash decline could limit that comfort if free‑cash‑flow turns negative. [Source E013](facts.json)

### What supports this view

- Cash and cash equivalents were $86,810 million at 31 Dec 2025 (E013). [Source E013](facts.json)
- Defined long‑term debt (current + non‑current) was $68,396 million at 31 Dec 2025 (E003 + E008). **Source check failed; unverified.** dollar amount $68,396million is not present in the cited passage. [Source E003](facts.json) · [Source E008](facts.json)
- Net debt = debt − cash = $68,396 m − $86,810 m = ‑$18,414 million (negative net debt). [Source E036](calculations.json) · [Source E013](facts.json) · [Source E003](facts.json) · [Source E008](facts.json)
- Operating income for FY 2025 was $79,975 million (E018). [Source E018](facts.json)
- Interest expense for FY 2025 was $2,274 million (E023). [Source E023](facts.json)
- Interest‑coverage ratio = operating income ÷ interest expense = $79,975 m ÷ $2,274 m = 35.17×. [Source E036](calculations.json) · [Source E018](facts.json) · [Source E023](facts.json)
- Net cash provided by operating activities for FY 2025 was $139,514 million (E028). [Source E028](facts.json)
- Cash increased $8,031 million from 31 Dec 2024 ($78,779 m) to 31 Dec 2025 ($86,810 m) (E064). [Source E064](financial_flags.json)
- Long‑term debt (current + non‑current) rose by $10,756 million from 2024 ($57,640 m) to 2025 ($68,396 m) (E065‑E071). **Source check failed; unverified.** dollar amount $10,756million is not present in the cited passage; dollar amount $57,640m is not present in the cited passage; dollar amount $68,396m is not present in the cited passage. [Source E065](financial_flags.json) · [Source E066](financial_flags.json) · [Source E071](financial_flags.json)

### What this view questions

- The credit‑report flags “rising debt (defined coverage)” but the calculation only includes defined long‑term debt, omitting other borrowings that could make the debt increase larger. [Source E065](financial_flags.json)
- The claim that operating cash flow exceeds capital spending cannot be verified because capex data is missing (E046‑E052). [Source E046](financial_flags.json)
- The report states cash fell to $55,783 million at 30 Sep 2026, but no evidence ID is provided; we cannot confirm the magnitude of the decline. **Unverifiable.**
- Operating income and interest expense for Q3 2026 are quoted in the narrative ($28,076 m and $1,691 m) but lack source IDs, so the 16.6× interest‑coverage figure cannot be independently verified. **Unverifiable.**

### What could change

- If cash continues to fall while long‑term debt stays high, Amazon could face a funding gap that would require new financing or asset sales. [Source E064](financial_flags.json)
- Assuming the company’s capital spending remains similar to prior years, the missing capex numbers prevent us from confirming whether operating cash flow exceeds capital needs. **Scenario.** [Source E046](financial_flags.json)

### What we still need to know

- What is the total debt when including short‑term borrowings, commercial paper, and capital lease obligations? The filing only reports defined long‑term debt (E003‑E009, E033‑E035).
- What were capital expenditures for FY 2025 and Q3 2026? The financial‑flags file indicates the input is missing (E046‑E052).
- What is the cash balance at the end of Q3 2026? The credit‑report narrative gives $55,783 million but no evidence ID is provided.
- What are the maturities and covenant terms of the new debt that caused the large increase to $179.9 billion in Q3 2026?

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

A steep drop in cash reduces the buffer Amazon has for short‑term liabilities and limits flexibility for opportunistic investments. [Source E013](facts.json)

### What supports this view

- Rising debt raises leverage and the amount of principal that must be refinanced or repaid, creating refinancing risk. [Source E003](facts.json) · [Source E033](facts.json)
- Lower coverage means less cushion if earnings dip or interest rates rise, tightening debt‑service capacity. [Source E036](calculations.json) · [Source E041](calculations.json)
- Missing cash‑flow data prevents calculation of free cash flow, a key indicator of the ability to meet debt obligations. [Source E028](facts.json)

### What this view questions

- Relying on a single‑year accounting ratio ignores the rapid decline to 16.60× in Q3 2026 and the volatility of operating income; the metric alone is insufficient to gauge ongoing debt‑service capacity. [Source E036](calculations.json)
- Mixing periods misstates the trend; the cash drop from $86.8 bn to $55.8 bn is far larger (≈ 36 %) than the 10 % shown by the flag, underscoring a more serious liquidity contraction. **Source check failed; unverified.** dollar amount $55.8bn is not present in the cited passage. [Source E064](financial_flags.json)

### What could change

- Continued debt accumulation could force Amazon to issue new bonds at higher yields or sell equity, diluting shareholders and increasing financing costs. [Source E065](financial_flags.json) · [Source E033](facts.json)
- Without free‑cash‑flow numbers, investors cannot assess whether Amazon can internally fund debt repayments or must rely on external financing. **Unverifiable.** [Source E046](financial_flags.json)
- If Amazon scales back capital projects, rivals (e.g., Microsoft, Google) could capture market share in high‑growth areas such as AI‑driven cloud services. **Scenario.** [Source E013](facts.json)

### What we still need to know

- What are the total capital expenditures (CAPEX) for the nine‑month period ending 2026‑09‑30?
- What portion of the $179.95 bn debt is senior versus subordinated, and what are the upcoming maturities?
- Are there any covenants or liquidity facilities that could be triggered by the declining cash balance?
- How much of the operating cash flow in 2026‑09‑30 is offset by changes in working capital or other non‑operating cash items?
- What is the composition of the debt (bond issuances, term loans, revolving credit) and its interest rate profile?
- Are there any strategic initiatives (e.g., acquisitions, new data‑center builds) that could materially increase cash outflows and further stress liquidity?

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Amazon entered 2025 with a large cash buffer and negative net‑debt, but a sharp rise in long‑term debt and a later cash decline raise liquidity concerns that could affect its ability to meet debt obligations. [Source E013](facts.json)

### What supports this view

- Cash and cash equivalents were $86,810 million at 31 Dec 2025. [Source E013](facts.json)
- Defined long‑term debt (current + non‑current) was $2,748 million + $65,648 million = $68,396 million at 31 Dec 2025. **Source check failed; unverified.** dollar amount $68,396million is not present in the cited passage. [Source E003](facts.json) · [Source E008](facts.json)
- Net debt = cash − defined debt = $86,810 m − $68,396 m = $18,414 million (negative net‑debt, i.e., cash exceeds the defined long‑term debt). **Source check failed; unverified.** dollar amount $68,396m is not present in the cited passage; dollar amount $18,414million is not present in the cited passage. [Source E013](facts.json) · [Source E003](facts.json) · [Source E008](facts.json)
- Operating income for FY 2025 was $79,975 million. [Source E018](facts.json)
- Interest expense for FY 2025 was $2,274 million. [Source E023](facts.json)
- Interest‑coverage ratio = operating income ÷ interest expense = $79,975 m ÷ $2,274 m = 35.17×. [Source E018](facts.json) · [Source E023](facts.json)
- Net cash provided by operating activities for FY 2025 was $139,514 million. [Source E028](facts.json)
- Prior‑year (2024) defined long‑term debt was $5,017 million + $52,623 million = $57,640 million. **Source check failed; unverified.** dollar amount $57,640million is not present in the cited passage. [Source E054](financial_flags.json) · [Source E066](financial_flags.json) · [Source E071](financial_flags.json)
- Defined long‑term debt rose $10,756 million from 2024 ($57,640 m) to 2025 ($68,396 m). **Source check failed; unverified.** dollar amount $10,756million is not present in the cited passage; dollar amount $57,640m is not present in the cited passage; dollar amount $68,396m is not present in the cited passage. [Source E003](facts.json) · [Source E008](facts.json)

### What this view questions

- The credit‑report flag “Negative free cash flow” cannot be evaluated because the required capital‑expenditure (CAPEX) values are missing from the filing. [Source E046](financial_flags.json)
- The claim that cash fell to $55,783 million at 30 Sep 2026 is not supported by any saved evidence ID; the exact balance cannot be confirmed. **Unverifiable.**
- Operating income and interest expense for the three‑month period ending 30 Sep 2026 (used to compute a 16.6× interest‑coverage) are not linked to any evidence IDs, so the figure cannot be independently verified. **Unverifiable.**

### What could change

- If cash levels drop substantially while defined long‑term debt remains high, Amazon could face a funding gap that would require new financing or asset sales. [Source E013](facts.json)
- The rapid increase in defined long‑term debt from $68 billion (2025) to $180 billion (Q3 2026, per the calculations file) may raise refinancing risk, especially if market rates rise or covenant thresholds are breached. **Source check failed; unverified.** dollar amount $68billion is not present in the cited passage; dollar amount $180billion is not present in the cited passage. [Source E003](facts.json) · [Source E008](facts.json)
- Assuming capital spending remains similar to prior years, the missing CAPEX numbers prevent confirmation that operating cash flow exceeds capital needs, leaving free‑cash‑flow risk uncertain. **Scenario.** [Source E046](financial_flags.json)

### What we still need to know

- What is the total debt when including short‑term borrowings, commercial paper, and capital‑lease obligations? The filings only report defined long‑term debt (E003‑E008, E033‑E035).
- What were the actual capital‑expenditure amounts for FY 2025 and for the nine‑month period ending 30 Sep 2026? (CAPEX inputs are missing – see E046‑E052).
- What is the exact cash balance at 30 Sep 2026? The narrative mentions $55,783 million but no evidence ID is provided.
- What is the composition (senior vs. subordinated), maturity profile, and interest‑rate terms of the $179.9 billion debt reported for Q3 2026?
- Are there any debt covenants or liquidity facilities that could be triggered by the declining cash balance?
- How much of the operating cash flow in the nine‑month period ending 30 Sep 2026 is offset by changes in working capital, taxes, or other non‑operating cash items?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
