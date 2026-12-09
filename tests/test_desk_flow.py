import json
import tempfile
import threading
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from desk_flow import EquityDeskFlow, purdue_client, ResearchWithInsight, FinancialWithInsight, AdviceWithInsight, ManagerReview, SectionEvidence
from equity_desk.equity_research_roles import Advice, Financial, Research, Review, SECTIONS


class FlowTest(unittest.TestCase):
    def test_section_calls_run_in_parallel_and_reject_wrong_quotes(self):
        with tempfile.TemporaryDirectory() as tmp:
            barrier = threading.Barrier(2, timeout=5)
            class Models:
                def generate_content(self, **kwargs):
                    payload = json.loads(kwargs['contents'])
                    if payload['item'] in ('1', '1A'):
                        barrier.wait()
                    n = payload['coverage']['start_line']
                    heading = payload['numbered_text'].splitlines()[0].split(': ', 1)[1]
                    return SimpleNamespace(parsed=SectionEvidence(claims=[{'claim': 'Valid', 'line': n, 'quote': heading},
                                                                 {'claim': 'Corrected', 'line': n + 1, 'quote': heading},
                                                                 {'claim': 'Invalid', 'line': n, 'quote': 'invented'}], gaps=[]), text=None)
            flow = EquityDeskFlow(client=SimpleNamespace(models=Models()))
            flow.state.folder = tmp
            flow.model = 'test'
            flow.desk = SimpleNamespace(filing_text={'10-K': '\n'.join(['Item 1. Business', 'Business', 'Item 1A. Risk Factors', 'Risk', 'Item 1B. Other', 'Item 7. MD&A', 'Discussion', 'Item 7A. Market Risk', 'Item 8. Financial Statements', 'Statements', 'Item 9. Other'])})
            evidence = flow.collect_section_evidence()
            self.assertEqual(list(evidence), ['1', '1A', '7', '8'])
            self.assertTrue(all(len(row['claims']) == 2 for row in evidence.values()))
            self.assertTrue(all(row['claims'][0]['line'] == row['claims'][1]['line'] for row in evidence.values()))
            self.assertTrue(all(any('omitted' in gap for gap in row['gaps']) for row in evidence.values()))

    def test_advisor_receives_only_verified_citations_and_neighbors(self):
        flow = EquityDeskFlow(client=SimpleNamespace())
        flow.desk = SimpleNamespace(filing_text={'10-K': '\n'.join(['secret opening'] + [f'line {i}' for i in range(2, 20)] + ['cited fact', 'neighbor', 'secret ending']), 'EX-99.1': 'uncited release'})
        flow.contexts = {'source_form': '10-K', 'financial': {'calculator_results': {'operating_margin_percent': '1'}}}
        flow.state.research = {'claims': [{'document': '10-K', 'line': 20, 'quote': 'cited fact'}], 'gaps': [], 'insight': ''}
        flow.state.financial = {'observations': [], 'gaps': [], 'insight': ''}
        with patch.object(flow, 'role', return_value={'recommendation': 'Hold', 'thesis': '', 'deciding_metric': 'operating_margin_percent', 'risks': []}) as role:
            flow.do_advisor()
        context = role.call_args.args[3]
        excerpt = context['cited_filing_excerpts']['10-K']
        self.assertIn('20: cited fact', excerpt)
        self.assertIn('21: neighbor', excerpt)
        self.assertNotIn('secret opening', excerpt)
        self.assertNotIn('EX-99.1', context['cited_filing_excerpts'])
        self.assertNotIn('filing_10k', context)

    def test_role_serializes_decimal_exactly_in_saved_and_sent_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            class Models:
                def generate_content(self, **kwargs):
                    self.payload = json.loads(kwargs["contents"])
                    return SimpleNamespace(parsed=Financial(observations=["Evidence available."], gaps=[]), text=None)
            models = Models()
            flow = EquityDeskFlow(client=SimpleNamespace(models=models))
            flow.state.folder = tmp
            flow.model = "test"
            flow.role("financial", "financial_analyst.txt", "Analyze", {"provider_value": Decimal("0.10000000000000000001")}, "Observations", Financial)
            saved = json.loads((Path(tmp) / "financial_1_input.json").read_text(encoding="utf-8"))
            self.assertEqual(saved, models.payload)
            self.assertEqual(models.payload["context"]["provider_value"], "0.10000000000000000001")

    def test_purdue_configuration_uses_purdue_key_and_model(self):
        client, model = purdue_client({"API_KEY": "other-key", "PURDUE_API_KEY": "purdue-key", "PURDUE_MODEL": "chosen-model"})
        self.assertEqual(model, "chosen-model")
        self.assertEqual(client.current, "Purdue")
        self.assertIsNone(client.google)
        self.assertEqual(client.purdue_key, "purdue-key")
        self.assertEqual(client.purdue_model, "chosen-model")
        with self.assertRaisesRegex(ValueError, "PURDUE_API_KEY"):
            purdue_client({"API_KEY": "other-key"})

    def test_verify_only_uses_purdue_client(self):
        import sys
        from desk_flow import main
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "verified_report.md"
            settings = {"PURDUE_API_KEY": "purdue-key", "PURDUE_MODEL": "chosen-model"}
            with patch.object(sys, "argv", ["desk_flow.py", "--verify-only", tmp]), patch("desk_flow.dotenv_values", return_value=settings), patch("desk_flow.verify", return_value=output) as run:
                main()
            args = run.call_args.args
            self.assertEqual(args[2].current, "Purdue")
            self.assertEqual(args[3], "chosen-model")

    def test_fixed_sequence_and_single_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            calls = []
            class Desk:
                def __init__(self, *args, run_dir=None):
                    self.run_dir = Path(run_dir) if run_dir else folder
                    self.run_dir.mkdir(parents=True, exist_ok=True)
                    self.step = 1
                    self.ticker = "TEST"
                    self.filing_text = {"10-K": "Statement.", "EX-99.1": "City, January 1, 2026 - Issuer announced earnings.\nRelease."}
                    self.downloads = {"EX-99.1": "https://example.test"}
                def folder(self): return self.run_dir
                def run(self):
                    calls.append(f"step{self.step}")
                    if self.step == 5:
                        (folder / "calculations.json").write_text(json.dumps({"operating_margin_percent": "1", "inputs": {}}))
                def company_info(self): return {"name": "Example", "ticker": "TEST"}
                def fact_data(self): return {"as_of": "2026-01-01", "concepts": {}}
                def choose_filings(self):
                    return {k: {"accessionNumber": "id", "index_url": "https://example.test", "filingDate": "2026-01-01"} for k in ("10-K", "10-Q", "8-K")}
            class Models:
                def generate_content(self, **kwargs):
                    schema = kwargs["config"].response_schema
                    calls.append(schema.__name__)
                    insight = "Insight: Statement. — 10-K line 1: Statement."
                    if schema is ResearchWithInsight:
                        value = ResearchWithInsight(claims=[{"section": s, "claim": "Statement.", "document": "10-K", "line": 1, "quote": "Statement."} for s in (SECTIONS[0], SECTIONS[1], SECTIONS[3])], gaps=[], insight=insight)
                    elif schema is FinancialWithInsight:
                        value = FinancialWithInsight(observations=["Profitability is positive."], gaps=[], insight=insight)
                    elif schema is AdviceWithInsight:
                        value = AdviceWithInsight(recommendation="Hold", thesis="Evidence is mixed.", deciding_metric="operating_margin_percent", risks=[], insight=insight)
                    else:
                        value = ManagerReview(research_issues=["Clarify"], financial_issues=[], advisor_issues=[], overall_issues=[], research_insight={"status":"pass"}, financial_insight={"status":"fail", "reason":"Only repeats the release figure"}, advisor_insight={"status":"pass"})
                    return SimpleNamespace(parsed=value, text=None)
            def fake_verify(*args):
                calls.append("Verifier")
                return folder / "verified_report.md"
            with patch("desk_flow.Desk", Desk), patch("desk_flow.verify", fake_verify), patch("desk_flow.fetch_statements", return_value={"financials": {}}):
                flow = EquityDeskFlow(client=SimpleNamespace(models=Models()))
                flow.kickoff(inputs={"ticker": "TEST"})
            self.assertEqual(calls, [*(f"step{i}" for i in range(1, 8)), "ResearchWithInsight", "FinancialWithInsight", "AdviceWithInsight", "ManagerReview", "ResearchWithInsight", "FinancialWithInsight", "AdviceWithInsight", "Verifier"])
            self.assertTrue((folder / "research_2_input.json").exists())
            self.assertTrue((folder / "equity_research_report.md").exists())
            self.assertEqual(sum(line.startswith("Insight:") for line in (folder / "equity_research_report.md").read_text(encoding="utf-8").splitlines()), 3)
            # The recommendation comes before the analysis, so a reader sees the answer first.
            report = (folder / "equity_research_report.md").read_text(encoding="utf-8")
            self.assertLess(report.index("## Investment Recommendation"), report.index("## Overview"))
            self.assertLess(report.index("**Hold**"), report.index("## Overview"))
            self.assertEqual(json.loads((folder / "financialdatasets_comparison.json").read_text())["status"], "completed")
            financial_input = json.loads((folder / "financial_1_input.json").read_text())
            self.assertIn("financialdatasets_crosscheck", financial_input["context"])
            self.assertIn("Only repeats the release figure", json.loads((folder / "financial_2_input.json").read_text())["context"]["revision_feedback"][0])
            self.assertIn("financial", json.loads((folder / "insight_review_final.json").read_text()))


if __name__ == "__main__":
    unittest.main()
