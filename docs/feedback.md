Hello Shlok,

Thanks for sending these over. I'll talk first about the presentation then about more the content of it.

For the presentation structure itself, right now both reports look like the desk's working file, not something people can follow intuitively in one sitting. 



&nbsp;

TASK 1;-

**Status:** Not yet addressed in this work. The SCQR presentation structure and linked, investor-friendly HTML reports remain to be built for both desks.

I would structure the report and the talk like a case competition deck using for example an SCQR McKinsey framework.

Situation: one sentence on the company.

Complication: one sentence about the tension in the numbers.

Question: the client's question; an example from a different context would be "How can Riverview treat patients faster during the evening rush, within its $3M budget and 18-month deadline?" You did good for your question for the credit report. 

Resolution: your view in one sentance.

Arguably the SCQR is the most important part of a presentation in general just because it sets the foundation for what you will dive into deeper following it. I would say to lead with the answer and what your final say is and everything that proves the answer belongs in following sections, briefly, and in depth parts would belong in an appendix. For example, the equity report currently opens with the filing list and a 34-row verification table before the company name. Also, have that live demo example in a new tab so you can show it.



 

My (Shlok) opinion - we should fix the report md file (for both the equity and credit desk) based on the feedback but for the specific SCQR and having and more intuitive view, every report md file should give a link to an html form of teh report that has teh SCQR and is more suitable for teh common investor and explaisn everythig better, basically, the reoprt md file becomes like an appendix to teh html but not really... like the html only has teh clean parts of te reoprt



&nbsp;

&nbsp;

TASK 2;-

I took a look at your code and saw that most of the "not known" and "unavailable" gaps are code fixes; I remember you mentioned it could be the model but looks like it is the code because the worksheet ignores the XBRL facts you already saved, the Hold loses its deciding metric when the Advisor adds text after the key, and the reader picks an empty tag for long-term debt and the SG&amp;A line for quarter revenue. Fix those first; they are small and low risk. Separately, your desk downloads the full 10-K, but the keyword excerpt passes only about a tenth of its lines to the roles and almost none of the financial statements. The headline numbers still get through from the XBRL facts, so this is not what causes the gaps above, but it is why the roles could not catch something like the missing debt figure.

**Status (December 6, 2026):** Tested Macy's, NVDA, and RKLB. Macy's worksheet now reads saved earnings and capital spending, the verified Hold retains its deciding metric, and the reader selects a populated debt tag and the correct quarterly revenue row. Dated statement headers and NVDA's revenue wording are supported. Yahoo Finance provides clearly labeled fallback prices and basic share counts when the main readers cannot establish them. RKLB's run used the price fallback and passed the final hook; its updated worksheet also reads the dated basic share count from its 10-Q. Focused tests passed.

**Still open:** The authorized fallback uses a clearly labelled historical quarterly diluted EPS share count when the filing reconciliation is unambiguous. A full Macy's run calculated estimated per-share values and passed the final hook; a later worksheet also passed the numeric guard. Its pre-release view remains uncomputed because the relevant 10-Q was filed after the release. RKLB's saved 2025 earnings, depreciation and capital spending now extract correctly; a fresh end-to-end RKLB worksheet has not yet been run. The verified LSEG reader requires listing and exchange evidence; the Yahoo fallback is not exchange-verified. See [price-data.md](price-data.md). The section-by-section workflow is now implemented under Task 5, with the limits noted there.



&nbsp;

&nbsp;

TASK 3;-

**Status (December 6, 2026):** The latest Macy's run completed and passed its final hook. It includes annual debt-to-equity, the latest-quarter revenue, year-over-year quarterly revenue growth, GAAP diluted EPS, the correct quarter end, numeric margin commentary, the 1.2% to 1.6% outlook and Financial Datasets matches. The outlook and quarterly figures have correct delivered-report line references. The non-spinoff prompt and false debt-absence issue were addressed. Focused tests passed.

**Still open:** A full Macy's run verified debt-to-equity, the outlook Insight, and the quarterly rows. Other unsupported claims were removed and remain listed in the audit for review. News interpretation is model-generated and its claims are not independently verified. The outlook and quarter readers support limited filing layouts. The diluted-share fallback passed a later full-run hook; its pre-release view remains uncomputed where no eligible earlier count is available.

 

