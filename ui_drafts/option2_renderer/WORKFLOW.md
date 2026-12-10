# Opt-In Ticker → Desk → Option 2 Workflow

Run from `C:\Users\samue\T3-ui-draft`, on `draft/samuel-equity-ui`:

```powershell
& 'C:\Users\samue\Downloads\Team3\.venv\Scripts\python.exe' -X utf8 -B -u .\option2_run.py MSFT `
  --env 'C:\Users\samue\Downloads\Team3\.env'
```

Replace `MSFT` with the requested ticker. This starts a **fresh analysis** using
the existing desk and configured model. It is not an instant saved-report lookup.
The project `.venv` is reused as a runtime; no package install is required. The
main checkout is not changed. If the draft has no `.env`, the selected existing
settings file is staged privately into this git-ignored draft path only while
the workflow runs, then removed. An existing draft `.env` is never overwritten.
Credentials are not passed on command lines, printed, or copied into report data.

The wrapper performs one market preparation and one desk run. There is no
automatic full-run retry, provider/model change, or billing configuration change.
It refuses to start while another desk is active. The Windows `.venv` launcher
parent of this same process is not a separate desk; process arguments are parsed
as arguments, not searched as arbitrary text. This guard has a regression test.

Outputs are separated:

- The existing desk writes its normal new `one_desk_runs/<TICKER>_<STAMP>/`
  artifacts, original report, recommendation and verification results.
- `ui_drafts/option2_live/<TICKER>_<STAMP>/` holds the separate Option 2 HTML,
  display provenance, original captured public source responses, supplemental
  mappings, market status, redacted stage logs and `workflow.json`.
- `workflow.json` distinguishes `complete` from `live_test_incomplete`. The latter
  is not a successful end-to-end run. The original failed-run folder is retained
  when available. A timed-out child process tree is stopped; it is not restarted.

Opening an existing `index.html` is instant and does not analyze the company or
call a model. The standalone `option2_renderer.py` command remains available for
completed saved runs and has no network/model calls. The static reference preview
remains unchanged.

## Resolved Causes and Reusable Rules

| Summary field / failure | Confirmed cause | Implemented handling |
| --- | --- | --- |
| Close and chart | Normal desk obtained about 120 days of bars late in the run and saved them in a temporary directory; renderer required a different schema. | Wrapper reuses `equity_desk.yahoo_bars.fetch_yahoo_bars` for 12 calendar months, retains all returned valid dated closes and normalizes them. The same saved bars feed the worksheet; no second Yahoo history call. Calendar spacing and complete-session cutoff remain explicit. |
| Analyst price input | `one_desk` started `desk_flow` before obtaining price; date/source were not passed through its CLI/state. | Opt-in `option2_context` supplies the saved close plus `--price-date` and `--price-source` before analysts. Default desk calls remain unchanged. |
| Market cap | No quote-metadata collection or mapping. | One existing yfinance quote-info operation, saved raw; use provider `marketCap`, USD, `regularMarketTime`, and the run cutoff. Do not estimate shares × price or silently relabel an intraday quote as last close. |
| Trailing P/E | Annual normalized facts omit actual-quarter EPS; annual/YTD EPS is not a safe substitute for four quarterly EPS values. | Retain the existing SEC reader's full companyfacts response. Sum four contiguous, reported GAAP diluted EPS quarters filed by the selected price date. Divide the dated close by that EPS; parentheses plus GAAP Loss for a negative ratio. Zero EPS has its own inapplicable state. Do not use forward/adjusted EPS. |
| Missing fiscal Q4 EPS | Some companyfacts feeds do not include a directly reported Q4 EPS fact. | At most one eligible older earnings 8-K index/exhibit, using existing `Desk.index_details`, `SecClient` and text reader. Use reported quarterly diluted EPS only. Stop on restriction or unsupported layout; no annual-minus-YTD EPS arithmetic. |
| Dividend | Missing yield was conflated with absent dividend evidence. | Positive SEC dividends-per-share or Yahoo dividendRate identifies a payer. Explicit indicated rate zero is labeled as indicated, not a nonpayer policy. Only affirmative issuer policy supports No Dividend. Missing remains distinct. |
| Quarterly financials | MSFT statements are vertically arranged; earnings-exhibit values attach `$` to the amount. The earlier pipe-only adapter dropped them. | Tested vertical income-statement adapter plus existing pipe/13-week readers. Reuse captured XBRL for explicitly dated comparable quarter values and source tags. Do not select weighted-average share rows as EPS. |
| TTM revenue and comparison | Annual-only normalized facts lack current/prior YTD and the earlier comparison needed for prior TTM. | Matching annual + current YTD − prior comparable YTD; prior TTM from its own complete evidence. No quarter/TTM comparison. |
| Quarterly operating cash flow | Cash-flow statements often report cumulative YTD, not a standalone quarter. | Direct quarter when reported; otherwise current YTD minus previous YTD over the same fiscal start, with both inputs saved. Q1 is already standalone. |
| Company news | Existing collector stores `kind: "company news"` and `company development`; the renderer looked only for underscored names. | Accept the existing labels under the selected company and dated cutoff. Keep issuer filings distinct from independent articles. Reuse the desk's news; do not run another news/model pass. |
| Bears Say | Original research schema has no risk section, while the advisor's risks were saved separately. | Use the saved advisor risks, or saved report risks, as analyst judgments. Source links lead to the original evidence/records; no invented quotations. |
| Recommendation versus worksheet | A worksheet's missing owner-cash-flow valuation is not the analyst's recommendation. | Preserve the actual advisor recommendation, including Insufficient Evidence, and show a separate Worksheet Valuation status. Do not turn a worksheet limitation into HOLD/BUY/SELL. |
| Windows console interruption | The wrapper printed CrewAI Unicode output through a legacy console codec, then closed its output pipe when printing failed. | Reconfigure wrapper stdout/stderr to UTF-8; an encoding error or disconnected terminal cannot stop the child-output drain. Tested with ASCII-only and disconnected streams. Use `-X utf8` in the launch command as well. |

The opt-in SEC capture caches successful responses so the run reuses them rather
than fetching again. Restriction statuses 401/403/429 stop further requests to
that host. Existing normal SEC retry behavior is unchanged outside the wrapper.
Raw responses contain public source bodies and URLs, not request credential
headers. Financial display calculations and source selections are separate from
all original verifier marks and reports.

## Focused Offline Checks

```powershell
& 'C:\Users\samue\Downloads\Team3\.venv\Scripts\python.exe' -B -m unittest discover `
  -s tests -p 'test_option2*.py' -v
```

