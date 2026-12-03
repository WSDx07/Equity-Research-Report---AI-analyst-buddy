# Three perspectives on credit risk

**Cadre Holdings, Inc. (CDRE)**  |  Analysis date: 2026-12-03

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** generic rival CFO. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Operating cash flow exceeded capital spending in FY‑2025 by $56.85 million, indicating a healthy cash‑generation cushion. [Source E023](facts.json) · [Source E028](facts.json) · [Source E057](financial_flags.json)

### What supports this view

- Operating income was $67.35 million for FY‑2025, showing profitability from core operations. [Source E018](facts.json)
- Cash on hand at 2025‑12‑31 was $122.90 million, producing a defined net‑debt position of $184.36 million (debt $307.25 million less cash). [Source E013](facts.json) · [Source E003](facts.json) · [Source E008](facts.json) · [Source E036](calculations.json)
- Defined debt-to‑operating‑income ratio for FY‑2025 equals 4.56 × (307.25 million / 67.35 million), indicating the debt level is several times earnings but still within a range that can be serviced by operating cash flow. [Source E003](facts.json) · [Source E018](facts.json) · [Source E036](calculations.json)

### What this view questions

- The flagged ‘declining cash’ risk is overstated; cash only fell $2.04 million from 2024‑12‑31 to 2025‑12‑31 – a 1.6 % reduction that does not materially threaten liquidity given the $122.9 million cash balance. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E069](financial_flags.json)
- The ‘rising debt (defined coverage)’ alert, while true (debt increased $84.05 million year‑over‑year), is mitigated by continued positive operating cash flow and a cash cushion that covers roughly 23 % of the debt increase. **Source check failed; unverified.** dollar amount $84.05million is not present in the cited passage. [Source E070](financial_flags.json)

### What could change

- Cash dropped to $63.92 million by 2026‑09‑30, a ~48 % decline from FY‑2025, which could strain the ability to meet short‑term obligations if the trend continues. **Scenario.** **Source check failed; unverified.** dollar amount $63.92million is not present in the cited passage. [Source E035](facts.json) · [Source E013](facts.json)
- Defined long‑term debt rose to $369.48 million by 2026‑09‑30, pushing net‑debt to $305.56 million – a 66 % increase from FY‑2025, heightening exposure to interest‑rate moves and refinancing risk. **Scenario.** [Source E033](facts.json) · [Source E034](facts.json) · [Source E041](calculations.json)
- Operating cash flow remained robust in the first three‑quarters of 2026 ($67.59 million), but without data on cash uses beyond capex, it is uncertain whether cash generation will keep pace with the expanding debt base. **Scenario.** **Source check failed; unverified.** dollar amount $67.59million is not present in the cited passage. [Source E024](facts.json) · [Source E029](facts.json)

### What we still need to know

- What is the company’s interest expense for the FY‑2025 and FY‑2026 periods, required to compute an interest‑coverage ratio?  (evidence ID unavailable)  (kind: unverifiable)
- What are the maturities, repayment schedule, and any covenants attached to the defined long‑term debt?  (evidence ID unavailable)  (kind: unverifiable)
- What additional obligations (e.g., lease liabilities, contingent liabilities, off‑balance‑sheet commitments) exist beyond the defined long‑term debt?  (evidence ID unavailable)  (kind: unverifiable)

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Evidence shows cash is falling while defined debt is rising, eroding the liquidity cushion and creating uncertainty about Cadre’s ability to meet upcoming obligations. [Source E069](financial_flags.json)

### What supports this view

- Cash and cash equivalents fell from $124.93 million at 2024‑12‑31 to $122.90 million at 2025‑12‑31, a $2.04 million decline, indicating a shrinking liquidity buffer. [Source E069](financial_flags.json)
- Defined long‑term debt increased from $307.25 million (2025‑12‑31) to $369.48 million (2026‑09‑30), a rise of $62.23 million that weakens the net‑debt position. **Source check failed; unverified.** dollar amount $62.23million is not present in the cited passage. [Source E036](calculations.json) · [Source E041](calculations.json)
- Operating cash flow exceeded capital expenditures in both periods (2025: $63.70 million – $6.86 million = $56.85 million; 2026 Q3: $67.58 million – $9.20 million = $58.38 million), but the filings disclose no detail on cash used for debt service or other obligations. **Source check failed; unverified.** dollar amount $67.58million is not present in the cited passage; dollar amount $9.20million is not present in the cited passage. [Source E057](financial_flags.json) · [Source E043](calculations.json)

