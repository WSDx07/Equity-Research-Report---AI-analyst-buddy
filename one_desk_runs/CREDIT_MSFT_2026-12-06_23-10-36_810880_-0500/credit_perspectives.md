# Three perspectives on credit risk

**MICROSOFT CORP (MSFT)**  |  Analysis date: 2026-12-06

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** generic rival CFO. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Cash and cash equivalents were $20,281 million at 2026‑09‑30, exceeding the current portion of defined long‑term debt ($4,391 million) by about $15,890 million, providing a strong short‑term liquidity cushion. **Source check failed; unverified.** dollar amount $15,890million is not present in the cited passage. [Source E014](facts.json) · [Source E012](facts.json) · [Source E023](calculations.json) · [Source E051](financial_flags.json)

### What supports this view

- Interest coverage was 52.78 × for the quarter ended 2026‑09‑30 (operating income $45,915 million ÷ interest expense $870 million). This shows ample operating earnings to meet interest obligations. [Source E015](facts.json) · [Source E016](facts.json) · [Source E023](calculations.json)
- Operating cash flow exceeded capital spending by $66,987 million for FY 2025‑07‑01 to 2026‑06‑30 and by $18,633 million for the quarter ended 2026‑09‑30, indicating robust cash generation after reinvestment. [Source E008](facts.json) · [Source E009](facts.json) · [Source E022](calculations.json) · [Source E017](facts.json) · [Source E018](facts.json) · [Source E023](calculations.json)
- Defined long‑term debt fell from $40,294 million at 2026‑06‑30 to $35,481 million at 2026‑09‑30, reducing net defined debt (debt minus cash) from $19,359 million to $15,200 million. **Source check failed; unverified.** dollar amount $15,200million is not present in the cited passage. [Source E003](facts.json) · [Source E004](facts.json) · [Source E012](facts.json) · [Source E013](facts.json) · [Source E021](calculations.json) · [Source E061](financial_flags.json)

### What this view questions

- The flag that cash is ‘declining’ (‑$654 million from June to September) overstates risk because the decline is modest relative to the $20 bn cash base and does not impair the ability to cover current debt or fund operations. [Source E051](financial_flags.json) · [Source E014](facts.json) · [Source E012](facts.json)
- Any narrative suggesting that debt is “rising” is contradicted by the evidence showing a $4.8 bn reduction in defined long‑term debt between the annual and quarterly filings. [Source E061](financial_flags.json) · [Source E003](facts.json) · [Source E012](facts.json) · [Source E013](facts.json)

### What could change

- The $25 bn senior‑note offering announced on 2026‑10‑30 will increase defined debt by roughly $25 bn; net defined debt could rise to about $40 bn after proceeds are applied, tightening leverage ratios. **Scenario.** **Source check failed; unverified.** dollar amount $25bn is not present in the cited passage; dollar amount $25bn is not present in the cited passage; dollar amount $40bn is not present in the cited passage. [Source E002](facts.json)
- The UK CMA’s pending Strategic Market Status decision (expected 13 Feb 2027) could force Microsoft to unbundle Azure from its productivity suite, potentially curbing cloud‑revenue growth and affecting cash‑flow projections. **Scenario.** [Source E002](facts.json)

### What we still need to know

- How much of the $25 bn bond proceeds will be used to retire existing debt versus funding CAPEX, acquisitions, or share repurchases?
- What are the exact maturities and floating‑rate terms of the new senior notes, and how might future Treasury‑rate moves impact refinancing costs?
- What specific remedies, if any, could the CMA impose, and how would they quantitatively affect Azure’s expected revenue stream?
- kind
- question
- text

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Microsoft’s cash balance has fallen sharply, eroding the cushion that supports its ability to meet debt obligations. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E035](financial_flags.json)

### What supports this view

- Cash dropped $654 million between 30 Jun 2026 ($20.935 bn) and 30 Sep 2026 ($20.281 bn), and fell $9.307 bn year‑over‑year from 30 Jun 2025 ($30.242 bn) to 30 Jun 2026. [Source E051](financial_flags.json) · [Source E035](financial_flags.json)
- Defined long‑term debt was $40.294 bn at 30 Jun 2026 (10‑K) and $35.481 bn at 30 Sep 2026 (10‑Q), leaving net debt of $15.2 bn after cash. [Source E021](calculations.json) · [Source E023](calculations.json)
- Investing cash flow was a net outflow of $‑139.5 bn and financing cash flow outflow $‑52.546 bn for FY2025‑06‑01 to 2026‑06‑30, offsetting the $182.9 bn operating cash surplus. **Source check failed; unverified.** dollar amount $182.9bn is not present in the cited passage. [Source E010](facts.json) · [Source E011](facts.json)
- An interest‑coverage ratio of ~51× (operating income $155.237 bn ÷ interest expense $3.051 bn) reflects accounting earnings, not cash actually available to service interest. [Source E006](facts.json) · [Source E007](facts.json)

