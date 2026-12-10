"""Confirmed Summary extraction/wiring regressions. All checks are offline."""
import json
import io
import contextlib
import os
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import option2_renderer as view
import option2_sources as sources
import option2_run as workflow

MSFT = view.ROOT/"docs/audit-evidence/samuel-msft-ready-check-2026-11-28/success/run"


class WorkflowRegressionTests(unittest.TestCase):
    def test_saved_msft_vertical_income_rows_are_not_missing_or_weighted_shares(self):
        run = view.SavedRun(MSFT)
        q = view.extract_quarters(run)[-1]
        self.assertEqual(q["end"], "2026-09-30")
        self.assertEqual(q["revenue"], Decimal("92279000000"))
        self.assertEqual(q["operating_income"], Decimal("45915000000"))
        self.assertEqual(q["eps"], Decimal("4.92"))
        self.assertEqual(q["eps_prior"], Decimal("3.72"))

    def test_original_company_news_kind_and_risk_judgments_are_mapped(self):
        run = view.SavedRun(MSFT)
        original_reader = run.read_json
        def read(name, *args, **kwargs):
            if name == "macro_news_evidence.json":
                return {"company": {"ticker": "MSFT"}, "evidence": {"news_1": {"kind": "company news", "date": "2026-11-20", "title": "Saved company article", "url": "https://example.com/msft", "window": "recent"}}}
            return original_reader(name, *args, **kwargs)
        run.read_json = read
        news = view.saved_news(run, {})
        self.assertIn("Saved company article", [n["title"] for n in news])
        arguments = view.analyst_arguments(run)
        self.assertIn("Azure faces diverse competition", arguments)  # Cited filing risk, not a positive growth claim.
        self.assertIn('href="#analyst-evidence"', arguments)

    def test_sec_cache_reuses_response_and_stops_restricted_host(self):
        with tempfile.TemporaryDirectory(dir=view.ROOT/"ui_drafts") as tmp:
            cache = sources.SecCapture(tmp)
            url = "https://data.sec.gov/test"
            cache.put(url, b'{"test":true}')
            self.assertEqual(cache.get(url), b'{"test":true}')
            cache.failure("https://www.sec.gov/blocked", 403)
            with self.assertRaisesRegex(RuntimeError, "HTTP 403"):
                cache.get("https://www.sec.gov/another")

    def synthetic_raw(self):
        # Explicit synthetic values test selection math, never report evidence.
        def row(start, end, value, filed="2026-11-01"):
            return {"start": start, "end": end, "val": value, "filed": filed, "accn": "0000000001-26-000001", "form": "10-Q"}
        periods = [("2025-10-01", "2025-12-31"), ("2026-01-01", "2026-03-31"), ("2026-04-01", "2026-06-30"), ("2026-07-01", "2026-09-30")]
        eps = [row(a, b, x) for (a, b), x in zip(periods, [1, 2, 3, 4])]
        rev = [row(a, b, 100) for a, b in periods]
        rev += [row("2025-07-01", "2025-09-30", 80), row("2024-07-01", "2024-09-30", 60), row("2024-07-01", "2025-06-30", 300)]
        annual = {"val": Decimal(400), "end": "2026-06-30", "start": "2025-07-01", "unit": "USD"}
        raw = {"cik": 1, "facts": {"us-gaap": {"Revenues": {"units": {"USD": rev}}, "EarningsPerShareDiluted": {"units": {"USD/shares": eps}}, "OperatingIncomeLoss": {"units": {"USD": [row("2026-07-01", "2026-09-30", 30), row("2025-07-01", "2025-09-30", 20)]}}, "NetCashProvidedByUsedInOperatingActivities": {"units": {"USD": [row("2026-07-01", "2026-09-30", 40), row("2025-07-01", "2025-09-30", 35)]}}, "CommonStockDividendsPerShareDeclared": {"units": {"USD/shares": [row("2026-07-01", "2026-09-30", 1)]}}}}}
        run = SimpleNamespace(company={"cik": 1}, financials={"total_revenue": {"tag": "us-gaap:Revenues"}}, facts={"source": "https://data.sec.gov/test"}, as_of=date(2026, 11, 19), fact=lambda key: annual)
        return raw, run

    def test_captured_xbrl_maps_ttm_eps_q1_cash_flow_and_prior_ttm(self):
        raw, run = self.synthetic_raw()
        result = sources.financial_evidence(raw, run, date(2026, 11, 18))
        self.assertEqual(result["trailing_eps"]["value"], "10")
        self.assertEqual(len(result["trailing_eps"]["components"]), 4)
        self.assertEqual(result["quarter"]["cash_flow"], "40")
        self.assertEqual(result["quarter"]["cash_flow_prior"], "35")
        self.assertEqual(result["quarter"]["ytd_months"], 3)
        self.assertEqual(result["revenue_ttm_prior"]["value"], "320")
        self.assertEqual(result["dividend"]["status"], "payer")

    def test_saved_msft_statements_preserve_comparative_periods_and_signs(self):
        run = view.SavedRun(MSFT)
        html = view.statement_sections(run)
        for text in ["Income Statement", "Balance Sheet", "Statement of Cash Flows", "September 30", "June 30", "2025", "Total assets", "Net cash from operations", "58,000.0", "45,057.0", "($39,367.0)"]:
            self.assertIn(text, html)
        self.assertIn("Flows cover the stated duration", html)

    def test_missing_q4_eps_is_not_annual_minus_ytd_or_forward(self):
        raw, run = self.synthetic_raw()
        raw["facts"]["us-gaap"]["EarningsPerShareDiluted"]["units"]["USD/shares"].pop(2)
        result = sources.financial_evidence(raw, run, date(2026, 11, 18))
        self.assertNotIn("trailing_eps", result)
        self.assertNotIn("trailing_pe", result)
        self.assertTrue(result["limitations"])
        limitation = " ".join(result["limitations"]).lower()
        self.assertIn("not established", limitation)
        self.assertNotIn("forward eps", limitation)

    def test_exact_zero_and_missing_eps_are_distinct(self):
        run = view.SavedRun(MSFT)
        evidence = {"prices": {"currency": "USD", "price_basis": "split-adjusted close", "source_url": "https://example.com/price", "observations": [{"date": "2026-11-27", "close_usd": 100}]}, "trailing_eps": {"value": 0, "unit": "USD/share", "basis": "GAAP diluted", "price_basis": "split-adjusted close", "start": "2025-10-01", "end": "2026-09-30", "filed": "2026-10-28", "source_url": "https://example.com/earnings"}}
        market = view.saved_market(run, evidence)
        self.assertIsNotNone(market["pe"])
        self.assertIsNone(market["pe"]["value"])
        self.assertEqual(market["pe"]["qualification"], "Zero GAAP TTM EPS")
        del evidence["trailing_eps"]
        self.assertIsNone(view.saved_market(run, evidence)["pe"])

    def test_opt_in_price_reaches_analysts_and_worksheet_without_second_fetch(self):
        import one_desk
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bars = root/"bars.json"
            sources.save(bars, {"ticker": "SYN", "basis": "yahoo_close_fallback", "session": "regular", "bars": [{"ticker": "SYN", "date": "2026-11-18", "close": "100", "volume": "1000", "basis": "yahoo_close_fallback", "session": "regular", "when_issued": False}]})
            captured = []
            def command(label, args, **kwargs):
                captured.append((label, args))
                if label == "agent team":
                    team = Path(args[args.index("--run-dir")+1]); team.mkdir()
                    sources.save(team/"facts.json", {"company": {"ticker": "SYN", "cik": 1}, "as_of": "2026-11-19", "concepts": {}})
                    (team/"verified_report.md").write_text("Saved analyst report.", encoding="utf-8")
                    return f"Verified report: {team/'verified_report.md'}\n", 0
                team = Path(args[args.index("--run")+1]); out = team/"worksheet.md"
                out.write_text("Worksheet valuation not computed.", encoding="utf-8")
                return f"Worksheet: {out}\n", 0
            with patch.object(one_desk, "RUNS", root/"runs"), patch.object(one_desk, "latest_registry", return_value=None), patch.object(one_desk, "run_command", side_effect=command), patch.object(one_desk, "worksheet_hook"), patch.object(one_desk, "get_bars") as fetch, patch("investor_briefs.generate_investor_brief", return_value=root/"brief.html"):
                one_desk.run("SYN", None, option2_context={"price": "100", "price_date": "2026-11-18", "price_source": "https://example.com/history", "bars_file": str(bars)})
            self.assertEqual(len([x for x in captured if x[0] == "agent team"]), 1)
            args = captured[0][1]
            self.assertEqual(args[args.index("--price-date")+1], "2026-11-18")
            self.assertIn("--bars", captured[1][1])
            fetch.assert_not_called()

    def test_redaction_does_not_log_existing_credentials(self):
        self.assertEqual(workflow.redact("key=SYNTHETIC_PRIVATE_VALUE", ["SYNTHETIC_PRIVATE_VALUE"]), "key=[private setting]")

    def test_own_windows_venv_launcher_is_not_a_second_desk(self):
        with patch.object(workflow.os, "getpid", return_value=100), patch.object(workflow.os, "getppid", return_value=99):
            self.assertFalse(workflow.is_other_desk(99, "option2_run.py"))
            self.assertFalse(workflow.is_other_desk(100, "option2_run.py"))
            self.assertTrue(workflow.is_other_desk(101, "one_desk.py"))
            self.assertTrue(workflow.is_other_desk(102, "option2_run.py"))
        self.assertEqual(workflow.script_entry(["python", "-B", "-u", "option2_run.py", "MSFT"]), "option2_run.py")
        self.assertIsNone(workflow.script_entry(["python", "-c", "print('option2_run.py')"]))
        self.assertEqual(workflow.script_entry(["python", "helper.py", "one_desk.py"]), "helper.py")

    def test_unicode_console_and_disconnected_terminal_do_not_break_output_drain(self):
        buffer = io.BytesIO()
        legacy = io.TextIOWrapper(buffer, encoding="ascii", write_through=True)
        with patch.object(workflow.sys, "stdout", legacy):
            workflow.emit("🌊 Flow Execution")
        self.assertIn(b"Flow Execution", buffer.getvalue())
        disconnected = Mock()
        disconnected.write.side_effect = OSError(22, "Invalid argument")
        with patch.object(workflow.sys, "stdout", disconnected):
            workflow.emit("Worker output remains drained")

    def test_wrapper_offline_completion_renders_once_without_another_desk_run(self):
        calls = []
        with tempfile.TemporaryDirectory(dir=view.ROOT/"ui_drafts") as tmp:
            def fake_stage(name, ticker, folder, private, timeout):
                calls.append(name)
                if name == "desk":
                    sources.save(folder/"desk_result.json", {"completed": True, "run_folder": str(MSFT), "report": str(MSFT/"final_report.md")})
                return 0
            branch = SimpleNamespace(stdout="draft/samuel-equity-ui\n")
            with patch.object(workflow, "ROOT", Path(tmp)), patch.object(workflow, "active_desks", return_value=[]), patch.object(workflow.subprocess, "run", return_value=branch), patch.object(workflow, "private_settings", return_value=contextlib.nullcontext({})), patch.object(workflow, "stage", side_effect=fake_stage), patch.object(workflow, "supplement", return_value=None):
                code, folder = workflow.launch("MSFT", Path(tmp)/"unused.env")
            self.assertEqual(code, 0)
            self.assertEqual(calls, ["market", "desk"])
            self.assertTrue((folder/"index.html").exists())
            page = (folder/"index.html").read_text(encoding="utf-8")
            self.assertIn("$4.92", page)
            self.assertNotIn("Snowflake", page)


if __name__ == "__main__":
    unittest.main()