For the equity report (Macy's), there were some errors I found. The worksheet never reaches a view. It lists earnings, capital spending and shares as "not known" and the view as "not computed", yet the same report has net income of $642M, capex of $373M and diluted EPS of $2.32 in its own table. The Hold is then not tied to anything, and the report itself says "Deciding metric unavailable." The report also contradicts itself in two places: the Valuation Insights section exists but the audit appendix says it is missing, and the worksheet judges "whether the spinoff is cheap" for a company that is not a spinoff. The 1.2% to 1.6% outlook is correct, but your verifier marks it "wrong" because a quote was not word-for-word. "Wrong" should mean the number differs from the filing, so fix the mark and keep the Insight. "Lack of disclosed long-term debt" is listed as a company risk, but the 10-K shows long-term debt on the balance sheet and your reader picked an empty XBRL tag. The text also says the third quarter ends in early December, which is the release date; the quarter ended October 31. The verification table's line numbers do not match the lines of the delivered report, so nobody can follow a mark back to its claim. The Financial Datasets cross-check found matches for the current year, but the report only prints what did not match, so it looks like it checked nothing. The valuation prose avoids digits entirely ("the margin is described as modest"), which reads as empty. Your Macy's report states 7 of the 11 core claims on the audit checklist. It is missing debt to equity, the latest quarter's revenue, that quarter's growth against the same quarter last year, and the quarter's GAAP diluted EPS. All four are in the filings your desk saved, so an audit would mark them missing. The quarter EPS is the easiest one: your draft had the correct $0.06 and your own verifier removed it. What you did well is that every strategy claim carries a verbatim filing line, and the calculated metrics are consistent with each other.



&nbsp;

&nbsp;

TASK 4;-

**Status (December 6, 2026):** A fresh Cadre run as of December 3 shows the latest 10-Q versus 10-K cash and defined-debt flags, plus sourced year-to-date operating, investing, acquisition, financing, and debt cash flows. The question renderer filters JSON fragments and can recover a question from a JSON object; the fresh report has no matching raw fragments. Focused tests passed.

**Oracle check:** A full ORCL run as of December 6 found Oracle uses notes-and-loans tags for its debt balance. The reader now compares matching current and noncurrent notes and loans across the 10-K and 10-Q; the new report shows both cash and debt comparisons and no matching raw JSON fragments. The simulated rival and judge still have source-reference errors.

**Still open:** The three-perspective review reports source-reference errors and is marked incomplete; review its marked claims before presentation. Cash-flow components are context and may not fully reconcile to balance-sheet changes. The most recent small renderer and debt-proceeds calculation changes passed focused tests after the full run and have not yet been checked in another full report.

Errors to fix that I found in the credit report (Cadre) is there is a rendering bug for the 'What we still need to know' section and has about 100 lines of raw JSON fragments (kind: unresolved\_question, evidence\_id, text). I know that this is not the final version, but before presenting I would fix all the unpresentable issues. Also, your flags only look at annual figures from 2024 and 2025 but there is something interesting between the 2025 10-k until now. Between the 10-K (December 31, 2025) and the latest 10-Q (September 30, 2026), cash fell from $122.9M to $63.9M and debt rose from $307.3M to $369.5M. Your report already reads the latest 10-Qs, so I would figure out why it doesn't show that and add the latest 10-Q to the flags and explore what drove that.



&nbsp;

&nbsp;

TASK 5;-

**Status (December 6, 2026):** The equity desk splits the 10-K into Items 1, 1A, 7 and 8 and analyzes them in separate calls, with at most two running at once. The Research Analyst merges the section evidence; the Financial Analyst receives it too. The Advisor receives the analyst outputs, calculations, and only cited filing lines with nearby context. A full Macy's run returned claims from all four items, checked their retained quotes against the saved filing, and passed the final hook. Focused tests passed.

**Limits:** Some model claims were omitted because their quotes or lines could not be matched; matching a quote does not prove its interpretation. Missing or oversized sections and failed calls are reported as gaps; each item is capped at 200,000 characters. Companies without a 10-K use the interim filing path. The final gap-propagation and cited-line priority safeguards passed focused tests after the full run started and have not had a separate full run.

Split the 10-K by section (Item 1 business, Item 1A risks, Item 7 MD&amp;A, Item 8 statements) and send each as its own call that returns sourced claims with line numbers.

Run those section calls at the same time, two or three at once to start, then merge the claims in one final call.

You currently have the Research Analyst and the Financial Analyst each read the full 10-K excerpt, then another Advisor model that reads that same excerpt again on top of both analysts' outputs. Give the Advisor only the lines the analysts cited, plus a few lines around each, so it weighs their evidence instead of re-reading the filing. Your verifier already builds that kind of excerpt with cited_excerpts, so you can reuse it.



&nbsp;

&nbsp;

Best,

TA


