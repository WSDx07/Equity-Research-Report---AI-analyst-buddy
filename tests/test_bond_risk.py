import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import bond_risk
import desk_ui


class BondRiskCalculationsTest(unittest.TestCase):
    def test_calculates_debt_cash_and_interest_coverage(self):
        facts = {"metrics_by_filing": {"10-K": {
            "debt_noncurrent": {"value": "800", "end": "2025-12-31"},
            "debt_current": {"value": "200", "end": "2025-12-31"},
            "cash": {"value": "150", "end": "2025-12-31"},
            "operating_income": {"value": "120", "start": "2025-01-01", "end": "2025-12-31"},
            "interest_expense": {"value": "30", "start": "2025-01-01", "end": "2025-12-31"},
        }}}
        result = bond_risk.calculate(facts)["10-K"]
        self.assertEqual(result["total_debt_usd"], "1000")
        self.assertEqual(result["net_debt_usd"], "850")
        self.assertEqual(result["interest_coverage_x"], "4.00")
        self.assertEqual(result["limitations"], [])

    def test_mismatched_periods_and_nonpositive_interest_are_unavailable(self):
        facts = {"metrics_by_filing": {"10-Q": {
            "debt_noncurrent": {"value": "800", "end": "2026-06-30"},
            "debt_current": {"value": "200", "end": "2026-06-30"},
            "cash": {"value": "150", "end": "2026-03-31"},
            "operating_income": {"value": "120", "start": "2026-04-01", "end": "2026-06-30"},
            "interest_expense": {"value": "0", "start": "2026-04-01", "end": "2026-06-30"},
        }}}
        result = bond_risk.calculate(facts)["10-Q"]
        self.assertEqual(result["total_debt_usd"], "1000")
        self.assertIsNone(result["net_debt_usd"])
        self.assertIsNone(result["interest_coverage_x"])
        self.assertEqual(len(result["limitations"]), 2)

    def test_interest_fact_uses_record_unit_and_matching_accession(self):
        raw = {"facts": {"us-gaap": {"InterestExpenseNonOperating": {"units": {
            "USD": [{"accn": "0000000001-26-000001", "form": "10-K", "end": "2025-12-31", "start": "2025-01-01", "val": 25}],
            "shares": [{"accn": "wrong", "form": "10-K", "end": "2025-12-31", "start": "2025-01-01", "val": 9}],
        }}}}}
        filing = {"form": "10-K", "accession": "0000000001-26-000001", "period_end": "2025-12-31"}
        record = bond_risk._fact_record(raw, ("InterestExpenseNonOperating",), filing, True)
        self.assertEqual(record["unit"], "USD")
        self.assertEqual(record["value"], "25")

    def test_model_citations_are_checked_and_numeric_claims_without_source_are_rejected(self):
        class FakeRouter:
            def __init__(self, *args):
                self.models = self
                self.used = []

            def generate_content(self, **kwargs):
                claims = [
                    bond_risk.EvidenceClaim(claim="Debt increased", source_file="10K.txt", line=1,
                                            quote="Long-term debt increased to USD 50 million.", significance="This can raise repayment pressure.", risk_signal="moderate"),
                    bond_risk.EvidenceClaim(claim="Debt increased by 70 million", source_file="10K.txt", line=1,
                                            quote="Long-term debt increased to USD 50 million.", significance="Unsupported amount.", risk_signal="elevated"),
                    bond_risk.EvidenceClaim(claim="Maturity is near", source_file="10K.txt", line=2,
                                            quote="No such source line.", significance="Unsupported quote.", risk_signal="unclear"),
                ]
                return SimpleNamespace(parsed=bond_risk.BondInterpretation(summary="Summary", claims=claims, gaps=[]))

        facts = {"as_of": "2026-01-01", "company": {"ticker": "XYZ"},
                 "filings": [{"file": "10K.txt"}], "_filing_text": {"10K.txt": "Long-term debt increased to USD 50 million.\nNo maturity data."}}
        with patch.object(bond_risk, "dotenv_values", return_value={"PURDUE_API_KEY": "private-test-key"}), \
                patch.object(bond_risk, "ProviderRouter", FakeRouter):
            interpreted, audit = bond_risk.interpret(facts, {}, [])
        self.assertEqual(len(interpreted.claims), 1)
        self.assertEqual(len(audit["rejected_claims"]), 2)


class BondRiskUiTest(unittest.TestCase):
    def test_mode_defaults_to_equity_and_rejects_screen_for_bond(self):
        self.assertEqual(desk_ui.validate({"ticker": "msft"}), ("MSFT", [], None, "equity"))
        self.assertEqual(desk_ui.validate({"ticker": "MSFT", "mode": "bond"})[-1], "bond")
        with self.assertRaisesRegex(ValueError, "one company ticker"):
            desk_ui.validate({"ticker": "screen", "mode": "bond"})
        with self.assertRaisesRegex(ValueError, "Choose Equity Research"):
            desk_ui.validate({"ticker": "MSFT", "mode": "other"})

    def test_saved_bond_report_is_confined_to_a_bond_run(self):
        with tempfile.TemporaryDirectory() as temp:
            runs = Path(temp).resolve()
            run = runs / "BOND_XYZ_2026-01-01_10-00-00_000000_-0500"
            run.mkdir()
            (run / "bond_risk_report.md").write_text("# Bond risk\n", encoding="utf-8")
            with patch.object(desk_ui, "RUNS", runs):
                self.assertEqual(desk_ui.saved_bond_reports(), [{"id": run.name}])
                self.assertIn("Bond risk", desk_ui.saved_bond_report(run.name)["report_html"])
                with self.assertRaises(ValueError):
                    desk_ui.saved_bond_report("..\\outside")

    def test_bond_executor_uses_bond_cli_and_accepts_only_bond_report(self):
        with tempfile.TemporaryDirectory() as temp:
            runs = Path(temp).resolve()
            report = runs / "BOND_XYZ_2026-01-01_10-00-00_000000_-0500" / "bond_risk_report.md"
            report.parent.mkdir()
            report.write_text("# Bond repayment risk\n", encoding="utf-8")

            class Process:
                stdout = iter(["Bond risk: collecting SEC filings\n", f"Bond risk report: {report}\n"])
                def wait(self):
                    return 0

            desk_ui.jobs["bond-job"] = {"status": "running", "events": []}
            with patch.object(desk_ui, "RUNS", runs), patch.object(desk_ui.subprocess, "Popen", return_value=Process()) as popen:
                desk_ui.execute("bond-job", "XYZ", [], None, "bond")
            result = desk_ui.jobs.pop("bond-job")
            self.assertEqual(result["status"], "complete")
            self.assertIn("Bond repayment risk", result["report_html"])
            self.assertEqual(popen.call_args.args[0][-2:], ["bond", "XYZ"])

    def test_cli_dispatches_bond_command_without_starting_equity_flow(self):
        import one_desk
        with patch.object(sys, "argv", ["one_desk.py", "bond", "xyz"]), \
                patch("bond_risk.run", return_value=Path("bond_risk_report.md")) as run_bond:
            self.assertEqual(one_desk.main(), 0)
        run_bond.assert_called_once_with("XYZ")


if __name__ == "__main__":
    unittest.main()
