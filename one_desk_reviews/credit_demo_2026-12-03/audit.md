# Five-company credit desk demo

Date: 2026-12-03. The five standalone runs below used the version available when the runs started. The checks record citation matching, not whether claims follow from evidence. All reports require manual review.

| Company | Credit report | Citation status |
| --- | --- | --- |
| AAPL | [Report](../../one_desk_runs/CREDIT_AAPL_2026-12-03_00-22-21_197574_-0500/credit_report.md) | incomplete; 1 role(s) with source-check errors |
| MSFT | [Report](../../one_desk_runs/CREDIT_MSFT_2026-12-03_00-22-21_217905_-0500/credit_report.md) | incomplete; 2 role(s) with source-check errors |
| AMZN | [Report](../../one_desk_runs/CREDIT_AMZN_2026-12-03_00-22-21_241993_-0500/credit_report.md) | complete; 0 role(s) with source-check errors |
| WMT | [Report](../../one_desk_runs/CREDIT_WMT_2026-12-03_00-24-03_690985_-0500/credit_report.md) | incomplete; 2 role(s) with source-check errors |
| ORCL | [Report](../../one_desk_runs/CREDIT_ORCL_2026-12-03_00-24-18_684893_-0500/credit_report.md) | incomplete; 1 role(s) with source-check errors |

## Manual evidence checks

- Amazon rival CFO: the report compares an annual operating income with a shorter-period figure and infers slowing growth. Those durations are not comparable. The first cited passage alone does not support that conclusion.
- Apple rival CFO: the first finding describes a cash increase as though it were the cash buffer. The cited calculation is a change in cash, not the cash balance.
- Walmart company CFO: the first finding calls a fiscal-year-end to later-quarter change year-over-year. Its cited passage also measures a different cash change.
- Microsoft company CFO: a fiscal-quarter label was inferred from calendar dates without a source establishing that label.

These examples show that matching a quote does not establish that a claim is supported. The code was updated after these runs to direct the roles to avoid these mistakes and to retry invalid source references once. Those changes cannot guarantee that later model output is correct. Each output, source and calculation still needs review.

## Rechecks after citation retry

Apple and Microsoft were rerun against saved evidence with the citation-retry change. Both rechecks still recorded invalid or missing citations after the retry. Their saved inputs, first outputs, retry outputs and errors are in [Apple](rechecks/AAPL/) and [Microsoft](rechecks/MSFT/). The generic rival was used in these rechecks. The later prompt additions on balance-versus-change and year-over-year wording were not live-tested in these rechecks.

## Readability and numeric-check recheck

The [Amazon readability recheck](rechecks/AMZN_readability/credit_perspectives.md) uses the saved Amazon evidence with multiple citation IDs, checks for selected unsupported dollar amounts and period mistakes, and presents plain-English takeaways. All three roles returned views. Some source checks still failed; see its perspectives_errors.json. The retry and checks do not establish semantic support for every statement. Shorter-list guidance was added after this run and has not been live-tested.