These tests include real saved MSFT statement layouts and synthetic data expressly
limited to regression checks. They do not call providers or analysts. Two existing
synthetic `test_one_desk.py` cases also check unchanged ordinary equity/credit
behavior. Passed broad suites are not repeated.

## Browser Ticker Entry: Smallest Next Step

The current Option 2 artifact is static. Its search box filters the saved snapshot;
it does **not** start a fresh analysis. The existing browser app already has ticker
validation, a ticker form, `/api/jobs`, a single-running-job guard, progress polling,
saved-run inventory and controlled local file serving. These can be reused.

The smallest UI follow-up is an explicit opt-in Option 2 mode on that existing job
path: call this wrapper, return its output/run paths on successful completion, and
serve the generated HTML through the existing controlled run-file handler with the
same content-security restrictions. Saved-report opening should remain a separate
instant action. No separate browser rebuild or change to the default app behavior
is required. This stage implements the command pipeline, not that UI follow-up.

## December 9, 2026 Live Attempt: Incomplete

One MSFT analysis attempt was started after the offline checks. Its market stage
saved **251** daily closes, **2025-12-09–2026-12-08**, last close **USD 476.88/share**
on **2026-12-08**, and raw Yahoo quote metadata, including market cap and an
indicated positive dividend rate. These are source inputs, not a completed Summary.

The attempt stopped after **61.52 seconds** at the CrewAI flow-startup output:
the parent wrapper hit a Unicode console encoding error, stopped draining output,
and the desk worker then received `OSError [Errno 22] Invalid argument`. No SEC
extraction, analyst recommendation or verification outputs were produced. There
was no automatic full-run retry. The UTF-8/output-drain correction was implemented
after this attempt and tested offline, including a mocked completed-desk-to-render
workflow. It has **not** been confirmed by a second live run.

