# Financial flags - deterministic standard-desk feature

Prepared November 28, 2026. These are investigation flags, not findings of distress, bond repayment-risk ratings, or Buy/Sell recommendations.

## Scope and integration

New standard `one_desk.py TICKER` final reports include a concise **Financial flags** section between the verified team report and the worksheet view. A screen that selects a ticker follows the same assembly path. An empty screen has no financial inputs and keeps its existing not-applicable report.

The section is calculated from the new run's saved `team/facts.json`, without a new model call. Results are saved in `team/financial_flags.json`. The original `equity_research_report.md`, `verified_report.md`, and `verifier_output.json` are not rewritten by this feature. The added section explicitly states that original Verifier marks do not cover it. Existing internal worksheet/final-report validation remains in place.

This reuses the existing structured-fact schema, annual company-facts collection/selection, and final-report assembly. The collector adds only `cash_and_cash_equivalents` from the company-facts response already obtained; it makes no extra request. Existing report metrics are left unchanged. The separate bond lens remains unchanged: it assesses issuer repayment risk, includes interest coverage/net debt, and uses model interpretation. This feature does none of those things.

## Three checks

| Check | Calculation | Trigger |
|---|---|---|
| Negative free cash flow | Operating cash flow minus normalized capex cash outflow, for identical start/end dates | Result < 0 |
| Declining cash | Current cash and cash equivalents minus prior cash and cash equivalents | Result < 0 |
| Rising debt, defined coverage | Current (noncurrent long-term debt + current portion) minus prior (same components) | Result > 0 |

Every result has one status: `triggered`, `no_flag` (no flag on the checked metric), or `insufficient_evidence` (unavailable, not computed). A zero input or zero difference is valid evidence, not a missing value. Missing values are never filled with zero.

The section retains raw input values, whole-USD units, cash-flow periods or balance-sheet dates, concept/tag, coverage, accession, filing date, source-file links, formula, and result. Negative FCF prompts investigation of operating cash flow, working capital, and capex; no reason for the result is invented. No flag does not establish financial health.

## Evidence contract and limits

- Input is the saved standard-desk `facts.json` schema: `as_of`, optional declared fiscal dates, and `concepts[name]` with `tag`, `unit`, `current`, and `prior`. Records require a finite numeric `val`, a valid `end`, `accn`, and `filed`; cash-flow records also require `start`. Dates must use YYYY-MM-DD. End and filing dates must not be after `as_of`. This is a date-level check, not intraday publication-time verification.
- Only whole USD is accepted. No currency conversion or scale conversion is attempted. Conflicting currency/unit metadata, explicit nonzero scales, segmented contexts, unknown coverage, and changed definitions are unavailable.
- Cash uses only `us-gaap:CashAndCashEquivalentsAtCarryingValue`. Restricted cash, investments, and broader cash definitions are not substituted.
- Debt uses only `LongTermDebtNoncurrent` plus `LongTermDebtCurrent`, with both components present at each date. All four records must have equivalent coverage and compatible units; each pair must share a date, and the prior date must precede the current date. The ambiguous `LongTermDebt` fallback is rejected to avoid double counting. This defined measure excludes other short-term borrowings, leases, guarantees, and other obligations; it is not complete issuer debt.
- FCF uses total `NetCashProvidedByUsedInOperatingActivities` and `PaymentsToAcquirePropertyPlantAndEquipment`. The continuing-operations OCF fallback is rejected because compatible capex coverage is not established. Both inputs must cover exactly the same duration and declared reporting end.
- The payments tag defaults to **positive_outflow**: capex is a nonnegative payment magnitude, subtracted from OCF. An explicitly signed negative-outflow source can declare `sign_convention: "negative_outflow"` on its capex item or record; a nonpositive raw value is negated before subtraction. Zero is accepted in either convention. Unknown conventions or conflicting signs are unavailable. The module never blindly takes an absolute value. Such metadata must come from a documented source convention, not an assumption added to repair a result. Original saved evidence must not be altered to invent it.
- Optional `definition` must equal the supported concept tag; `coverage` and `scope`, if supplied, must be `consolidated`. Known standard tags define the default coverage. The module does not establish restatements, consolidation changes, accounting comparability beyond this saved metadata, recurring trends, debt maturity risk, working-capital drivers, investment quality, or valuation.
- Missing inputs produce a per-metric unavailable status without stopping report assembly. The offline reader also handles absent/unreadable/malformed fact files as unavailable. This does not repair unrelated upstream failures: the existing desk still requires its normal usable run metadata/facts to reach final assembly.
- Only newly assembled One Desk final reports receive this section. Standalone `desk_flow.py` reports, bond reports, replayed historical reports, and old Verifier marks are unchanged.

