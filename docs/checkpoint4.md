# Team 3 Equity Research Desk: Product Manual

> **Final version - December 12, 2026.** First submitted for Checkpoint 4 on December 3, 2026. Entries 6 to 10 of the decision log (Section 6) are new in this version. 

**Checkpoint 4 contents (Grading page: "the desk as it runs from its README, the product manual's tables so far, the client paragraph and the decision log, and a roles section"):**

| Required item | Where |
|---|---|
| The desk as it runs from its README | [README](../README.md) setup; the run command is in Section 2 |
| The product manual's tables so far | Section 3 (live record), Section 4 (source reviews), Section 5 (views), Section 6 (what the join changed) |
| The client paragraph | Section 1 |
| The decision log | Section 6 |
| Roles, each member in their own words | Section 7 |




## 1. The question and the client

**The question (the same for every team):** Can an AI research desk that our team built read any company's filings and its earnings release correctly, serve one client's decision, and prove it live?

**The client:** an investor who wants absolute return (the Week 4 client). The desk gives a view on each report: the value is **more than** or **less than** the price, with the evidence. Section 5 compares these views with what the price did after the report.

Our client is an individual investor who wants an absolute return. The client does not want to beat an index or the market; the client asks one question about each company: is the stock worth more or less than today's price? The client has a medium to long term time horizon and a moderate level of risk tolerance. The client reads a report soon after a company files its earnings release, and wants a Buy, Hold or Sell view with the deciding number, a dated price and the evidence behind it. A low-case value shows the downside if growth slows, cash flow disappoints or the discount rate rises. When the desk does not have a dated price or a complete input, the client wants the desk to say so and label the view provisional, not guess. This client would change a Buy view if the price rose without better business results, or if new results made the cash-flow forecast look too optimistic.

**What the team owns:** the spinoff factor check ([protocol](factor_check_protocol.md)). Extra features include the [credit review](../credit_desk.py), the [macro and news assessment](../equity_desk/macro_news.py), and [financial red flags](financial_red_flags.md).



## 2. How the desk works

After completing the [README setup](../README.md), run a ticker in Windows Command Prompt:

```cmd
.venv\Scripts\python.exe one_desk.py MSFT
```

Replace `MSFT` with the ticker. Use `one_desk.py MSFT --include-credit` to append the credit review, or start `.venv\Scripts\python.exe desk_ui.py` and choose Equity research, Credit Desk, or Equity + Credit Desk. The browser displays the saved report at `http://127.0.0.1:8765/`. Setup, other operating systems and required credentials are in the [README](../README.md).

```mermaid
flowchart TD
    T["Ticker (one command or the browser page)"] --> S["Spinoff seeker skill<br/>(latest saved registry, if any)"]
    T --> D["SEC data steps (tools)<br/>10-K, earnings release 8-K Ex. 99.1,<br/>XBRL facts, peer facts, calculator"]
    D --> R["Research Analyst<br/>sourced claims, exact quotes + line numbers"]
    D --> F["Financial Analyst<br/>drivers; a number only with its cited filing line"]
    D --> A["Investment Advisor<br/>recommendation, thesis, risks"]
    R --> MR["Strategy Manager review<br/>(one revision per role)"]
    F --> MR
    A --> MR
    MR --> V["Verifier<br/>marks each claim Correct / Unsupported / Wrong<br/>against the saved filing lines"]
    V --> W["Worksheet skill<br/>valuation inputs, low case, view"]
    S --> W
    W --> H["Hook (worksheet guard)<br/>checks marked worksheet claims"]
    V --> MN["Macro and company / industry news<br/>separately sourced assessment"]
    MN --> H
    H --> O["final_report.md + run.json<br/>in one_desk_runs/&lt;TICKER&gt;_&lt;time&gt;/"]
```

**Where the parts join (Week 5):**


| Join                    | What passes across it                                                                                                                 |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| Data steps → agent team | Line-numbered filing text, XBRL facts, peer facts, calculator results                                                                 |
| Agent team → Verifier   | The draft report and the saved facts; the Verifier checks each claim against the filing lines                                         |
| Verifier → worksheet    | The verified report; the worksheet adds the valuation inputs and the view                                                             |
| Seeker → worksheet      | The spinoff registry, when a saved registry exists                                                                                    |
| Worksheet → hook        | The hook checks that the final report holds the verified report and the same worksheet view, and that each marked number has a source |


