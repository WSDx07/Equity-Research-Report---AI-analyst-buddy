# Financials and Market Coverage Review

EXPERIMENTAL OPTION 2 — NOT FOR SUBMISSION

Saved MSFT analysis date: December 9, 2026. No external retrieval or model calls in this review.

## Causes and restored content

The Financials template exposed only selected annual facts. It omitted statement bodies, quarterly comparison and financial-flags presentation. Those were renderer omissions, not missing MSFT filings. The saved 10-Q contains the income statement, balance sheet and cash-flow statement; these are now rendered with their original captions, units, comparative columns and line items. Annual facts remain for context, along with the quarter/TTM comparison. Saved research risk-factor claims replace the incorrectly classified positive growth claim in the risk column.

Basis: 10-Q filed October 28, 2026. Income and cash flows cover three months ended September 30, 2026 and 2025 (USD millions except per-share amounts). This is Microsoft's first fiscal quarter: those three months also equal fiscal YTD, not a nine-month period. Balance sheets compare September 30, 2026 and June 30, 2026, not year-over-year flows. Selected 10-K annual facts retain their individual reporting periods. Notes remain available through the source filing, not reproduced here. These are saved consolidated statement bodies; no claim is made that accompanying notes or every filing schedule is included.

The extractor prefers saved 10-Q statement bodies, with saved 10-K fallback. Unsupported layouts retain bounded source text instead of inventing columns. Missing bodies are identified explicitly. A separate financial_flags.json is genuinely absent in this run; the Financial Flags section states this and points to the original verifier. Original verifier records remain unchanged.

## Cached Yahoo fields

Yahoo was queried and its original quote is retained in the session. Quote regularMarketTime=1796850001 establishes December 9, 2026; existing cutoff validation remains enforced.

| Field | Saved value | Treatment |
| --- | --- | --- |
| marketCap | 3400380186624 USD | Already mapped; displayed $3,400.4B with fitted text. |
| dividendYield | 0.85 | Previously ignored; now 0.85% indicated annual yield, green for an established payer. |
| dividendRate | 3.92 USD/share/year | Supports payer status; not substituted for yield. |
| trailingAnnualDividendYield | 0.007779735 | Trailing yield fraction, about 0.778%; differs from indicated yield by definition. Not substituted. |
| trailingPE | 23.898226 | Returned, but cached metadata does not establish a GAAP earnings basis/period. Not accepted under Trailing GAAP P/E. |
| trailingEps | 19.16 USD/share | Provider trailing EPS; GAAP basis and component periods not established. |
| forwardPE | 18.899357 | Forward alternative only; not shown as trailing GAAP. |

Saved SEC evidence still lacks June-quarter GAAP diluted EPS required for the compatible four-quarter calculation. Annual minus YTD EPS is forbidden. No Zacks/Morningstar request was made: a current quote would not resolve this historical GAAP-period gap. New source/date selections and calculations are in the new output's evidence/provenance sidecars; original evidence was not changed.

## Workflow and existing team fixes

The opt-in option2_run.py wrapper automatically prepares Yahoo evidence, runs the existing desk with SEC capture, enriches from saved evidence, and renders. Worksheet failure can produce a partial report without rerunning analysts. The supported worksheet reader and official-close/Yahoo distinction are reused; validation was not weakened. Existing Windows Unicode fix 852c48c is already reused. Locally available origin/main also contains worksheet-reader fix 3a42972 and debt-reader fix 924cd29; this pass adds display extraction, not a replacement worksheet calculator. No fetch was performed.

The saved MSFT worksheet required an explicitly authorized resumed judgment call in the earlier recovery. No fresh uninterrupted live run is established. Missing June EPS, worksheet valuation inputs and restricted/missing news still need compatible evidence or supported recovery. Automatic full-run success is not claimed. The analyst recommendation remains HOLD; worksheet valuation remains not computed. All 63 final verifier entries (including 16 Unsupported) are preserved.

## Checks and output

19 focused renderer/workflow tests passed after the core changes; an added statement regression passed for comparative periods, cash flow and negative capex. Final-output checks passed for identity, exact verifier equality, 0.85% yield, total assets, negative capex, actual margin and no Summary pp or SNOW content. Desktop Summary/Financials screenshots were inspected against the approved layout. Small subsequent edits improve risk mapping and table labels without changing calculations.

Final preview: ui_drafts/generated_option2/MSFT_statements_final/index.html. Evidence is saved separately under MSFT_financials_review; earlier visual comparison artifacts are under MSFT_financials_final. Original reports remain unchanged.
