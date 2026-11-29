# MSFT findings review - saved evidence only - November 28, 2026

Company: Microsoft (MSFT). Analysis and offline review date: November 28, 2026. This review uses only evidence saved for the November 28 fresh-clone run. It makes no use of later information or new network/model calls.

## Scope and original record

The [successful attempt record](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/attempt/ready-check.json) records tested commit `db9cf6680c446a596c82d53cdbf06a0fe2e9a134`, exit 0, completed Verifier, and passed internal worksheet/final-report validation. The [final report](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/final_report.md) and [Verifier output](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/verifier_output.json) remain unchanged: **26 Correct, 11 Unsupported, 2 Wrong**.

This is a separate offline evidence review, not new model verification or human sign-off. It covers all 2 Wrong and 11 Unsupported marks. It does not validate all 26 Correct marks or the whole investment recommendation. Conclusions below do not overwrite the original marks.

Finding IDs below are 1-based positions in the saved Verifier JSON array. Report line numbers refer to the [original Verifier input report](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/equity_research_report.md), not to line numbers in the assembled final report. The verified/final reports already removed some flagged claims; corrections below are proposals for a separate reviewed revision, not edits to those originals.

## Saved sources and periods

- **K:** [FY2026 10-K, accession 0001193125-26-323660](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt), filed July 29, 2026.
- **Q:** [10-Q, accession 0001193125-26-436133](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-Q_0001193125-26-436133.txt), filed October 28, 2026.
- **E:** [Exhibit 99.1 to earnings 8-K 0001193125-26-436122](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt), released October 28, 2026.
- Filing identities and dates are recorded in [filings.json](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/filings.json) and the original report header. These are saved-source identities; EDGAR was not rechecked.
- E line 9 establishes the quarter ended **September 30, 2026**, compared with the corresponding prior-year quarter: **Q1 FY2027 versus Q1 FY2026**. Amounts below are reported USD billions, except EPS in USD/share; growth rates are reported year-over-year rates, not calculations from rounded amounts. E line 179 says certain prior-period amounts were recast for FY2027 segment changes. Do not mix these growth rates with an unrecast historical series.

## Eight grouped issues covering all 13 marks

### 1. Office competitors - citation error, not a disproved business fact

**Claim:** Office competes with global software vendors, web/mobile application firms, AI-first companies, and local developers. Original **Unsupported**, ID **1**, report line **12**, token shown as an em dash. Reason: quoted text does not match the cited filing line.

**Exact saved evidence:** [K line 226](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L226) is only "Competition". [K line 227](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L227) starts: "Competitors to Office include software and global application vendors, web-based and mobile application companies, AI-first application companies, as well as local application developers."

**Review conclusion:** The content is supported, but the report cites the preceding heading. The citation mark is justified; calling the business fact false would not be justified.

**Smallest proposed correction:** Change the citation from K line 226 to **227**, retaining the actual source sentence or a clearly identified paraphrase.

### 2. Quarterly revenue and growth - two Verifier false alarms

**Claim:** Quarterly revenue was USD **92.3 billion**, up **19%** year over year. Original **Unsupported**, IDs **2, 3**, report line **14**. Both reasons: no semantic mark returned for this number.

**Exact saved evidence:** [E line 11](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L11): "Revenue was $92.3 billion and increased 19%". [E line 9](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L9) supplies the quarter and comparison period.

**Review conclusion:** Both figures, definition, and period are supported. Missing machine-readable semantic matches are not evidence that the release omitted these figures.

**Smallest proposed correction:** If restored in a reviewed revision: "For the quarter ended September 30, 2026 (Q1 FY2027), revenue was USD 92.3 billion, up 19% year over year." Cite E lines 9 and 11. Do not change the saved marks.

### 3. Microsoft Cloud revenue and growth - two Wrong marks misclassify a quotation defect

**Claim:** Microsoft Cloud revenue was USD **63.9 billion**, up **30%** year over year. Original **Wrong**, IDs **4, 5**, report line **15**. Both reasons: quoted text does not match the cited filing line.

**Exact saved evidence:** [E line 70](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L70): "Microsoft Cloud revenue was $63.9 billion and increased 30% (up 31% in constant currency)". [E lines 181-192](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L181) label the September 30, 2026 quarter and Y/Y columns, with 30% reported and 31% constant-currency growth.

**Review conclusion:** Neither flagged figure is a proven factual error. The report added "year-over-year" inside the purported source quote after the closing parenthesis. That phrase is not in line 70, although the table supports the year-over-year interpretation. This is a citation/quotation error and a false alarm as to the amounts.

