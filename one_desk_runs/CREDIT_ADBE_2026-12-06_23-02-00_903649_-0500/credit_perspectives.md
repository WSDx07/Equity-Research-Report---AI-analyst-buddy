# Three perspectives on credit risk

**ADOBE INC. (ADBE)**  |  Analysis date: 2026-12-06

These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.

**Evidence check:** Source references need review; see [details](perspectives_errors.json). A source match does not prove an interpretation or calculation. The team verifier did not verify this review.

**Rival used:** generic rival CFO. [How the rival was selected](competitor_selection.json).

---

## Simulated company CFO

*The company’s case: what may support its financial position.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Adobe generates strong operating cash (>$7 billion) and maintains high interest‑coverage ratios (>30×), giving it a solid cushion for near‑term obligations, but a falling cash balance and an opaque debt profile create uncertainty about future liquidity. **Source check failed; unverified.** a cash-change calculation does not by itself establish the cash balance or buffer. [Source E028](financial_flags.json) · [Source E022](calculations.json) · [Source E020](calculations.json)

### What supports this view

- Cash and cash equivalents were $5.43 billion at 28 Nov 2025 and $4.36 billion at 28 Aug 2026. [Source E004](facts.json) · [Source E012](facts.json)
- Operating cash flow exceeded capital spending by $9.85 billion for FY 2025 (10‑K period). [Source E028](financial_flags.json) · [Source E007](facts.json) · [Source E008](facts.json)
- Operating cash flow exceeded capital spending by $7.47 billion for the nine‑month period ending 28 Aug 2026 (10‑Q period). [Source E022](calculations.json) · [Source E015](facts.json) · [Source E016](facts.json)
- Interest coverage was 33.1× in FY 2025 and 35.7× in the most recent quarter, showing operating income far exceeds interest expense. [Source E020](calculations.json) · [Source E005](facts.json) · [Source E006](facts.json) · [Source E013](facts.json) · [Source E014](facts.json)
- Current debt reported as $0 as of 28 Nov 2025; no long‑term debt components are disclosed in the filings. [Source E003](facts.json)

### What this view questions

- Cash has fallen by $2.18 billion between 29 Nov 2024 and 28 Nov 2025 and by $1.07 billion between 28 Nov 2025 and 28 Aug 2026, reducing the liquidity cushion. [Source E041](financial_flags.json) · [Source E034](financial_flags.json)
- The large net financing cash outflows (‑$11.06 billion FY 2025 and ‑$6.81 billion quarter) and missing long‑term debt data hide the true leverage position. **Scenario.** [Source E010](facts.json) · [Source E018](facts.json) · [Source E035](financial_flags.json)

### What could change

- Acquisition payments of $1.56 billion in the nine‑month period ending 28 Aug 2026 will further draw down cash balances. **Scenario.** [Source E019](facts.json)
- If Adobe must refinance any undisclosed debt as Treasury yields rise (2‑yr 4.86 % and 10‑yr 5.08 % on 3 Dec 2026), higher borrowing costs could strain cash flow. **Scenario.**

### What we still need to know

- What is the amount of non‑current long‑term debt (if any) as of 28 Nov 2025 and 28 Aug 2026?
- What are the maturities, interest rates and covenant terms of any existing debt that may need refinancing in the next 12‑24 months?
- What are the expected revenue and cash‑flow contributions from the multi‑year AI partnership with Disney?

---

## Simulated rival CFO

*The skeptical case: what could weaken its position.*

### In plain English

Cash on hand fell from $5.431 bn as of 2025‑11‑28 to $4.359 bn as of 2026‑08‑28, a decline of $1.072 bn (‑19.7%). [Source E004](facts.json) · [Source E012](facts.json) · [Source E041](financial_flags.json)

### What supports this view

- Net financing cash flow was –$6.814 bn for the nine‑month period 2025‑11‑29 to 2026‑08‑28, indicating large cash outflows for debt‑related activities, share repurchases or other financing uses. [Source E018](facts.json) · [Source E010](facts.json)
- Acquisition payments net of cash acquired totaled $1.56 bn during the same nine‑month period, further draining cash. [Source E019](facts.json) · [Source E011](facts.json)
- The company’s defined long‑term debt is not disclosed; the financial‑flags file flags “Rising debt (defined coverage)” as insufficient evidence because prior‑period debt values are missing. **Unverifiable.** [Source E035](financial_flags.json)

### What this view questions

- Interest‑coverage of 33× is based on accounting operating income ($8.706 bn) rather than cash‑generated earnings; with cash declining and large financing outflows, the high ratio may overstate Adobe’s ability to meet interest in a cash‑tight environment. [Source E005](facts.json) · [Source E006](facts.json)
- The bullish view that Microsoft’s licensing scrutiny will benefit Adobe assumes regulatory outcomes that could open cloud markets to competitors, but the actual impact on Adobe’s subscription growth is uncertain. **Scenario.**

### What could change

