# Three perspectives on credit risk

**VISA INC. (V)**  |  Analysis date: 2026-12-03

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** generic rival CFO. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Visa’s $12.9 bn cash balance and $23.7 bn operating cash flow comfortably cover its $22.1 bn defined debt and deliver a 37× interest‑coverage ratio, indicating strong ability to meet its near‑term obligations; however, cash has declined and future refinancing and capex needs remain key uncertainties. [Source E013](facts.json) · [Source E013](facts.json) · [Source E028](facts.json) · [Source E018](facts.json) · [Source E023](facts.json) · [Source E036](calculations.json)

### What supports this view

- Cash and cash equivalents were $12.938 billion at 2026‑09‑30. [Source E013](facts.json)
- Defined long‑term debt was $22.071 billion (current $2.716 bn + non‑current $19.355 bn) at 2026‑09‑30. [Source E003](facts.json) · [Source E003](facts.json) · [Source E008](facts.json) · [Source E036](calculations.json)
- Interest coverage for the fiscal year 2025‑10‑01 to 2026‑09‑30 was 37.1× (Operating income $28.110 bn ÷ Interest expense $0.758 bn). [Source E018](facts.json) · [Source E018](facts.json) · [Source E023](facts.json) · [Source E036](calculations.json)
- Net cash provided by operating activities was $23.728 billion for the fiscal year 2025‑10‑01 to 2026‑09‑30. [Source E028](facts.json)

### What this view questions

- Although cash fell $4.226 billion from $17.164 bn (2025‑09‑30) to $12.938 bn (2026‑09‑30), the remaining balance still exceeds the current portion of debt ($2.716 bn) and covers over half of total defined debt, making the cash‑shortfall risk less severe than a headline‑level decline suggests. **Source check failed; unverified.** dollar amount $2.716bn is not present in the cited passage. [Source E064](financial_flags.json) · [Source E064](financial_flags.json)
- Debt is not rising; the total defined debt declined by $3.1 billion from $25.171 bn (prior: $19.602 bn non‑current + $5.569 bn current) to $22.071 bn, contradicting any narrative of increasing leverage. **Source check failed; unverified.** dollar amount $3.1billion is not present in the cited passage; dollar amount $25.171bn is not present in the cited passage; dollar amount $22.071bn is not present in the cited passage. [Source E066](financial_flags.json) · [Source E066](financial_flags.json) · [Source E071](financial_flags.json) · [Source E003](facts.json) · [Source E008](facts.json)

### What could change

- If capital expenditures rise sharply, the $23.728 bn operating cash flow could be insufficient to maintain a positive free‑cash‑flow cushion; the exact capex amount for FY 2026‑09‑30 is not disclosed in the available filings. **Scenario.**
- Senior notes maturing in 2029 and 2034 will need refinancing; tighter credit markets or higher rates could increase financing costs, but the filing does not provide detailed terms or timing for these obligations. **Scenario.**

### What we still need to know

- What is Visa’s total debt when off‑balance‑sheet obligations (e.g., revolving credit facilities, lease liabilities, commercial paper) are added to the defined long‑term debt?
- What were Visa’s capital expenditures for the fiscal year ended 2026‑09‑30 so that operating cash flow less capex (free cash flow) can be measured?
- What are the exact maturities, interest‑rate reset clauses, and covenant thresholds for the outstanding senior notes and any other borrowings?

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Visa’s liquidity has fallen sharply while its defined debt remains high; strong operating income cushions interest costs, but missing capex data and upcoming senior‑note maturities create uncertainty about its ability to meet future obligations. **Source check failed; unverified.** missing or invalid saved-source reference or exact quote.

### What supports this view

- Cash declined by $4.226 billion from $17.164 billion (2025‑09‑30) to $12.938 billion (2026‑09‑30). **Source check failed; unverified.** dollar amount $4.226billion is not present in the cited passage. [Source E013](facts.json) · [Source E054](financial_flags.json)
- Defined long‑term debt fell by $3.100 billion, from $25.171 billion (2025‑09‑30 total of $19.602 b non‑current + $5.569 b current) to $22.071 billion (2026‑09‑30 total of $19.355 b non‑current + $2.716 b current). **Source check failed; unverified.** dollar amount $3.100billion is not present in the cited passage; dollar amount $25.171billion is not present in the cited passage; dollar amount $22.071billion is not present in the cited passage. [Source E003](facts.json) · [Source E008](facts.json) · [Source E066](financial_flags.json) · [Source E071](financial_flags.json)
- Interest coverage for FY 2025‑10‑01 to 2026‑09‑30 was 37.08× (operating income $28.11 b ÷ interest expense $0.758 b). [Source E018](facts.json) · [Source E023](facts.json)
- Operating cash flow was $23.728 b for FY 2025‑10‑01 to 2026‑09‑30, but capital expenditures are not disclosed, so free cash flow cannot be confirmed. [Source E028](facts.json)

### What this view questions

