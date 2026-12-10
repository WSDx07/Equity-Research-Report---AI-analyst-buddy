# Saved MSFT Recommendation Diagnosis

Reviewed December 10, 2026. Historical analysis cutoff: December 9, 2026. No new agent calls or recommendation changes.

## Decision and evidence

The Investment Advisor selected Hold in both advisor_1_output.json and advisor_2_output.json under one_desk_runs/MSFT_2026-12-09_16-45-20_347969_-0500/team. The final deciding metric was operating_margin_percent. calculations.json records 46.78081840892722073053498835: annual operating income / annual revenue * 100 (155237 / 331839 * 100; USD millions cancel). This annual metric is different from the Summary's quarterly margin of 49.8%.

The final thesis balances operating margin, return on equity and low debt/equity against OpenAI investment losses and competitive risk. why_this_rating says Buy requires clearer evidence that AI spending produces sustainable cash generation, while Sell requires margin or cash-flow deterioration. Triggers name operating margin/revenue growth for an upgrade and debt/equity or negative free cash flow for a downgrade. These are qualitative judgments, not validated forecasting rules. Reputation alone was not the stated reason.

## No silent Hold default found

equity_desk/equity_research_roles.py Advice requires a recommendation with no default: Buy, Hold, Sell or Insufficient evidence. desk_flow.py uses the inherited AdviceWithInsight schema. Missing/invalid outputs fail validation; they are not converted to Hold. metric_key only normalizes a calculator-key string. Manager checks flag absent deciding values; they do not set Hold. The separate run_roles path explicitly changes certain unverifiable research outcomes to Insufficient evidence.

roles/investment_advisor.txt requires insufficient evidence when an investment view cannot be supported, a valued calculator metric, comparison with at least two other findings, contrary evidence and rating-change conditions. desk_flow.py loads this roles file; the separate personas document is not the instruction file loaded by role(). Current prompt text may have changed since the saved run, but the saved outputs and saved expected_output establish that this run supplied reasons and triggers.

option2_renderer.py rating() first reads the Investment Recommendation heading in the saved final report, then accepts a valid advisor recommendation if that heading cannot be read. Otherwise it returns UNAVAILABLE. It does not use worksheet valuation as the analyst rating. MSFT's final report and final advisor output agree on HOLD. Missing worksheet valuation is separately displayed and did not create this rating.

## Small sample, not a prevalence estimate

First eight advisor_2_output.json files encountered under runs/live (not a random sample): NVDA Buy; HPE Hold; LEDS Sell; CPRT Hold; CRM Hold; MRVL Buy; RBRK Insufficient evidence; M Hold. Counts: four Hold, two Buy, one Sell, one Insufficient evidence. All decision classes occur. This cannot establish statistical model bias or explain all Hold frequency, but it rules out a universal coded Hold outcome in this sample.

## Proposed correction, not implemented

No Hold-default correction is needed. A narrower evidence-quality improvement is warranted: the main flow can retain a recommendation after limited revision while unresolved Manager/insight findings remain. Add an explicit qualification for unresolved deciding-input or valuation gaps, and a targeted review rule requiring either a supported price/value case or an explanation of why a fundamentals-only view is still supportable. If the deciding evidence is insufficient, use Insufficient evidence rather than treating missing valuation as neutral evidence. Preserve historical ratings and avoid arbitrary Buy/Sell thresholds. This proposal requires a separate decision-logic change; none was made here. All 63 original verifier findings, including 16 Unsupported, remain unchanged.