Failure/status and collected sources:
`ui_drafts/option2_live/MSFT_20261209_153043_739067/workflow.json`.
Original failed desk run:
`one_desk_runs/MSFT_2026-12-09_15-31-11_458190_-0500/run.json`.
The failure record is retained; it is not relabeled as a successful test. The
smallest remaining validation step is one new authorized MSFT live run with the
corrected command above. No new HTML was generated from the incomplete run.

## Existing Team Fixes Checked Before Worksheet Recovery

Fetched `origin` without pulling, merging, switching branches or changing the
main checkout's working files. Inspected `origin/main` at
`5408d4bb25a409cb33fa6a1402bed5a6cd077ac2` and targeted history/PRs only.

- Team commit [78d9fc9](https://github.com/WSDx07/Equity-Research-Report---AI-analyst-buddy/commit/78d9fc94b6d55153c18aeb8de308540a1abede71)
  implements Yahoo fallback support and is already in this draft's history.
  `worksheet_evidence.load_bars` explicitly accepts `yahoo_close_fallback`.
  The team's fallback envelope includes `when_issued: false` as well as ticker,
  CIK, basis, session and row metadata. Reused that contract and the existing
  validator; no validation rules were changed.
- Team commit [852c48c](https://github.com/WSDx07/Equity-Research-Report---AI-analyst-buddy/commit/852c48cbd30b66868a915a08b56126fc138f58e5)
  already supplies `one_desk.configure_console_output`. The wrapper now calls
  that helper instead of duplicating its Unicode setup. Its separate protection
  against a disconnected output drain remains draft-specific.
- Team commit `0a0c228` renders a report card from a locally saved
  `team/verified_report.md` when a later workflow stage fails. Adapted its local
  report-selection and incomplete-status pattern for Option 2. Did not import
  the report-card UI, PNG dependencies or unrelated main changes.
- Accessible related PR [#2](https://github.com/WSDx07/Equity-Research-Report---AI-analyst-buddy/pull/2)
  is already merged and present in the draft history. The inspected PR list
  contained no separate Option 2 recovery fix. Commit `07fe4c9` explains failed
  jobs in the normal UI; its restart advice is not applied during this offline
  recovery. No blind merge or cherry-pick was needed.

### Confirmed Price-Handoff Cause

For `MSFT_20261209_164513_047453`, both original `bars.json` and
`worksheet_bars.json` omit the **file-level** `when_issued` field. Every daily
row explicitly has `when_issued: false`. The worksheet checks both levels, so
the missing envelope field produces the generic official-closes error even
though Yahoo fallback is supported. This is a draft metadata-wiring failure,
not a prohibition on Yahoo prices or a failed exchange-verification claim.

The collector now includes the required field. The handoff helper derives a
missing envelope flag only from explicit matching row flags and validates the
instrument, basis and session. An explicit true/null/non-boolean header flag,
ambiguous row flags, mismatched instruments, invalid prices or volumes are not
accepted. Yahoo stays `yahoo_close_fallback`; it is never relabeled official.
The existing worksheet validator accepts the corrected copy, with all dates,
prices, volumes and row basis unchanged. Original saved files are untouched.

Official LSEG evidence is **not required for this supported fallback path**.
If an exchange-verified result is required separately, the existing
`read_workspace_bars.py` bridge needs CIK, ticker, RIC, exchange, SEC listing URL,
`regular_way: true`, exchange reference URL/date/close, an active Workspace
session, `LSEG_APP_KEY`, and the relevant historical-data entitlement. It uses
`TR.OFFICIALCLOSEPRICE(Adjusted=0)` and `TR.Volume`, verifies listing/reference
evidence, and writes licensed history outside the repository. No LSEG access or
external price lookup was attempted in this diagnostic pass.

### Offline Partial Report Recovery

```powershell
& 'C:\Users\samue\Downloads\Team3\.venv\Scripts\python.exe' -X utf8 -B .\option2_run.py MSFT `
  --recover-session '.\ui_drafts\option2_live\MSFT_20261209_164513_047453'
```

This command does not restart the desk, worksheet, analysts or model Verifier.
It writes only into a new `recovered_option2/` subfolder and hashes original
inputs before/after recovery. It requires a worksheet-stage failure with a
completed analyst team, saved verified report, identity/period metadata and final
verifier records. Other failed stages are not promoted to completed reports.

The recovered HTML preserves the original **HOLD** and all **63** final verifier
entries (**47 correct, 16 unsupported**). Its header says **PARTIAL REPORT —
WORKSHEET INCOMPLETE**, and Worksheet Valuation is **Incomplete — Blocked**.
Full Report identifies its source as the verified analyst report, not an absent
joined final report. The failed run and workflow records remain failed.
Future wrapper runs also attempt this offline recovery after a worksheet-only
failure, then retain their unsuccessful workflow exit status.

Recovery additionally exposed an unsafe draft P/E selection: it walked back to
a complete 2021 EPS chain when the latest chain was incomplete. The adapter now
stops at the latest eligible quarter, and the renderer rejects stale/mismatched
TTM periods. Offline recovery does not fetch missing EPS or substitute Yahoo
forward P/E. This remains an explicit data limitation when the cache is incomplete.

Focused regression coverage reproduces the original envelope error, accepts the
corrected Yahoo payload through the unchanged validator, retains rejection of
bad flags/zero prices, preserves HOLD/all 63 records, and proves offline
supplementation cannot invoke the external EPS fallback. No broad suite or
live desk/model run was repeated.

## Completed Resumed Worksheet Recovery

The saved MSFT attempt was subsequently resumed with explicit authorization for
exactly one Purdue `worksheet_judgment` request. This was **not a fresh end-to-end
live pass**. Neither analysts nor the model Verifier were rerun.

`option2_resume_worksheet.py` separates cache-only preparation from the authorized
call. It copies the saved run into a new recovery folder, replays SEC responses
through the existing preparation function using hash-checked saved bodies, and
keeps original retrieval timestamps in `source_replay_receipts.json`. Any cache
miss stops before the judgment; no source lookup is permitted. The normal
worksheet calculator, real judgment function, marked renderer, guard and final
worksheet lifecycle hook are reused. There is no offline substitute for judgment.

The first command prepares without calling a model:

```powershell
& 'C:\Users\samue\Downloads\Team3\.venv\Scripts\python.exe' -X utf8 -B .\option2_resume_worksheet.py `
  --session '.\ui_drafts\option2_live\MSFT_20261209_164513_047453' `
  --env 'C:\Users\samue\Downloads\Team3\.env'
```

After preparation has succeeded and the call is authorized:

```powershell
& 'C:\Users\samue\Downloads\Team3\.venv\Scripts\python.exe' -X utf8 -B .\option2_resume_worksheet.py `
  --prepared-folder '.\ui_drafts\option2_live\MSFT_20261209_164513_047453\resumed_worksheet_20261209_191148_904968' `
  --authorize-one-judgment
```

That authorization has now been consumed. The session's exclusive
`worksheet_judgment_once.json` record prevents another request. The single POST
used the existing Purdue endpoint/model/credential, with redirects disabled and
no automatic retries. Request bodies and redacted responses are recorded without
credential headers. All other external requests are blocked during recovery.

Result: one judgment call, HTTP 200; worksheet validation and lifecycle hook
passed. The output retains HOLD and all 63 findings (47 correct, 16 unsupported),
and identifies itself as resumed recovery. The worksheet is complete as a
document, while valuation remains **not computed**: the supported automatic
reader did not establish depreciation or diluted shares, and debt covenants
remain unknown. This does not assert that those figures are absent from filings.
The missing June-quarter diluted EPS continues to affect trailing P/E only;
it was not invented or derived by subtracting annual and YTD EPS.

Latest report:
`ui_drafts/option2_live/MSFT_20261209_164513_047453/resumed_worksheet_20261209_191148_904968/index.html`.
`resume_result.json`, `resumed_checks.json` and the worksheet/source pack in the
same recovery folder record the exact outcome. Original input hashes were
checked unchanged. The Summary was inspected once; it had no JavaScript errors
or external page requests. Original worksheet- and workflow-failure records are
retained unchanged outside the new recovery copy.