**Smallest proposed correction:** Remove the added words from the quotation. State the period and year-over-year comparison in the narrative, with E lines 9, 70, and 181-192. Preserve the **31% constant-currency** qualification when quoting that full source sentence.

### 4. Azure growth - one Verifier false alarm

**Claim:** Azure revenue grew **48%** year over year. Original **Unsupported**, ID **6**, report line **16**. Reason: no semantic mark returned for this number.

**Exact saved evidence:** [E line 72](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L72): "Azure revenue increased 48%". [E lines 181-196](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L181) show the quarterly Y/Y definition and Azure's 48% reported and 48% constant-currency rates.

**Review conclusion:** Supported for the stated quarter, subject to the release's recast-comparative qualification. The source calls this Azure revenue; do not silently rename the metric.

**Smallest proposed correction:** Restore only in a separate reviewed revision, with the period and E lines 9, 72, and 181-196. No numeric correction is needed.

### 5. EPS growth - three Verifier false alarms

**Claim:** GAAP diluted EPS USD **4.92/share**, up **32%**; non-GAAP diluted EPS USD **4.89/share**, up **18%**, or **19%** in constant currency. The three growth rates have original **Unsupported** marks, IDs **31, 33, 34**, report line **60**. Reason for each: no semantic mark returned for this number. The EPS amounts are context, not additional flagged marks.

**Exact saved evidence:** [E line 17](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L17): "Diluted earnings per share was $4.92 and increased 32% on a GAAP basis, and was $4.89 and increased 18% (up 19% in constant currency) on a non-GAAP basis". E line 9 supplies the comparison period. [E line 19](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L19) states that non-GAAP results exclude the impact from investments in OpenAI; [E line 95](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L95) explains the adjustment.

**Review conclusion:** All three rates are directly supported. The **19%** rate belongs to **non-GAAP EPS in constant currency**, not to GAAP EPS or reported non-GAAP growth.

**Smallest proposed correction:** Keep or restore the source wording with explicit quarter, USD/share units, GAAP/non-GAAP distinction, constant-currency condition, and the OpenAI-adjustment reference. Do not recompute growth from rounded EPS.

### 6. Shareholder cash returns - one Verifier false alarm

**Claim:** USD **10.2 billion** returned through dividends and repurchases in Q1 FY2027. Original **Unsupported**, ID **35**, report line **68**. Reason: no semantic mark returned for this number.

