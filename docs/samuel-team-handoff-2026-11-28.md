# Samuel to Shlok - offline team handoff - November 28, 2026

## MSFT execution record

Samuel Parfait's fresh-clone MSFT attempt tested commit `db9cf6680c446a596c82d53cdbf06a0fe2e9a134` in `C:\Users\samue\Downloads\T3ready2`, November 28, 2026, **20:07:53-20:11:55 Eastern (UTC-05:00)**. Exact command: `.\.venv\Scripts\python.exe one_desk.py MSFT`. Exit code **0**; Verifier completed; internal worksheet and final-report validation passed. See the [audit entry](audits.md), [attempt record](audit-evidence/samuel-msft-ready-check-2026-11-28/success/attempt/ready-check.json), and [console log](audit-evidence/samuel-msft-ready-check-2026-11-28/success/attempt/MSFT_console.log).

Python was already installed for this run. Prior Python installation, environment setup, and private-setting checks were assisted. No additional runtime fix or workaround was needed during this successful attempt. The [first failed attempt](audit-evidence/samuel-msft-ready-check-2026-11-28/first-failure/attempt/ready-check.json) and [setup-assistance history](audit-evidence/samuel-msft-ready-check-2026-11-28/setup/earlier-python-assistance.txt) remain preserved. No unassisted ready pass or weekly-live-record eligibility is claimed.

## Findings review and evidence

The [separate offline review](reports/MSFT-findings-review-2026-11-28.md) covers all **2 Wrong and 11 Unsupported** marks in eight groups. Original results remain **26 Correct, 11 Unsupported, 2 Wrong**; no marks or reports were overwritten.

- Seven Unsupported marks are supported financial figures rejected by semantic-value matching.
- The two Wrong marks concern supported Cloud revenue/growth figures with an altered source quote.
- Two Unsupported marks identify genuine citation/quotation defects in supported qualitative claims.
- Two linked FY2027-gap marks remain unresolved as blanket non-disclosure claims. Narrow them to what the saved run did not establish; conference-call guidance is not packaged.
- No flagged financial amount is proved numerically false by this review. This is not a full accuracy review or new model verification. No human sign-off is assigned.
- Extraction gaps, unavailable insights, and no second Manager semantic review remain. Valuation, margin of safety, view, and conviction remain **not computed**. The original Buy conclusion is not endorsed by this handoff.

Branch: `audit/samuel-msft-ready-check`. Original audit-package commit: `49a814e0c8f4eb9bf5ea424862af2eb6f77f0dca`. This handoff and review are uncommitted additions. See the [evidence index](audit-evidence/samuel-msft-ready-check-2026-11-28/README.md) and [source manifest](audit-evidence/samuel-msft-ready-check-2026-11-28/source-manifest.json) for unchanged copies and portable links. Historical absolute paths inside the originals remain as evidence. The original 68-file list describes that committed package, not this new addendum. Publishing was previously blocked by GitHub authentication; no successful push or remote branch update is established here. This offline task did not check the remote.

## Factor-study status

The [initial protocol](factor_check_protocol.md), [factor settings](../spinoff_factors.json), [synthetic demo](../scripts/factor_check_demo.py), and [four test methods](../tests/test_factor_check_demo.py) are present. The intermediate-group regression test entered history in `0bacd57`. Source inspection confirms its assertions: adding synthetic 25- and 50-point cases changes their counts but leaves both primary-group means and their difference unchanged. Tests were **not run** in this review.

Independent arithmetic check of those synthetic inputs, in decimal returns: 75-point mean = `0.12 - 0.04 = 0.08`; zero-point mean = `0.03 - 0.05 = -0.02`; contrast = `0.08 - (-0.02) = 0.10`, or **10 percentage points**. The synthetic intermediate returns are `0.90 - 0.01 = 0.89` and `-0.50 - 0.01 = -0.51`; they do not enter the contrast. Counts change from `{0:1,25:0,50:0,75:1}` to `{0:1,25:1,50:1,75:1}`. These are software examples, not investment evidence.

Historical discovery, point-in-time verification, trading calendars, corporate actions, delistings, WRDS access/coverage, and benchmark construction remain unimplemented in the demo.

### Team decisions before historical returns are collected

- [ ] Freeze and date the final protocol, including the one directional, equal-weight **75-point-minus-zero-point** mean benchmark-adjusted-return comparison. Keep 25/50 groups out of that primary contrast; record later changes and extra comparisons. No significance test or trading claim is specified.
- [ ] Confirm the proposed U.S.-listed completed-spinoff universe, **2016-01-01 through 2023-12-31 inclusive**, and reproducible identity/distribution evidence, including delisted and failed firms. Establish WRDS permission, fields, coverage, and licensed stock/SPY sources first.
- [ ] Confirm the first regular-way close strictly after distribution as session one; signal at session **20** close, entry next session close, exit **63 trading sessions after entry**. Agree calendar, timezone, date mapping, and event handling. Distinguish this historical design from the provisional live-screen `window_days: 90` setting.
- [ ] Freeze point-in-time definitions and evidence timestamps for market cap **<= USD 2 billion**, decline **>= 15%**, and insider ownership **>= 5%**, each worth **25 points**. Agree the share-count and insider-ownership denominators and publication cutoff. Analyst coverage has **zero weight**; missing inputs are not failed factors.
- [ ] Agree dividend/split/distribution and delisting treatment, including missing delisting returns. Use documented total returns; do not replace missing delisting returns with zero or silently drop failures.
- [ ] Confirm same-date SPY total-return subtraction, equal eligible-case weights, exclusion reasons, and group reporting. Report insufficient data when either primary group is empty; no silent calendar substitutions or extra comparisons.
- [ ] Name data and review owners, disclose prior exposure to relevant returns, and approve the exclusion/change log before collection. The starting protocol is not proof of no prior exposure or external preregistration.

## Remaining actions - proposed owners only

| Proposed owner | Proposed next action |
|---|---|
| Shlok | Confirm the new `docs/audits.md` location; coordinate team review of the separate MSFT findings and handoff. Do not treat the execution result as an accuracy sign-off. |
| Samuel Parfait | Prepare a separate corrected report only after agreement on the eight issue groups. Keep originals/marks unchanged and unresolved valuations unavailable. |
| Shlok, with a team-selected maintainer | Open a separate task for Verifier value-format/quote handling and regression tests; no fix is included here. |
| Ryan | Check licensed data access and field/calendar/delisting feasibility before any historical-return collection; bring gaps to the team. |
| Whole team | Agree and freeze the factor-study decisions above; choose an independent reviewer. Review the local audit branch and handle authentication before any later authorized publication. |

This work changed only two new documents and one audit-link addition: `docs/reports/MSFT-findings-review-2026-11-28.md`, `docs/samuel-team-handoff-2026-11-28.md`, and `docs/audits.md`. No network/model calls, live reruns, historical-return access, application-code changes, commits, or pushes were made.