- Rising Treasury yields (2‑yr 4.86 % and 10‑yr 5.08 % as of early Dec 2026) could increase the cost of refinancing any undisclosed debt, pressuring cash flow. **Scenario.**
- The $150 million DOJ settlement (cash component $75 m) will reduce cash reserves and may entail additional compliance costs, adding near‑term liquidity pressure. **Scenario.**
- If the Disney AI alliance fails to generate the expected premium pricing, Adobe may miss a key growth catalyst that investors are counting on. **Scenario.**
- The performance‑share program ties large equity awards to share‑price and sales growth; if targets are missed, cash payouts could rise while equity dilution may affect market perception. **Scenario.**
- Potential regulatory actions on Microsoft or EU SAP could reshape the competitive landscape, but their net effect on Adobe’s revenue mix is unclear. **Scenario.**
- Continued high financing cash outflows suggest Adobe may be using cash for share buybacks or debt repayment; if debt levels are larger than disclosed, future cash requirements could increase. **Scenario.**
- Operating cash flow, while strong, may be partially offset by increased working‑capital needs as subscription base expands, a factor not captured in the current cash‑flow‑less‑capex metric. **Scenario.**
- The ongoing AI development spend (not disclosed) could rise sharply, pressuring margins and cash if revenue does not keep pace. **Scenario.**
- If Adobe’s acquisition strategy accelerates, additional purchase‑price cash outflows could further erode the cash cushion. **Scenario.**
- Any adverse change in foreign‑exchange rates (USD strength) could reduce the dollar value of overseas cash and earnings, affecting overall liquidity. **Scenario.**
- Potential covenant breaches could arise if cash‑flow‑less‑capex declines, though covenant details are not publicly disclosed. **Scenario.**
- The market’s current BBB‑spread (117 bp) could widen sharply if cash declines continue, raising borrowing costs. **Scenario.**
- Future macro‑economic slowdown could curb subscription renewal rates, reducing operating cash flow. **Scenario.**
- Upcoming regulatory decisions on Microsoft’s licensing may reduce competitive barriers for Adobe, but could also trigger antitrust scrutiny on Adobe’s own subscription contracts. **Scenario.**
- Adobe’s heavy reliance on cloud‑infrastructure providers (AWS, Azure, GCP) means any price hikes from those vendors would increase operating costs. **Scenario.**
- If the AI partnership with Disney leads to joint marketing spend, cash outflow could increase before any revenue benefit materializes. **Scenario.**
- Potential share‑repurchase programs could further shrink cash balances. **Scenario.**

### What we still need to know

- What is the total amount and maturity profile of Adobe’s defined long‑term debt (both current and non‑current), given the missing data in the filings? (evidence gap – no long‑term‑debt figures are present in the catalog) (kind: unresolved_question)
- How much incremental revenue and cash flow will the multi‑year AI partnership with Disney generate, since the filing disclosed no financial terms? (evidence gap – partnership terms not disclosed) (kind: unresolved_question)
- What are the cash requirements and timing of Adobe’s performance‑share program and the $150 million DOJ settlement, and how might they affect liquidity in FY 2027? (evidence gap – settlement amount and program cash impact not in the catalog) (kind: unresolved_question)

---

## Credit Review Judge

*The judge weighs both arguments and explains what matters most.*

**Some claims in this perspective need source checks. Treat marked claims as unverified.**

### In plain English

Adobe’s operating cash flow comfortably exceeds capital spending and its interest‑coverage ratios are high, but a falling cash balance and absent debt disclosures leave its near‑term liquidity uncertain. **Source check failed; unverified.** missing or invalid saved-source reference or exact quote.

### What supports this view

- Cash and cash equivalents fell from $5.43 bn on 28 Nov 2025 to $4.36 bn on 28 Aug 2026. [Source E004](facts.json) · [Source E012](facts.json)
- Operating cash flow exceeded capital spending by $9.85 bn for FY 2025 (10‑K period). **Source check failed; unverified.** dollar amount $9.85bn is not present in the cited passage. [Source E007](facts.json) · [Source E008](facts.json)
- Operating cash flow exceeded capital spending by $7.47 bn for the nine‑month period ending 28 Aug 2026 (10‑Q period). **Source check failed; unverified.** dollar amount $7.47bn is not present in the cited passage. [Source E015](facts.json) · [Source E016](facts.json)
- Interest‑coverage was 33.1× in FY 2025 (operating income $8.706 bn ÷ interest $263 m) and 35.7× in the most recent quarter (operating income $2.354 bn ÷ interest $66 m). [Source E005](facts.json) · [Source E006](facts.json) · [Source E013](facts.json) · [Source E014](facts.json)

### What this view questions

- Cash has declined sharply – $2.182 bn from 29 Nov 2024 to 28 Nov 2025 and a further $1.072 bn to 28 Aug 2026 – eroding the liquidity cushion. [Source E034](financial_flags.json) · [Source E041](financial_flags.json)
- The filings show $0 current debt (E003) but provide no figures for non‑current long‑term debt; large net financing cash outflows (‑$11.06 bn FY 2025 and ‑$6.814 bn nine‑month) suggest undisclosed liabilities, preventing a clear view of leverage. [Source E003](facts.json) · [Source E010](facts.json) · [Source E018](facts.json) · [Source E035](financial_flags.json)

### What could change

- Acquisition payments of $1.56 bn in the nine‑month period ending 28 Aug 2026 will further reduce cash balances. **Scenario.** [Source E019](facts.json)
- If Adobe holds undisclosed non‑current debt, refinancing it while 2‑yr Treasury yields are 4.86 % (and 10‑yr yields 5.08 %) could increase borrowing costs and strain liquidity. **Scenario.**

### What we still need to know

- What is the amount of non‑current long‑term debt (if any) as of 28 Nov 2025 and 28 Aug 2026?
- What are the maturities, interest rates and covenant terms of any existing debt that may need refinancing in the next 12‑24 months?
- What are the expected revenue and cash‑flow contributions from the multi‑year AI partnership with Disney?

---

[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)