**Exact saved evidence:** [E line 86](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L86): "Microsoft returned $10.2 billion to shareholders in the form of dividends and share repurchases in the first quarter of fiscal year 2027." [Q line 3343](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-Q_0001193125-26-436133.txt#L3343) independently states the same amount and quarter.

**Review conclusion:** Supported. This is aggregate cash returned to shareholders, not stock total return, a yield, or an investment-performance claim.

**Smallest proposed correction:** No amount change. If restored, cite E line 86 and Q line 3343 and retain Q1 FY2027.

### 7. Infrastructure dependency - supported paraphrase with an altered quotation

**Claim:** Infrastructure capacity depends on land, energy, networking supplies, and servers/components. Original **Unsupported**, ID **36**, report line **69**, token shown as an em dash. Reason: quoted text does not match the cited filing line.

**Exact saved evidence:** [K line 491](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L491) includes: "Our infrastructure capacity depends on the availability of permitted and buildable land, predictable and affordable energy, networking supplies, and servers, including graphics processing units and other components."

**Review conclusion:** The dependency is supported. The report's purported quote omitted **"and affordable"** without identifying an omission. This is a quotation defect, not proof that the dependency was invented.

**Smallest proposed correction:** Restore the exact source sentence, including energy affordability, or use a clearly identified paraphrase. Do not attach an unsupported causal estimate of the impact on margins or growth.

### 8. FY2027 forecast and rollout gaps - two linked marks, unresolved absence claim

**Claims:** Report line **91** says the filing does not provide a FY27 cloud-revenue forecast or next-generation AI-model rollout timeline. Report line **105** repeats these as unaddressed research gaps, along with supply-chain mitigation, gaming advantage, and newer-product impact. Original **Unsupported**, IDs **38, 39**, token **27** in each. Reason: no verifiable filing-line source.

**Exact saved evidence:** [Original report line 91](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/equity_research_report.md#L91) makes the absence claim; [line 105](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/equity_research_report.md#L105) records the broader coverage gap. [E line 88](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_EX-99.1_0001193125-26-436122.txt#L88) says: "Microsoft will provide forward-looking guidance in connection with this quarterly earnings announcement on its earnings conference call and webcast." No conference-call transcript is included in the packaged evidence inventory.

**Review conclusion:** "27" is a fiscal-year label, not a forecast amount. A targeted search of the saved K, Q, and E text did not establish the specific forecast or rollout schedule. That does not prove non-disclosure in all filings or communications. The conference-call content is unavailable in this package. The missing-extraction/coverage limitation is supportable; the blanket absence claim remains **unresolved**. Line 105 is a workflow-gap statement, not an independently false financial forecast.

The broader repeated gap list also needs care: [K line 310](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L310) describes supply-chain resilience measures, including geographic relocation of production, in a device-manufacturing context. [K line 495](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L495) discusses datacenter supply constraints and possible commitments. These do not establish a quantified mitigation result or a GPU-specific plan. [K line 299](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L299) gives management's qualitative gaming-position judgment, not a measured market share. Do not replace "unaddressed by this report" with "not disclosed".

**Smallest proposed correction:** "The saved run did not establish a quantitative FY2027 cloud-revenue forecast or a next-generation AI-model rollout schedule. The release refers readers to conference-call/webcast guidance, which is not included in this package." For line 105: "The report did not resolve the listed research questions; this is a report-coverage limitation, not a finding that the filings contain no relevant discussion." Do not invent a forecast, launch date, or causal conclusion.

## Reconciliation and why the marks differ from source support

- **7 Unsupported marks** (IDs 2, 3, 6, 31, 33, 34, 35): supported figures; machine lookup false alarms.
- **2 Wrong marks** (IDs 4, 5): supported figures with an altered quotation. Citation defect confirmed; numerical-error conclusion not supported.
- **2 Unsupported marks** (IDs 1, 36): citation/quotation defects in supported qualitative statements.
- **2 Unsupported marks** (IDs 38, 39): duplicate/related FY2027 gap wording. A numeric-year token does not prove a financial error; blanket non-disclosure remains unresolved.
- Total: **13 marks = 2 Wrong + 11 Unsupported**, grouped into **8 issues**. No flagged financial figure is shown to be numerically false by this saved-evidence review. This is not a finding that the full report is accurate.

The [raw semantic output](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/verifier_model_output.json) includes supported marks using forms such as "$92.3 billion" and a space before the percent sign. The [retry output](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/verifier_retry_output.json) includes combined EPS values. Read-only inspection of [semantic_lookup](../../equity_desk/desk_verifier.py#L160) shows a strict single-number format that does not accept these billion suffixes, separated percent signs, or combined values. This explains why "no semantic mark" need not mean no source evidence. [check_line_source](../../equity_desk/desk_verifier.py#L205) returns Wrong for a quote mismatch, which explains the Cloud classification. No Verifier code was changed or executed for this review; raw model reasons are not treated as source truth.

## Additional limits and correction boundaries

These observations are outside the 13-mark reconciliation and are not new Verifier marks:

- **Extraction gaps:** the [worksheet](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/worksheet-20261128-201154-777001.md) correctly labels some fields "not established by the automatic reader", but its judgment asks for a future filing to disclose depreciation and diluted shares. The saved K already includes **weighted-average diluted shares**, and a **combined depreciation, amortization, and other** cash-flow adjustment. See [K line 1453](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L1453) and [K line 1649](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/MSFT_10-K_0001193125-26-323660.txt#L1649). Neither automatically supplies the required standalone depreciation definition or a current valuation-date share count. Replace the future-disclosure premise with "inputs were not established by this reader; assess existing disclosures and definitions first." Do not substitute weighted-average diluted shares for current shares outstanding.
- **Unsupported interpretation:** an operating margin alone does not establish fair value or justify the report's **Buy** conclusion. The original recommendation is not endorsed here. Quantified causal, liquidity, or competitive-advantage judgments need their own period-matched evidence and assumptions.
- **Reader versus disclosure:** the worksheet's release revenue is "not known" although E line 11 states it. This is an extraction gap, not a missing company disclosure.
- **Valuation remains not computed:** no owner-cash-flow valuation, margin of safety, live view, or conviction is calculated in this review. Completing one would require verified dated market-price evidence, a justified and dated share-count denominator, compatible financial inputs, and explicit valuation assumptions. Internal worksheet validation does not supply missing market evidence or establish investment merit.
- The optional Financial Datasets cross-check was unavailable; missing research/investment insights and no second Manager semantic review remain in [insight_review_final.json](../audit-evidence/samuel-msft-ready-check-2026-11-28/success/run/team/insight_review_final.json). This review does not complete those reviews.