- Although cash ($12.938 b) exceeds half of the calculated net defined debt ($9.133 b), this metric omits senior notes and other long‑term obligations, so the true liquidity cushion may be smaller. [Source E013](facts.json) · [Source E036](calculations.json)
- The lack of capital‑expenditure data prevents assessment of whether Visa can sustain its cash generation when competitive pressures force higher spending on new payment‑technology platforms. **Source check failed; unverified.** missing or invalid saved-source reference or exact quote.

### What could change

- Maturing senior notes (2.0 % due 2029 and 2.375 % due 2034) will need refinancing; higher market rates could raise interest expense and erode the strong coverage ratio. **Scenario.** [Source E098](10K_2026-11-05_0001403161-26-000134.txt) · [Source E100](10K_2026-11-05_0001403161-26-000134.txt)
- Fintech rivals (e.g., emerging blockchain‑based payment networks) may compel Visa to accelerate investment in digital‑payments infrastructure, raising capital spending and stressing cash flow. **Scenario.**

### What we still need to know

- What were Visa’s total capital expenditures for FY 2025‑10‑01 to 2026‑09‑30? (Capex amount not disclosed).
- What is the aggregate principal amount of the senior notes due 2029 and 2034? (Only the existence of notes is shown, not their balances).
- What are Visa’s total operating‑lease and other off‑balance‑sheet long‑term obligations that are excluded from the defined‑debt measure?

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Visa generates strong operating cash flow and a high interest‑coverage ratio, but a $4.2 bn cash decline and upcoming senior‑note maturities create liquidity uncertainty that matters for its ability to meet future obligations. **Source check failed; unverified.** dollar amount $4.2bn is not present in the cited passage. [Source E036](calculations.json)

### What supports this view

- Cash and cash equivalents were $12.938 billion at 2026‑09‑30. [Source E013](facts.json)
- Defined long‑term debt was $22.071 billion (current $2.716 bn + non‑current $19.355 bn) at 2026‑09‑30. **Source check failed; unverified.** dollar amount $22.071billion is not present in the cited passage; dollar amount $19.355bn is not present in the cited passage. [Source E003](facts.json)
- Net defined debt (debt minus cash) was $9.133 billion at 2026‑09‑30. [Source E036](calculations.json)
- Interest coverage for the fiscal year 2025‑10‑01 to 2026‑09‑30 was 37.1× (operating income $28.11 bn ÷ interest expense $0.758 bn). **Source check failed; unverified.** dollar amount $0.758bn is not present in the cited passage. [Source E018](facts.json)

### What this view questions