The Strategy Manager reviews the three specialist outputs after they run and can request one revision per role; it does not precede them as a planning step in the current flow. The macro/news assessment is added after the team report and is not checked by the team verifier. The optional Credit Desk has separate evidence and simulated perspectives. See [flow details](DESK_FLOW.md).

**Limits that a client must know:**

- The hook checks **selected** claims. It does not prove that every claim is correct.
- Automatic price inputs are not guaranteed. The worksheet can use dated LSEG-backed bars when its source requirements are met, but missing or unverified prices leave the view not computed. The saved HPE and WMT runs lacked an eligible price; NVDA, HD and DLTR required subsequent source work. Do not treat these historical runs as proof of current live-price access.
- The desk uses the configured model provider. A slow or failed call can stop the run; the five failed CRM attempts and later successful run in Section 3 show this risk. A completed run and a passed hook do not establish report accuracy.



## 3. The live record

Rule: in each of Weeks 4 to 7, a report on a company that filed that week, committed and pushed within 24 hours of the EDGAR "Accepted" time. All times are Eastern.


| Week             | Member | Company and filing                            | EDGAR Accepted      | First commit that holds the report | Hours  | Inside 24 h? |
| ---------------- | ------ | --------------------------------------------- | ------------------- | ---------------------------------- | ------ | ------------ |
| 4 (Nov 9–15)     | Shlok  | TTWO, earnings 8-K                            | Nov 9, 4:10:58 PM   | 080ebba, Nov 14, 2:56:50 AM        | \~107  | No           |
| 4                | Sam    | Sagard Private Income Fund, Form D            | Nov 10, 4:17:15 PM  | 41611e7, Nov 14, 6:53:22 PM        | \~98.6 | No           |
| 4                | Ryan   | LCID, Form 4                                  | Nov 13, 4:10:11 PM  | 41611e7, Nov 14, 6:53:22 PM        | \~26.7 | No           |
| 5 (Nov 16–22)    | Shlok  | TSN, earnings 8-K 0000100493-26-000077        | Nov 16, 7:41:53 AM  | da44970, Nov 17, 9:05:49 PM        | \~37.4 | No           |
| 5                | Shlok  | NVDA, earnings 8-K 0001045810-26-000088       | Nov 17, 4:20:51 PM  | da44970, Nov 17, 9:05:49 PM        | \~4.7  | Yes          |
| 5                | Shlok  | HD, earnings 8-K 0000354950-26-000184         | Nov 17, 6:18:03 AM  | da44970, Nov 17, 9:05:49 PM        | \~14.8 | Yes          |
| 5                | Sam    | WMT, earnings 8-K 0000104169-26-000168        | Nov 19, 6:58:52 AM  | d277b85, Nov 19, 9:41:13 PM        | \~14.7 | Yes          |
| 6 (Nov 23–29)    | Ryan   | HPE, earnings 8-K 0001645590-26-000097        | Nov 23, 4:12:08 PM  | 89c7f94, Nov 23, 5:25:23 PM        | \~1.2  | Yes          |
| 6                | Shlok  | DLTR, earnings 8-K 0000935703-26-000136       | Nov 24, 6:30:42 AM  | dedc2a9, Nov 24, 8:21:02 PM        | \~13.8 | Yes          |
| 6                | Ryan   | LEDS, 8-K 0001193125-26-479475                | Nov 27, 10:30:57 AM | 083f582, Nov 27, 5:13:51 PM        | \~6.7  | Yes          |
| 7 (Nov 30–Dec 6) | Ryan   | RBRK, earnings 8-K 0001943896-26-000063       | Nov 30, 4:09:11 PM  | 200a360, Dec 1, 8:49:05 AM         | \~16.7 | Yes          |
| 7                | Ryan   | CPRT, earnings 8-K 0001193125-26-482831       | Dec 1, 6:30:40 AM   | 22b2fb9, Dec 1, 8:59:18 AM         | \~2.5  | Yes          |
| 7                | Ryan   | MRVL, earnings 8-K 0001104659-26-133339       | Dec 1, 4:06:11 PM   | fb46d1f, Dec 1, 4:51:15 PM         | \~0.8  | Yes          |
| 7                | Shlok  | M (Macy's), earnings 8-K 0001628280-26-076604 | Dec 2, 7:04:48 AM   | 905b8cd, Dec 2, 5:34:38 PM         | \~10.5 | Yes          |
| 7                | Ryan   | CRM, earnings 8-K 0001108524-26-000258        | Dec 2, 4:06:37 PM   | a0bfea3, Dec 2, 6:30:23 PM         | \~2.4  | Yes          |


**Weeks inside the window so far:** Weeks 5, 6 and 7 (3 of 4). Week 4 has no report inside the window. The "ran live" gate needs 3 of Weeks 4–7, so the gate is met. Week 7 ends Sun. Dec 6; add any later Week 7 report before the final submission.

**Verifier marks on the Week 7 reports** (from each run's `team/verifier_output.json`): RBRK 21 Correct, 14 Unsupported, 0 Wrong; CPRT 16, 19, 0; MRVL 20, 8, 2; M 19, 13, 2; CRM 24, 21, 0. The 2 Wrong marks on MRVL cite "lines 172, 23"; PR #3 does not read a plural "lines N, M" citation, so these marks may be Verifier false alarms. Check them by hand.

**Notes:**

- For NVDA and HD, the first commit is the original run in `one_desk_runs/` (da44970). The copy under `runs/live/` came later (1fbfa81, Nov 22). The time above uses the original commit.
- No partner team ran NVDA or HD (the professor dropped the partner run). The `run.json` of both team runs shows that they ran on Shlok's machine. The NVDA copy is in the folder `runs/live/.../Ryan_NVDA`, but the run in it is Shlok's. Shlok confirmed that he ran HD.
- Ryan also ran NVDA separately with his own desk (Nov 17, 5:15:56 PM) and committed it to his own repository (ee5f41a, 5:16:16 PM, about 55 minutes after filing). That run is not in the team repository, so this table does not count it.
- The CPRT run used the revenue-tag fix in PR #6 (`RevenueFromContractWithCustomerIncludingAssessedTax`). Without it, the desk stopped: Copart's latest revenue fact under the older tags ends 2018-07-31. PR #6 was merged into main on Dec. 3 (6fcbfcc).
- On Dec 2, five CRM runs (4:50 PM to 6:13 PM) stopped with a Purdue model timeout (180 s). The sixth run, at 6:23 PM, passed.
- GEV and SOLV are spinoff worksheets, not reports on a filing from that week. They are not in this table.
- Sources: [checkpoint3.md](checkpoint3.md#live-record-so-far) and the Git log.



## 4. Source reviews and ready check

These are reviews of selected flagged claims in two live reports. They are not complete independent audits of every claim or of investment recommendations. The original verifier outputs are preserved.


| Report              | Claims checked                                                                                     | Errors and corrections                                                                                                                                                           | Missing or unresolved                                                                                                                                         | Review file                                                                                                                                                           |
| ------------------- | -------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TSN, Nov. 16 filing | The saved review maps 2 Wrong and 13 Unsupported marks from the original draft to filing evidence. | The review removed an incorrect claim that capital-spending guidance was not quantified; the release gives $1.1-$1.4 billion for FY2027. Other claims were narrowed or reworded. | The review covers flagged claims, not every report claim. The source-reviewed view was late.                                                                  | [TSN source review](../runs/live/Week%2011-16to11-22/Shlok_TSN_GEV/source_review.md) and [report](../runs/live/Week%2011-16to11-22/Shlok_TSN_GEV/report.md)           |
| M, Dec. 2 filing    | The saved review addresses the original 2 Wrong and 13 Unsupported marks.                          | The review identifies a truncated guidance quote, an incorrect quarter description, and an overly broad claim about debt disclosure.                                             | Seven underlying quote mismatches associated with research identifiers remain unresolved. The later valuation comparison was prepared after the market close. | [M source review](../runs/live/Week%2011-30to12-6/Shlok_M/source_review.md) and [valuation review](../runs/live/Week%2011-30to12-6/Shlok_M/valuation_input_review.md) |


**Why these two:** They are saved team live runs with preserved source-review files. TSN shows a material correction and a late view; M shows unresolved citation issues and a view assembled after the price reaction. They do not replace the two full manual audits if the course requires those audits.

**Ready check:** Sam's November 28 MSFT fresh-clone run exited 0, but installation and setup were assisted. It is not an unassisted ready pass. The report and the earlier Windows failure are linked in [audits.md](audits.md). An unassisted ready check remains outstanding.



## 5. What the desk told the client

These are course-model comparisons, not proof that the stocks were mispriced. A view assembled after the first post-filing close is not a pre-reaction prediction.


| Report                        | View and low-case comparison                                                                             | Timing and later price evidence                                                                                                                                                                                                                                                                                          |
| ----------------------------- | -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| NVDA                          | Less than price; margin of safety -69.04% against the USD 155.46 close on Nov. 17.                       | The reviewed worksheet uses a dated close and added inputs. The later outcome has not been independently established here. [Comparison](../one_desk_runs/NVDA_2026-11-17_17-58-48_452442_-0500/team/lab09_three_column_comparison.md).                                                                                   |
| HD                            | Less than price; low case USD 146.57 versus USD 347.51 on Nov. 16, a -57.82% margin.                     | Pre-release close; later outcome not established here. LSEG volume was not reconciled to consolidated volume. [Reviewed worksheet](../one_desk_runs/HD_2026-11-17_18-02-41_505834_-0500/team/worksheet-reviewed-20261117.md).                                                                                            |
| TSN                           | Less than price; low case USD 30.54 versus USD 58.82 on Nov. 13, a -48.08% margin.                       | The view was recorded Nov. 17, after the first post-filing close of USD 63.95 on Nov. 16 and outside 24 hours. [Source-reviewed report](../runs/live/Week%2011-16to11-22/Shlok_TSN_GEV/report.md).                                                                                                                       |
| DLTR                          | Low case below price; USD 69.24 versus USD 139.10 pre-release close, a -50.22% margin.                   | The view was recorded after the first post-filing close; no later outcome is established here. [Report](../runs/live/Week%2011-23to11-29/Shlok_DLTR_SOLV/report.md).                                                                                                                                                     |
| M                             | Subsequent comparison: more than price; low case USD 47.21 versus USD 24.84 on Dec. 1, a +90.04% margin. | The comparison was assembled after the first post-filing close of USD 20.97 on Dec. 2. The recorded reaction was -15.58%; the user-supplied LSEG prices lack an independent exchange comparison. This is not a pre-reaction test. [Valuation review](../runs/live/Week%2011-30to12-6/Shlok_M/valuation_input_review.md). |
| WMT, HPE, LEDS, LCID and TTWO | Not computed in the cited saved runs.                                                                    | A missing dated price or other required input prevents a price-based view. See the [live record](checkpoint3.md#live-record-so-far).                                                                                                                                                                                     |


**Hit rate and base rate:** Not calculated. Comparable, independently sourced outcome windows and a defined base rate have not been assembled. The listed comparisons differ in timing and cannot be treated as a common pre-reaction sample.

**What four weeks can show:** The record shows whether selected workflows ran, when reports and views were recorded, and which claims need review. The small, incomplete and mixed-timing set cannot establish forecasting skill or outperformance.



## 6. Decision log

The entries record the failure, how the team identified it, the response, and the work that still needs a person.

1. **The Verifier marked correct claims as Wrong.** On the HPE run, the Verifier read citations such as "line 64" and fiscal-year labels as claim numbers, and it did not match a quote when the quote marks were different. We caught it when we replayed the saved Verifier output and read each Wrong mark against the filing. Fix: PR #3 (4fe41bd), with 4 new tests. HPE still has real misquotes, so a fix to the Verifier does not replace a human audit.
2. **The MSFT report had 2 Wrong marks that were quotation defects, not wrong numbers.** Sam found this in the [MSFT findings review](reports/MSFT-findings-review-2026-11-28.md). The Verifier also does not accept forms such as "$92.3 billion" and "30 %", which gives many Unsupported marks. Not fixed yet.
3. **A model timeout lost a live report.** On Nov 24, the WDAY run stopped after a Purdue model call took more than 180 seconds. The run had no retry, and no backup run was started, so the 24-hour window closed. We now start up to 3 runs, about 3 minutes apart, and we act on each run's result at once. We would not delegate the watch on a live run without a person who checks the result.
4. **The desk did not run on Windows.** Sam's first ready-check attempt (Nov 26) stopped with a UnicodeEncodeError. Fix: 852c48c (UTF-8 console output). On macOS, python.org Python had no SSL certificates (fix: certifi, PR #2).
5. **The view is often not computed.** The desk run does not pass dated closes to the worksheet. A person must add the close by hand. The worksheet can accept source-backed dated bars, but the team has not established that every normal run obtains an eligible price. A person must check the source and the saved view; missing prices stay missing.

6. **The report put filing numbers and checks before the answer.** The TA's review (Dec 9) said a client could not find the recommendation, and that failed runs showed raw errors. Fixes: the recommendation first, then the analysis (8ef8c07); failed runs in plain language on the desk page (07fe4c9); no insight placeholders, and dollar amounts in groups (de6071f); a code-built bottom line first in the credit brief, which is not a rating (91059e8); an "At a glance" block first in the equity brief (5408d4b). Shlok then put the same summary at the top of the report, the desk page and the brief (dda7d07).
7. **The first screen did not show that more of the report was below.** After the live demo, the professor and Cinder said that a client sees the summary but cannot tell that the evidence and research are further down. Fix: under the summary, the desk page and the brief now show "N more parts below this summary", with a link to each part that the report has (3515f48). This is a design judgment; a person must still check the first screen of each new report.
8. **The rating triggers printed calculator keys and broken text.** The Advisor sometimes ended a trigger with calculator keys and line numbers, for example "— operating_margin_percent and revenue_growth_percent and EX-99.1 line 27". First fix: plain measure names (a626f50). The Dec 11 CRM run still showed "...revenue growth and." on the first screen, and two triggers could run together with no period. Fixes: 8e1707e and e70733b. The triggers are the Advisor's judgment and the Verifier does not check them: in the Dec 11 CRM run, one trigger says "Upgrade to Buy if free cash flow turns positive", but free cash flow is already positive. A person must read the triggers.
9. **The client could not see the company's longer history.** Shlok asked for five years of 10-K data and an AI analysis of it. We did this in two steps so that no unchecked number reaches the client. Step 1: a five-year table built only by code from SEC company facts, with its sources and XBRL tags, and "not reported" for a missing value (5eba987). We checked 37 values against the Macy's, TOL and CRM 10-K text. Step 2: a short AI trend note above the table; code checks every number in it against the table (e2d0821). After the team's review, a wrong number gets one retry, then only the sentence with the wrong number is removed (not the whole note), and the note ends with a "Missing data" line that code writes. Limits: code checks the numbers, not words such as "steadily"; capital spending counts property and equipment only.
10. **The trend note left out a year that broke the trend.** In the Dec 11 CRM run, the note said that net income grew from $1,444.0 million to $7,457.0 million, but it did not name the drop to $208.0 million in the fiscal year ended 2023-01-31. Every number was correct, so the number check passed. Fix: the model must name a year that breaks the trend (bbdd0ef). A person must still read the note against the table.

**What the join changed (Week 5, NVDA):** the release figures did not change in the join. The differences were the completed valuation inputs, the operating-margin review and the computed view. Full table: [lab09_three_column_comparison.md](../one_desk_runs/NVDA_2026-11-17_17-58-48_452442_-0500/team/lab09_three_column_comparison.md).


| Claim                            | Parts alone       | Joined result                                     |
| -------------------------------- | ----------------- | ------------------------------------------------- |
| Q3 FY2027 revenue $115.8 billion | Same              | Same, with quarter and source tied to the release |
| FY2026 operating margin 60.38%   | Marked unverified | Calculated in the worksheet                       |
| Live view                        | Not computed      | Less than price                                   |




## 7. Roles

One paragraph per member, **written by that member**.

**Shlok:** My role included building the Credit Risk Desk as an extra feature and running the HD live report. I built the credit desk to examine whether a company can meet its financial obligations, adding a credit perspective to the equity team's investment analysis. The desk collects dated SEC filings and financial facts, then calculates available measures such as cash, defined debt, net debt, interest coverage, and operating cash flow less capital spending. It searches for dated issuer-rating evidence and potential distress references, and saves the sources, calculations, and missing inputs with the report. The report also considers macro conditions and company and industry news, and presents three simulated perspectives: the company CFO, a rival CFO, and a credit review judge. The desk can run on its own or alongside the equity desk in the browser. Its purpose is to surface credit strengths, risks, and questions for review; it does not assign an official rating or establish that the company can meet future obligations. For the live record, I ran the HD report, which was committed about 14.8 hours after its earnings filing was accepted.

**Sam:** My role was the live record, the ready check from a fresh clone, and the financial red flags feature. For Week 5, I ran and committed the Walmart earnings report inside the 24-hour window, about 14.7 hours after the EDGAR Accepted time (d277b85), and I updated the Checkpoint 3 live record (fabb883). I added a test that shows the intermediate factor groups leave the spinoff factor check's primary comparison unchanged (0bacd57). When I ran the desk on Windows, it stopped with a UnicodeEncodeError; I fixed the console output in One Desk (852c48c), and Ryan reproduced the failure and reviewed the fix. On Nov. 28, I ran the MSFT ready check from a fresh clone on my own machine; I needed help to run it, so it is recorded as an assisted attempt (49a814e, ee80a52). In my review of the MSFT findings (3320103), I found that the report's 2 Wrong marks were quotation defects, not wrong numbers, and that the Verifier at that time rejected formats such as "$92.3 billion" and "30 %". I also added the financial red flags to the desk reports, with a source for each flag (8ff7353).

**Ryan:** My role was the worksheet, its hook, and the checks that show a saved run is correct. I made the desk run from the README on macOS and Linux (PR #2): I added the SSL certificate fix and changed the worksheet so that a filing number it cannot read is recorded as "not known" and the desk finishes, in place of stopping. I also made the worksheet accept a "(thousands)" statement scale (417eb99, f51bde9). For the live record, I ran and committed two Week 6 reports inside the 24-hour window: HPE, 1 hour 13 minutes after the EDGAR Accepted time (89c7f94), and LEDS, about 6.7 hours after (083f582). I also lost one: my WDAY run on Nov. 24 stopped on a model timeout, and I did not start a backup run before the window closed. After the HPE run showed 11 Wrong marks, I replayed the saved Verifier output and found that many were false alarms: the Verifier read citations such as "line 64" and fiscal-year labels as claim numbers, and it rejected quotes with different quote marks. I fixed this in PR #3 (4fe41bd) with four new tests; HPE still has real misquotes, which a human audit must catch. I also reviewed Sam's Windows Unicode fix (852c48c) and reproduced the original failure offline before I agreed it was safe. After Checkpoint 3, I ran four Week 7 reports (RBRK, CPRT, MRVL and CRM: 200a360, 22b2fb9, fb46d1f, a0bfea3), added a review bot that checks pull requests and live-record pushes (PR #7), and wrote the first draft of this manual (d8371d9). From Dec 4 to Dec 9, I fixed the problems that the TA review found. The report now puts the recommendation first, a failed run shows its reason in plain language, the credit brief opens with a bottom line that code builds, and the Advisor says why it chose its rating and what would change it. I also rewrote the three role prompts in ASD-STE100 style. On Dec 11, after the demo, I added the row that shows what is below the summary, as the professor asked. I also added a five-year table that code builds from SEC data, and an AI trend note in which code checks every number, with Shlok's two rules for that note. On Dec 12, I added a retry for Purdue timeouts and updated the tests, so that all 272 pass. I used Claude Code as a coding assistant for this work; I chose what to fix, checked its output against the filings and the tests, and approved each commit.