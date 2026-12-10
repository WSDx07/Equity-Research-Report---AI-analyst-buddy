> **EXPERIMENTAL — NOT FOR SUBMISSION**

## Checkpoint: December 10, 2026

Open `ui_drafts/samuel_option2/shareable/index.html` from the repository root in your browser. This self-contained, sanitized MSFT snapshot needs no run files or network service. The sibling `ui_drafts/samuel_option2/index.html` remains the original static SNOW design reference. This snapshot is for teammate review and contributions only; merging requires team agreement.

Current features: four Summary panels; centered price, compact market cap, provider P/E and EPS, indicated dividend yield; three saved news announcements; sourced bull/bear cases; consolidated statements and annual/quarter comparisons; full report and original verification ledger. Sources retains dates, field definitions and calculation qualifications.

MSFT completed through resumed recovery. A fresh uninterrupted live pass remains unproven. Worksheet valuation remains not computed: the reader did not establish depreciation or diluted shares, and debt covenants remain unknown. All 63 verifier findings are retained, including 16 Unsupported. Provider-reported Yahoo trailing P/E/EPS are not independently verified GAAP calculations; the independent trailing calculation still lacks June-quarter EPS.

There is no browser ticker submission wired to Option 2. The opt-in command is `python -X utf8 -B option2_run.py MSFT --env <existing-settings-file>` using the project's existing environment. Opening this HTML is instant saved-report viewing; that command starts a fresh desk analysis and may incur provider usage. Do not start it merely to inspect this checkpoint.

Checkpoint checks: all 20 focused renderer/workflow tests passed, including the statement regression. The stale P/E format and saved-risk fixture assertions were updated; financial safeguards remain covered. Shareable preview dependencies, anchors, metrics and exact verifier records were checked. News collection is bounded but not proven in a fresh live pass; source restrictions, missing publication metadata and unavailable issuer website mapping can cause shortfalls. Statement extraction supports bounded saved layouts and reports gaps rather than claiming full filing coverage.

Smallest next integration step: add an explicit opt-in Option 2 action to the existing browser ticker/run UI, invoke the wrapper and expose its output/status. Then validate one uninterrupted run when authorized; no new browser UI rebuild is required.

# Option 2 Offline Renderer

For the opt-in **fresh ticker → existing desk → Option 2** command, see
[WORKFLOW.md](WORKFLOW.md). That wrapper is separate from this offline renderer.

This is an additive renderer for completed equity desk runs. It reads saved files,
not a live service. It does not import or run the desk, call a model, fetch sources,
or modify a run. It does not change `one_desk.py`, `desk_ui.py`, or
`investor_briefs.py`. The static preview in `ui_drafts/samuel_option2/` remains the
design reference. Only its CSS was copied into this renderer's assets; none of
its company data, report content, prices, news, or verification records is a
fallback.

## Render a Completed Run

From PowerShell:

```powershell
Set-Location '.'
& '.\.venv\Scripts\python.exe' -B .\option2_renderer.py `
  '.\runs\live\Week 11-16to11-22\Sam_WMT\WMT_2026-11-19_21-11-20_008030_-0500' `
  --output '.\ui_drafts\generated_option2\WMT_2026-11-19\index.html'
```

The draft worktree has no `.venv`. This command uses the project's existing
`.venv` interpreter in the main checkout **only as a runtime**. `-B` disables
bytecode writes. Code, assets, and generated outputs stay in the draft worktree.
No package installation is needed in the inspected environment. The renderer
uses the already installed `markdown-it-py` package and Python's standard library.
If a project `.venv` is later available in this worktree, the equivalent command
starts with `.\.venv\Scripts\python.exe -B`.

For another company, replace the run-folder argument and use a new output folder.
Use the folder containing `run.json`, `final_report.md`, and `team/`, not `team/`
itself. The renderer refuses failed/incomplete runs, conflicting ticker/date
identities, outputs inside the input run, writes into the static reference
folder, and overwriting existing outputs. The WMT output above already exists
after validation; choose a new output filename/folder to render it again.

Two new files are produced:

- `index.html`: self-contained styles, controls, financial data, source links,
  original final verification records, and complete saved report text.
- `index.provenance.json`: selected source files and SHA-256 hashes, dated inputs,
  source lines, display formulas, and limitations. These calculations do not
  change or override the original verifier's marks.

The same provenance is embedded in HTML. Moving only the HTML preserves every
displayed section and its download. External source links need connectivity only
when the user follows them. Page loading, tab changes, search and download make
no network requests. The content security policy blocks connections.

## Supported Saved Inputs

- `run.json`: completed `hook` in `parts`, ticker, and started-at timestamp.
- `team/facts.json`: company identity, analysis date, reported financial concepts,
  units, source tags, accession, filing dates, and current/prior periods.
- `team/filings.json`: document URLs and accession/filing-date metadata. Relocated
  runs' old absolute workstation paths are never followed.
- Matching `team/<TICKER>_<FORM>_<ACCESSION>.txt` documents: conservative extraction
  of pipe-delimited consolidated income/operations statements with explicit
  three-month/year comparisons and thousands/millions units. Only identified
  GAAP rows are used; segment and adjusted rows are not substituted. Latest
  compatible period wins, with an earnings exhibit preferred for the same end
  date. Other statement layouts remain missing.
- `team/verifier_output.json`: every final entry, number, mark, and reason.
  Claims use the original line numbers in `team/verifier_input.json`, not the
  later final report's line numbers. Original model/retry records are shown
  separately when saved.
- `team/research_2_output.json`: saved research and source-line references.
  Bulls/Bears use existing labeled cases/market-positioning/risk claims, not new
  model summaries or invented quotations. All research claims remain in Sources.