### What this view questions

- Relying on the high interest‑coverage ratio to claim debt‑service safety ignores the cash‑flow reality that large investing and financing outflows have been depleting liquidity. [Source E006](facts.json) · [Source E007](facts.json)
- Stating that operating cash flow exceeds capex ($66.987 bn FY2026) as a safety net overlooks that the net cash‑flow picture is negative when the $‑139.5 bn investing and $‑52.5 bn financing outflows are considered. [Source E025](financial_flags.json) · [Source E029](financial_flags.json)

### What could change

- If the $25 bn senior‑note offering announced on 30 Oct 2026 is fully drawn, net debt could rise to roughly $40 bn while cash remains near $20 bn, cutting the cash‑to‑debt cushion by half. **Scenario.**
- The UK CMA’s proposed Strategic Market Status designation for Microsoft’s Business Software Ecosystem could force licensing changes that diminish bundled Azure revenue, pressuring future cash generation. **Scenario.**

### What we still need to know

- What proportion of the $25 bn senior‑note proceeds will be allocated to share repurchases, acquisitions, or debt repayment, and on what timetable will the cash be reflected on the balance sheet?
- What are the total obligations that are not captured in the defined‑debt measure (e.g., operating‑lease liabilities, commercial paper, guarantees), and how do they affect leverage?
- What are Microsoft’s FY2027 cash‑flow forecasts after incorporating expected AI‑related capital spending and possible regulatory impacts on Azure revenue?

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Microsoft’s cash balance of about $20 bn comfortably exceeds its current‑portion debt, but a modest cash decline and a planned $25 bn debt raise will tighten its leverage cushion. **Source check failed; unverified.** dollar amount $25bn is not present in the cited passage. [Source E014](facts.json)

### What supports this view

- Cash and cash equivalents were $20,281 million at 2026‑09‑30, while the current portion of defined long‑term debt was $4,391 million, leaving a short‑term liquidity excess of roughly $15,890 million. **Source check failed; unverified.** dollar amount $4,391million is not present in the cited passage; dollar amount $15,890million is not present in the cited passage. [Source E014](facts.json)
- Interest coverage for the quarter ended 2026‑09‑30 was 52.78 × (operating income $45,915 million ÷ interest expense $870 million), showing ample earnings to meet interest obligations. **Source check failed; unverified.** dollar amount $870million is not present in the cited passage. [Source E015](facts.json)
- Operating cash flow exceeded capital spending by $66,987 million for FY 2025‑07‑01 to 2026‑06‑30 and by $18,633 million for the quarter ended 2026‑09‑30, indicating strong cash generation after reinvestment. **Source check failed; unverified.** dollar amount $66,987million is not present in the cited passage; dollar amount $18,633million is not present in the cited passage. [Source E008](facts.json)
- Cash fell $654 million from 2026‑06‑30 to 2026‑09‑30 and $9,307 million year‑over‑year, while defined long‑term debt decreased $4.8 billion in the same period, so the net‑debt gap narrowed. **Source check failed; unverified.** dollar amount $9,307million is not present in the cited passage; dollar amount $4.8billion is not present in the cited passage. [Source E051](financial_flags.json)

### What this view questions

- Describing the $654 million cash decline as “sharp” overstates risk; the drop is modest relative to the $20 bn cash base and does not impair the ability to cover current debt or fund operations. [Source E051](financial_flags.json)
- Relying on operating‑cash‑flow‑minus‑capex as a safety net ignores the large investing outflow ($‑139.5 bn) and financing outflow ($‑52.5 bn) for FY 2025‑07‑01 to 2026‑06‑30, which together offset most of the operating surplus. [Source E010](facts.json)

### What could change

- The $25 bn senior‑note offering announced on 30 Oct 2026 will add roughly $25 bn to defined long‑term debt; net defined debt could rise to about $40 bn after proceeds are applied, reducing leverage ratios. **Scenario.**
- The UK Competition and Markets Authority’s pending Strategic Market Status decision (expected Feb 2027) could require Microsoft to unbundle Azure from its productivity suite, potentially curbing cloud‑revenue growth and future cash‑flow generation. **Scenario.**

### What we still need to know

- How much of the $25 bn bond proceeds will be used to retire existing debt versus fund CAPEX, acquisitions, or share repurchases?
- What are the exact maturities, coupon structures, and floating‑rate terms of the new senior notes, and how might future Treasury‑rate moves affect refinancing costs?
- What specific remedies, if any, could the CMA impose, and how would they quantitatively affect Azure’s expected revenue and cash‑flow outlook?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