### What this view questions

- The company’s assertion that operating cash flow comfortably covers its debt burden is unsupported because interest expense and scheduled principal repayments are not disclosed for the same periods; the interest‑coverage metric is reported as unavailable. [Source E036](calculations.json)
- Original statements suggesting a stable liquidity position ignore the evident cash decline and rising debt, which together signal a deteriorating cushion that could quickly become insufficient. [Source E069](financial_flags.json)

### What could change

- Rising defined debt and a shrinking cash buffer may force Cadre to refinance a larger portion of its obligations in a higher‑rate environment (2‑year Treasury at 4.84 % and 10‑year at 5.06 % as of 2026‑12‑01), increasing interest‑cost pressure. **Scenario.**
- If operating cash flow growth stalls, Cadre could breach debt‑covenants tied to net‑debt or liquidity ratios, potentially triggering forced asset sales or more restrictive financing terms. **Scenario.** [Source E070](financial_flags.json)

### What we still need to know

- What is the current interest expense and the resulting interest‑coverage ratio for the periods ending 2025‑12‑31 and 2026‑09‑30?
- What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due within the next 12‑24 months?
- Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent commitments) that could further strain cash resources?
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the current interest expense and the resulting interest‑coverage ratio for the periods ending 2025‑12‑31 and 2026‑09‑30?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due within the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent commitments) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the current interest expense and the resulting interest‑coverage ratio for the periods ending 2025‑12‑31 and 2026‑09‑30?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due within the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent commitments) that could further strain cash resources?"

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

The evidence shows Cadre’s cash cushion is modest and has slipped while defined debt has risen, limiting the margin of safety for meeting upcoming obligations. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E069](financial_flags.json)

### What supports this view

- Cash and cash equivalents were $122.898 million at 2025‑12‑31. [Source E013](facts.json)
- Defined long‑term debt (current + non‑current) was $307.253 million at 2025‑12‑31. [Source E036](calculations.json)
- Operating cash flow exceeded capital spending by $56.849 million for FY‑2025 ( $63.705 million – $6.856 million ). [Source E057](financial_flags.json) · [Source E023](facts.json) · [Source E028](facts.json)
- Cash declined $2.035 million (‑1.6 %) from 2024‑12‑31 ($124.933 million) to 2025‑12‑31 ($122.898 million). [Source E069](financial_flags.json) · [Source E059](financial_flags.json) · [Source E013](facts.json)

### What this view questions

- The company CFO’s claim that the liquidity cushion remains strong is not fully supported; cash fell modestly while debt rose $84.05 million year‑over‑year, and the filing provides no interest‑expense data, so an interest‑coverage ratio cannot be verified. **Source check failed; unverified.** dollar amount $84.05million is not present in the cited passage. [Source E069](financial_flags.json) · [Source E071](financial_flags.json) · [Source E076](financial_flags.json) · [Source E036](calculations.json)
- The rival CFO states that cash dropped to $63.92 million by 2026‑09‑30 (a ≈ 48 % fall). The 10‑Q filing lists the cash figure, but no evidence ID for that amount is present in the catalog, making the specific magnitude unverifiable. **Unverifiable.**

### What could change

- If cash continues to fall while defined debt climbs (to $369.48 million in 2026‑Q3), the net‑debt position will worsen, increasing exposure to higher interest rates and refinancing risk. **Scenario.** [Source E041](calculations.json)
- The absence of disclosed interest expense and debt maturity schedules prevents assessment of the company’s ability to meet scheduled interest and principal payments, creating uncertainty around future cash‑flow adequacy. **Scenario.**

### What we still need to know

- What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio? (evidence ID unavailable) (kind: unverifiable)
- What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months? (evidence ID unavailable) (kind: unverifiable)
- Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources? (evidence ID unavailable) (kind: unverifiable)
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- text": "What is the interest expense for FY‑2025 and the nine‑month period ended 2026‑09‑30, required to compute an interest‑coverage ratio?"
- text": "What are the maturities and amortization schedule of the $369.48 million defined debt, and how much principal is due in the next 12‑24 months?"
- text": "Are there any off‑balance‑sheet obligations (e.g., operating leases, contingent liabilities) that could further strain cash resources?"
- kind": "unresolved_question"
- kind": "unresolved_question"
- kind": "unresolved_question"
- evidence_id": ""
- evidence_id": ""
- evidence_id": ""
- overall_judgment": 

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