- `final_report.md`: rating, risks, complete report, and any explicitly dated
  worksheet target-price marker for the selected ticker. No valuation is inferred
  from annual EPS or net income. Original HTML is escaped; HTTP(S) URLs stay
  clickable. Images do not trigger remote loads. The exact original report text,
  including its original line endings, is retained in embedded snapshot data.
- `macro_news_evidence.json`: eligible company articles explicitly classified as
  `company_news`/`company_article`, under matching company identity. A dated saved
  issuer earnings exhibit is also shown as an issuer filing, not independent news.

Annual facts and filing-derived statements must have dates no later than the
run's saved analysis date. Date-only filings do not establish an exact intraday
publication cutoff; the provenance states this limitation. The renderer does not
authenticate or independently reverify saved filings or the original research.
Original warnings and unsupported findings remain visible.

TTM revenue uses reported annual revenue plus current YTD revenue minus prior
comparable YTD revenue, only when definitions, currency and adjacent periods
match. The formula uses unrounded USD amounts. A prior TTM comparison needs its
own prior comparable YTD evidence. Standalone-quarter operating cash flow stays
unavailable when only cumulative cash flow is established. Annual EPS and YTD
EPS are never added/subtracted to manufacture trailing diluted EPS.

## Optional Saved Market and News Evidence

The renderer reads `option2_evidence.json` inside the selected run if that file
already exists. Alternatively, pass `--evidence <saved-json-path>` to select a
separate offline evidence file without adding anything to the original run.
It must contain `schema_version: 1`, the exact `ticker`, and `analysis_date`
matching the selected run. Optional fields are:

- `prices`: `currency: "USD"`, `price_basis: "split-adjusted close"` or
  `"unadjusted close"`, `source_url`, and `observations` containing `date` and
  `close_usd`. Duplicate dates or invalid prices are rejected. Only the preceding
  12 calendar months are plotted. Calendar-day spacing is retained; no sessions
  are filled. Same-day rows need a timezone-aware `session_closed_at` at or
  before the run's started-at cutoff. Older rows need a date before analysis.
- `market_cap`: provider `value` in USD, `currency: "USD"`, `date` before the
  analysis date, and `source_url`. No share/price estimate is substituted.
- `trailing_eps`: directly sourced `value`, `unit: "USD/share"`,
  `basis: "GAAP diluted"`, `price_basis` matching the close's adjustment basis,
  12-month `start`/`end`, `filed`, and `source_url`.
  It is used for P/E only with a compatible saved close after publication.
  Negative values produce an accounting-format negative ratio plus **GAAP Loss**.
  Zero/missing EPS stays unavailable. Forward or adjusted EPS is rejected.
- `dividend`: `status: "confirmed_nonpayer"`, `date`, `source_url`, and
  `evidence_text`. Only positive evidence supports **No Dividend**. The saved
  issuer sentence that it has never declared/paid cash dividends is also
  recognized in the selected company's filings. Missing yield evidence is not
  zero and does not establish a nonpayer.
- `news`: records with matching `ticker`, `title`, `date`, `source_url`, and
  optional `publisher`, `category`, and `label`. Future and foreign-company
  records are excluded.

These are evidence adapters, not a request to collect new data. Opaque vendor
responses and temporary price-reader paths are not guessed into this schema.
User-supplied evidence is identified and hashed separately; a renderer's output
does not establish source authenticity or investment performance.

## Focused Validation

```powershell
& '.\.venv\Scripts\python.exe' -B -m unittest discover `
  -s tests -p test_option2_renderer.py -v
```

The narrow tests cover one saved WMT run, ticker isolation, accounting signs,
statement percent-column parsing, missing data, cutoff filtering, negative GAAP
P/E prerequisites, HTML/URL escaping, embedded data, refused overwrites, and
input/reference preservation. They do not run financial verification or the desk.

Saved WMT validation: analysis date **2026-11-19**, recommendation **HOLD**,
quarter **2026-08-01–2026-10-31** versus **2025-08-01–2025-10-31**, revenue
**USD 188,835 million** versus **USD 179,496 million**, quarterly diluted EPS
**USD 0.62/share** versus **USD 0.77/share**, and **50** unchanged final verifier
entries. Source: saved Exhibit 99.1 filed **2026-11-19**, lines **140–146** and
**164**. Annual revenue is **USD 713,163 million** for **2025-02-01–2026-01-31**,
from `team/facts.json`, `us-gaap:Revenues`, filed **2026-03-13**. Display TTM
revenue is **USD 745,179 million**: 713,163 + 554,523 − 522,507, for
**2025-11-01–2026-10-31**. The sidecar records exact inputs and source selections.

The WMT cache has no compatible price/daily series, market cap, or trailing EPS
and price pair. Dividend yield/nonpayer status, prior TTM revenue, and standalone
quarterly cash flow remain unavailable. No data from the static reference is used.

Browser validation on December 9, 2026: all four generated tabs passed at desktop
1536 px and narrow 390 px widths, with one visible panel and no page-wide
horizontal overflow. Source navigation, local search, three earnings source URLs,
50 ledger rows, company identity, periods, TTM revenue and EPS passed. The browser
recorded zero external requests and zero JavaScript exceptions. Summary and
Financials screenshots were inspected. HOLD remains gray. The output contains
no reference-company name/ticker, reference price, or reference news text.

Screenshots and browser results are outside the report folder:
`C:/Users/samue/AppData/Local/Temp/option2-renderer-validation/summary.png`,
`financials.png`, and `checks.json` in the same directory. Eight focused unit
checks passed; only affected checks were repeated after fixes. No broad suite,
financial-verifier rerun, desk/model run, external research, package install,
commit or push was performed.