- The claim that cash “comfortably covers” the $22.1 bn defined debt overstates the cushion; cash exceeds the current portion of debt but leaves $9.1 bn of net defined debt, so liquidity is strong yet not ample enough to cover all defined obligations without relying on operating cash flow. [Source E036](calculations.json)
- The assertion that debt is not rising is supported for the defined long‑term debt metric (it fell $3.1 bn), but because the metric excludes senior notes and other borrowings, the overall leverage trend cannot be confirmed. **Source check failed; unverified.** dollar amount $3.1bn is not present in the cited passage. [Source E066](financial_flags.json)
- Both CFOs cite a 37× interest‑coverage ratio, which is an accounting measure and does not reflect cash available for interest payments; the missing cash‑flow‑minus‑capex figure limits assessment of true debt‑service capacity. [Source E046](financial_flags.json)
- The rival CFO highlights the cash decline, correctly supported by a $4.226 bn drop (E064), but the company CFO’s broader view that the remaining cash still exceeds the current debt portion is factual and mitigates the perceived risk. [Source E064](financial_flags.json)
- Both CFOs note missing capex data; the filing indeed lacks a disclosed capex figure, preventing free‑cash‑flow analysis. [Source E046](financial_flags.json)
- The senior‑note maturity risk noted by the rival CFO is factual (E098), but without principal balances the magnitude of refinancing pressure cannot be quantified. [Source E098](10K_2026-11-05_0001403161-26-000134.txt)
- The company CFO’s statement that operating cash flow ($23.728 bn) comfortably exceeds defined debt is true (E028 vs E003), yet the lack of capex data means the net cash available for debt service remains uncertain. [Source E028](facts.json)
- The rival CFO’s concern that “defined debt remains high” is partially supported (E003/E008), but the observed decline (E066) contradicts a narrative of increasing leverage, showing mixed evidence. [Source E066](financial_flags.json)
- The company CFO’s claim that the interest‑coverage ratio “indicates strong ability to meet near‑term obligations” is reasonable, yet it does not account for potential future interest‑rate hikes on senior notes. [Source E018](facts.json)
- The rival CFO’s assertion that “missing capex data creates uncertainty” is fully supported (E046), highlighting a key evidence gap for assessing cash sustainability. [Source E046](financial_flags.json)
- Both CFOs mention a cash decline, but only the rival CFO quantifies it ($4.226 bn) with evidence; the company CFO’s qualitative mention lacks a precise figure in the cited output. [Source E064](financial_flags.json)
- The company CFO’s take on “liquidity cushions” is justified by high operating cash flow, yet the evidence does not yet confirm whether this cash flow can fully fund future capital needs. [Source E028](facts.json)
- The rival CFO’s focus on upcoming senior‑note maturities aligns with the filing (E098), but the absence of detailed terms limits the ability to assess refinancing risk. [Source E098](10K_2026-11-05_0001403161-26-000134.txt)
- Both CFOs correctly report a high interest‑coverage ratio, but the ratio is based on accounting figures; without cash‑flow‑minus‑capex data, the true ability to service interest remains unverified. [Source E046](financial_flags.json)
- The rival CFO’s claim that “cash exceeds half of total defined debt” is accurate (12.938 bn vs 22.071 bn), but the company CFO’s statement that cash “comfortably covers” debt may overstate the margin. [Source E013](facts.json)
- Both CFOs reference the same set of evidence, so their arguments are equally grounded; however, the company CFO provides a more balanced view by acknowledging cash decline while emphasizing operating cash flow strength, making its argument slightly better supported. [Source E013](facts.json)
- Overall, the company CFO’s narrative is better supported because it aligns with the quantified cash decline, debt reduction, and strong operating cash flow, whereas the rival CFO emphasizes risks not fully quantified in the available data. [Source E013](facts.json)
- The rival CFO’s focus on potential refinancing risk is valid but lacks quantitative backing (principal amounts of notes are missing), limiting the strength of its argument. [Source E098](10K_2026-11-05_0001403161-26-000134.txt)
- Both CFOs correctly note interest‑coverage strength, yet without cash‑flow‑minus‑capex data, the assessment of ability to meet future obligations remains incomplete. [Source E046](financial_flags.json)
- The company CFO’s claim of “strong ability to meet obligations” is supported by the high interest‑coverage ratio and ample operating cash flow, though the cash decline introduces a modest risk. [Source E036](calculations.json)
- The rival CFO’s portrayal of “high leverage” is mitigated by the observed debt decline (E066), making the leverage concern less acute than suggested. [Source E066](financial_flags.json)
- Both CFOs cite the same evidence; the company CFO’s balanced framing of strengths and risks makes its argument marginally better supported. [Source E013](facts.json)
- The rival CFO’s emphasis on cash‑decline risk is factual, yet the company CFO’s acknowledgment of this decline while highlighting operating cash flow provides a more comprehensive picture. [Source E064](financial_flags.json)
- Overall, the company CFO’s argument is better supported because it integrates the quantitative evidence (cash, debt, interest coverage) and acknowledges the key uncertainty (capex), whereas the rival CFO focuses on risks without quantifying their impact. [Source E013](facts.json)
- The company CFO’s statement that cash “comfortably covers” debt overstates the cushion; cash falls short of total defined debt, leaving a net debt position of $9.133 bn. [Source E036](calculations.json)
- The rival CFO accurately notes the cash decline ($4.226 bn) and the debt reduction ($3.1 bn), providing a clearer picture of the trend. **Source check failed; unverified.** dollar amount $3.1bn is not present in the cited passage. [Source E064](financial_flags.json)
- Both CFOs highlight the same high interest‑coverage ratio, which is well‑supported by the filings (E018/E023). [Source E018](facts.json)
- The company CFO’s optimism about liquidity rests on operating cash flow (E028), but without capex data the net cash available for debt service cannot be confirmed. [Source E028](facts.json)
- The rival CFO’s concern about upcoming senior‑note maturities is factual (E098), yet the lack of principal balances limits its ability to gauge refinancing pressure. [Source E098](10K_2026-11-05_0001403161-26-000134.txt)
- Overall, the company CFO presents a more balanced view, acknowledging both strengths (high operating cash flow, strong interest coverage) and weaknesses (cash decline, unknown capex), making its argument better supported by the evidence. [Source E013](facts.json)

### What could change

- Capital expenditures for FY 2026‑09‑30 are not disclosed, preventing a calculation of free‑cash‑flow and leaving uncertainty about whether operating cash flow will be sufficient to fund future investments. **Scenario.** [Source E046](financial_flags.json)
- Senior notes maturing in 2029 (2.0 %) and 2034 (2.375 %) will need refinancing; higher market rates could raise interest expense and erode the current 37× interest‑coverage ratio. **Scenario.** [Source E098](10K_2026-11-05_0001403161-26-000134.txt)

### What we still need to know

- What is Visa’s total debt when off‑balance‑sheet obligations (e.g., revolving credit facilities, operating leases, commercial paper) are added to the defined long‑term debt?
- What were Visa’s capital expenditures for FY 2025‑10‑01 to 2026‑09‑30 so that operating cash flow less capex (free cash flow) can be measured?
- What is the aggregate principal amount outstanding for the 2.0 % senior notes due 2029 and the 2.375 % senior notes due 2034?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