## Offline usage

The module uses the Python standard library only. From the repository root, use an already available Python 3.12 interpreter:

~~~powershell
python -m equity_desk.financial_flags docs/examples/financial-flags-msft/facts.json
~~~

This prints an explicitly labeled offline demonstration. It reads only the specified JSON; it does not load private settings, collect filings, call providers, or write a run. No new dependency or README change is needed for this helper.

For code use:

~~~python
from pathlib import Path
from equity_desk.financial_flags import from_saved_facts, render_financial_flags

result = from_saved_facts(Path("saved_run/team/facts.json"), source_file="team/facts.json")
section = render_financial_flags(result)
~~~

The caller supplies a source path relative to the report that will contain the section.

## Saved MSFT example - not a new live run or verification

The [demonstration](examples/financial-flags-msft/financial_flags.md) was generated November 28, 2026 from a byte-identical [copy of MSFT structured facts](examples/financial-flags-msft/facts.json), originally saved in `MSFT_2026-11-28_20-07-54_208365_-0500` at tested commit `db9cf6680c446a596c82d53cdbf06a0fe2e9a134`. The snapshot's analysis date is November 28, 2026; inputs come from accession `0001193125-26-323660`, filed July 29, 2026. [Provenance](examples/financial-flags-msft/provenance.json) records the copy hash and original path; [JSON results](examples/financial-flags-msft/financial_flags.json) retain every used input.

- **Negative FCF: no flag on the checked metric.** For July 1, 2025-June 30, 2026, OCF USD 182,935,000,000 minus capex outflow USD 115,948,000,000 = **USD 66,987,000,000**.
- **Declining cash: unavailable.** This older snapshot did not save cash-and-cash-equivalents inputs. No cash value was inferred or fetched.
- **Rising defined debt: no flag on the checked metric.** June 30, 2026: USD 31,067,000,000 + USD 9,227,000,000 = USD 40,294,000,000. June 30, 2025: USD 40,152,000,000 + USD 2,999,000,000 = USD 43,151,000,000. Difference: **USD -2,857,000,000**. This says nothing about other obligations or debt-service capacity.

These are annual saved inputs, not live balances or a new view on MSFT. The example does not validate the original report or its investment recommendation.

## Offline validation

**29 tests passed** across `tests/test_financial_flags.py` (15 tests), `tests/test_one_desk.py` (3), `tests/test_one_desk_unicode.py` (6), and `tests/test_spinoff_desk.py` (5). All new fixtures are explicitly synthetic. Validation used an existing installed interpreter, without package installation, and blocked socket connections/DNS and private `.env` file reads in the test process. Unicode CLI child tests also have their existing offline guard. No live SEC, LSEG, model, or historical-return requests were made.

Coverage includes all three triggered/untriggered checks; valid zeros; missing/nonfinite/invalid inputs; capex conventions and ambiguous signs; incompatible currency/scale, definitions, scope, duration, and balance dates; source-date/accession gaps; saved-file failures; collector reuse of one mocked company-facts response; report assembly with explicit unavailable results, unchanged original marks, unchanged child-stage count, and retained internal-validation call. The section is not a new model-verification result.

Reproduce the selected tests in an already configured project environment:

~~~powershell
python -B -m unittest discover -s tests -p test_financial_flags.py
python -B -m unittest discover -s tests -p test_one_desk.py
python -B -m unittest discover -s tests -p test_one_desk_unicode.py
python -B -m unittest discover -s tests -p test_spinoff_desk.py
~~~

## Proposed commit set - not committed

- `equity_desk/financial_flags.py`
- `equity_research_data_desk.py`
- `one_desk.py`
- `tests/test_financial_flags.py`
- `tests/test_one_desk.py`
- `docs/financial_red_flags.md`
- `docs/examples/financial-flags-msft/facts.json`
- `docs/examples/financial-flags-msft/financial_flags.json`
- `docs/examples/financial-flags-msft/financial_flags.md`
- `docs/examples/financial-flags-msft/provenance.json`

The main README, bond lens, original reports/evidence/marks, factors, and protocol are unchanged. No commit or publication is part of this task.

