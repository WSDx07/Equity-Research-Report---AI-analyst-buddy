import json
import re
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

import investor_briefs as briefs


class InvestorBriefTests(unittest.TestCase):
    def test_valuation_conflict_is_explained_and_scenario_suppressed(self):
        worksheet = ('## Judgment\nThe available data do not provide a computed low‑case per‑share valuation.\n'
                     '## Owner cash flow and value range\n'
                     '- Dated market price: 19.51 USD per share on 2026-12-08\n'
                     '- Diluted shares: fallback proxy: historical weighted-average diluted EPS shares\n'
                     '- Low case value per share: 43.03 USD per share\n')
        data = briefs._price_inputs(worksheet, {})
        self.assertTrue(data['judgment_conflict'])
        self.assertTrue(data['share_proxy'])
        self.assertIn('clarify the valuation', briefs._question('', worksheet, 'equity', 'Hold'))

    def test_credit_source_warnings_move_to_appendix_with_linked_claims(self):
        report = ('# Example (EXM)\nAnalysis date: 2026-12-06\n'
                  '## Credit Review Judge\n**Some claims in this perspective need source checks. Treat marked claims as unverified.**\n'
                  '### In plain English\nDebt is manageable. **Source check failed; unverified.** Amount not found. [Source E1](https://example.com/source)\n'
                  '### What supports this view\n- Cash is high. **Source check failed; unverified.** Amount not supported. [Source E2](https://example.com/cash)\n')
        page = briefs._brief_html(report, Path('credit_report.md'), 'credit', [])
        main, appendix = page.split('<h2 id="source-check-title" tabindex="-1">', 1)
        self.assertNotIn('Source-check warning:', main)
        self.assertNotIn('Source check failed; unverified.', main)
        self.assertNotIn('Debt is manageable.', main)
        self.assertNotIn('Cash is high.', main)
        self.assertIn('id="source-check-1"', appendix)
        self.assertIn('Debt is manageable.', appendix)
        self.assertIn('Amount not found.', appendix)
        self.assertIn('Amount not supported.', appendix)
        self.assertIn('https://example.com/cash', appendix)

    def test_credit_scenarios_are_explained_as_possible_outcomes(self):
        report = ('## Credit Review Judge\n### In plain English\nThe evidence is mixed.\n'
                  '### What could change\n- Refinancing costs could rise. **Scenario.** [Source](https://example.com/a)\n')
        page = briefs._brief_html(report, Path('credit_report.md'), 'credit', [])
        self.assertIn('Possible future outcome (not a prediction)', page)
        self.assertIn('These are possible future outcomes the analyst considered.', page)
        self.assertNotIn('<strong>Scenario.</strong>', page)
        self.assertIn('https://example.com/a', page)
    def test_financial_analysis_preserves_saved_reasoning_metric_and_credit_warnings(self):
        report = ('## Investment Recommendation\n**Hold** — Mixed outlook.\n'
                  '### Why Hold, not Buy or Sell\nProfitability supports the view, but leverage creates risk.\n\n'
                  'Deciding metric selected by the advisor:\n\n'
                  '| Measure | Result | Inputs, source and calculation |\n|---|---|---|\n'
                  '| Operating margin | 20 % | 20 USD / 100 USD; FY 2025 | <!-- DESK_METRIC {} -->\n'
                  '## Credit Review Judge\nSome claims in this perspective need source checks.\n'
                  '### What supports this view\n- Cash supports liquidity. [Filing](https://example.com/cash)\n'
                  '### What this view questions\n- Debt increased. **Source check failed; unverified.**\n')
        result = briefs._financial_analyst_analysis(report, 'one-desk', [])
        self.assertIn('AI analysis of the financial evidence', result)
        self.assertIn('Profitability supports the view', result)
        self.assertIn('Operating margin', result)
        self.assertIn('FY 2025', result)
        self.assertNotIn('DESK_METRIC', result)
        self.assertIn('https://example.com/cash', result)
        self.assertIn('Source-check warning', result)
        self.assertIn('Source check failed; unverified', result)

    def test_chart_change_handles_negative_and_zero_baselines(self):
        def chart(a, b):
            return {'unit': 'USD', 'observations': [{'value': str(a)}, {'value': str(b)}]}
        self.assertIn('+25.0%', briefs._chart_change(chart(100, 125)))
        self.assertIn('percentage change is omitted', briefs._chart_change(chart(-100, 20)))
        self.assertIn('percentage change is omitted', briefs._chart_change(chart(0, 20)))
        self.assertIn('No change', briefs._chart_change(chart(100, 100)))

    def test_outlook_summary_uses_saved_decision_with_source(self):
        report = ('## Investment Recommendation\n**Hold** — Existing thesis.\n'
                  '## Effect on the overall decision\n'
                  '- The saved Hold remains unchanged. [Source](https://example.com/evidence)\n'
                  '## What could change the view\n- Future margins could improve.\n')
        result = briefs._analyst_outlook(report)
        self.assertIn('AI analyst summary', result)
        self.assertIn('The saved Hold remains unchanged', result)
        self.assertIn('https://example.com/evidence', result)
        self.assertLess(result.index('AI analyst summary'), result.index('What could change the view'))

    def test_rating_and_outlook_show_saved_reasoning_and_evidence(self):
        report = ('## Investment Recommendation\n**Hold** — Mixed outlook.\n'
                  '### Why Hold, not Buy or Sell\nProfitability is strong, but customer concentration is a risk.\n'
                  '### What would change the rating\n- Buy if margins improve.\n- Sell if concentration worsens.\n'
                  '## Macro conditions\nContext.\n'
                  '### Effect on the overall decision\n- The saved Hold remains unchanged. [Report](https://example.com/report)\n'
                  '### Company developments and implications\n- New product could support demand. [Filing](https://example.com/filing)\n'
                  '### Macro transmission\n- Rates may affect valuations. [Rate](https://example.com/rate)\n'
                  '### What could change the view\n- Future margins could improve.\n')
        view = briefs._analyst_views(report, 'equity', [])
        self.assertIn('customer concentration is a risk', view)
        self.assertIn('Buy if margins improve', view)
        outlook = briefs._analyst_outlook(report)
        self.assertIn('New product could support demand', outlook)
        self.assertIn('Rates may affect valuations', outlook)
        self.assertIn('https://example.com/filing', outlook)
        self.assertEqual(outlook.count('New product could support demand'), 1)

    def test_credit_summary_uses_judge_findings_and_keeps_warnings(self):
        report = ('## Effect on the overall decision\n- Liquidity pressure needs attention. [Source](https://example.com/a)\n'
                  '## Simulated company CFO\n### What supports this view\n- CFO claim.\n'
                  '## Credit Review Judge\nSome claims in this perspective need source checks.\n'
                  '### In plain English\nLiquidity is uncertain.\n'
                  '### What supports this view\n- Cash supports liquidity. [Source](https://example.com/cash)\n'
                  '### What this view questions\n- Debt may increase. **Source check failed; unverified.**\n'
                  '### What could change\n- Refinancing costs could rise.\n'
                  '### What we still need to know\n- What are the maturities?\n')
        outlook = briefs._analyst_outlook(report)
        self.assertIn('Credit strengths and evidence', outlook)
        self.assertIn('Cash supports liquidity', outlook)
        self.assertIn('Credit pressures and challenges', outlook)
        self.assertIn('Source check failed; unverified', outlook)
        self.assertIn('Some credit judge claims require source checks', outlook)
        self.assertIn('What could change the credit view', outlook)
        self.assertIn('Open credit questions', outlook)
        self.assertNotIn('CFO claim', outlook)

    def _equity_fixture(self, folder: Path):
        folder.mkdir(parents=True, exist_ok=True)
        facts = {
            "company": {"name": "Example Retail, Inc.", "ticker": "EXM", "cik": 123456},
            "as_of": "2026-12-06",
            "concepts": {
                "total_revenue": {
                    "tag": "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax", "unit": "USD",
                    "prior": {"val": 1000000, "start": "2024-01-01", "end": "2024-12-31", "accn": "0000000001-25-000001", "filed": "2025-02-01", "form": "10-K"},
                    "current": {"val": 1250000, "start": "2025-01-01", "end": "2025-12-31", "accn": "0000000001-26-000001", "filed": "2026-02-01", "form": "10-K"},
                }
            },
        }
        (folder / "facts.json").write_text(json.dumps(facts), encoding="utf-8")
        worksheet = """# Worksheet: EXM | analysis date 2026-12-06

## Spinoff facts
- Dated market price: 70 USD per share on 2026-12-04 [price ticker=EXM date=2026-12-04 reader=target]

## Owner cash flow and value range
- Low case value per share: 100 USD per share.

## Liquidity
- Client purchase: 1000000 USD
- Median daily dollar volume: 10000000 USD
- Liquidity support: supported.

## Live release view
- Conviction: high | price at or below low-case threshold: pass; purchase size within liquidity limit: pass; no material debt, covenant, parent-liability, or restriction gaps: pass.
"""
        (folder / "worksheet-example.md").write_text(worksheet, encoding="utf-8")

    def _credit_fixture(self, folder: Path):
        folder.mkdir(parents=True, exist_ok=True)
        def metric(value, end, filed, accession):
            return {"value": str(value), "unit": "USD", "end": end, "filed": filed, "accession": accession}
        facts = {
            "company": {"name": "Example Retail, Inc.", "ticker": "EXM", "cik": 123456},
            "as_of": "2026-12-06",
            "metrics_by_filing": {
                "10-K": {
                    "cash": metric(90000000, "2025-12-31", "2026-02-01", "0000000001-26-000001"),
                    "debt_current": metric(10000000, "2025-12-31", "2026-02-01", "0000000001-26-000001"),
                    "debt_noncurrent": metric(100000000, "2025-12-31", "2026-02-01", "0000000001-26-000001"),
                },
                "10-Q": {
                    "cash": metric(80000000, "2026-06-30", "2026-08-01", "0000000001-26-000002"),
                    "debt_current": metric(11000000, "2026-06-30", "2026-08-01", "0000000001-26-000002"),
                    "debt_noncurrent": metric(120000000, "2026-06-30", "2026-08-01", "0000000001-26-000002"),
                },
            },
        }
        calculations = {
            "10-K": {"defined_debt_usd": "110000000"},
            "10-Q": {"defined_debt_usd": "131000000"},
        }
        flags = {"flags": [
            {"key": "declining_cash_since_10k", "inputs": [
                {"concept": "cash_and_cash_equivalents", "slot": "prior", "value": "90000000", "unit": "USD", "end": "2025-12-31"},
                {"concept": "cash_and_cash_equivalents", "slot": "current", "value": "80000000", "unit": "USD", "end": "2026-06-30"},
            ]},
            {"key": "rising_debt_since_10k", "inputs": [
                {"concept": "long_term_debt_current", "slot": "prior", "value": "10000000", "unit": "USD", "end": "2025-12-31"},
                {"concept": "long_term_debt_noncurrent", "slot": "prior", "value": "100000000", "unit": "USD", "end": "2025-12-31"},
                {"concept": "long_term_debt_current", "slot": "current", "value": "11000000", "unit": "USD", "end": "2026-06-30"},
                {"concept": "long_term_debt_noncurrent", "slot": "current", "value": "120000000", "unit": "USD", "end": "2026-06-30"},
            ]},
        ]}
        (folder / "facts.json").write_text(json.dumps(facts), encoding="utf-8")
        (folder / "calculations.json").write_text(json.dumps(calculations), encoding="utf-8")
        (folder / "financial_flags.json").write_text(json.dumps(flags), encoding="utf-8")

    def _report(self):
        return """# Example Retail, Inc. (EXM)
Analysis date: 2026-12-06

## Overview
- Revenue was $1.25 million. [SEC filing](https://www.sec.gov/example)

## Investment Recommendation
**Hold** — The evidence is mixed and the report keeps a neutral view.
- Risk: <script>window.compromised=true</script> customer demand may change. 10-K line 120.

## Evidence gaps
- No forward estimate was available.
"""

    def _credit_report(self):
        return """# Credit Challenge Desk: Example Retail, Inc. (EXM)

**Analysis date:** 2026-12-06

> **The question:** What do the available filings show about the reported financial cushion?

## What the filings show
- Cash was reported at $80 million at 2026-06-30. [10-Q](https://www.sec.gov/example-q)

## Possible future pressure
- Falling cash or rising debt could reduce the reported cushion.

## Credit Review Judge
The report does not assign a rating or predict default.
"""

    def test_price_scenario_matches_worksheet_math(self):
        rules = briefs._worksheet_rules()
        worksheet_math = __import__("sys").modules["_investor_brief_worksheet_math"]
        base_inputs = {
            "as_of": "2026-12-06",
            "inputs": {
                "after_tax_earnings": {"value": "100", "tag": "historical", "period": "FY2026", "filing": "10-K", "section": "Income"},
                "depreciation": {"value": "10", "tag": "historical", "period": "FY2026", "filing": "10-K", "section": "Cash flows"},
                "capital_spending": {"value": "10", "tag": "historical", "period": "FY2026", "filing": "10-K", "section": "Cash flows"},
                "diluted_shares": {"value": "10", "tag": "historical", "period": "FY2026", "filing": "10-K", "section": "Cover"},
                "market_price": {"value": "70", "date": "2026-12-04", "reader_source": "fixture", "basis": "official_unadjusted"},
            },
            "bars": [],
            "material_unknowns": [],
        }
        from datetime import date, timedelta
        bars = []
        day = date(2026, 11, 1)
        while len(bars) < rules["lookback_days"]:
            if day.weekday() < 5:
                bars.append({"date": day.isoformat(), "close": "10", "volume": "1000000", "basis": "official_unadjusted", "session": "regular", "when_issued": False})
            day += timedelta(days=1)
        base_inputs["bars"] = bars
        for price in ("70", "85", "90", "100"):
            base_inputs["inputs"]["market_price"]["value"] = price
            worksheet_result = worksheet_math.calculate(base_inputs, rules)
            result = briefs.price_scenario(
                price,
                worksheet_result["value_range"]["low"]["value_per_share_usd"],
                worksheet_result["liquidity"]["supported"],
                not base_inputs["material_unknowns"],
                rules["safety_price_multiple"],
            )
            self.assertEqual(result["view"], worksheet_result["low_case_comparison"]["view"])
            self.assertEqual(result["conviction"], worksheet_result["conviction"]["level"])
            self.assertEqual(Decimal(result["margin_of_safety_percent"]), Decimal(worksheet_result["low_case_comparison"]["margin_of_safety_percent"]))

    def test_price_inputs_use_the_target_worksheet_conditions(self):
        worksheet = """## Spinoff facts
- Dated market price: 70 USD per share on 2026-12-04
## Owner cash flow and value range
- Low case value per share: 100 USD per share.
## Debt and parent
- Debt covenants: not known.
## Liquidity
- Liquidity support: supported.
## Live release view
- Conviction: high | price at or below low-case threshold: pass; purchase size within liquidity limit: fail; no material debt, covenant, parent-liability, or restriction gaps: pass.
"""
        result = briefs._price_inputs(worksheet, briefs._worksheet_rules())
        self.assertIsNotNone(result)
        self.assertTrue(result["liquidity_supported"])
        self.assertFalse(result["no_material_unknowns"])

    def test_credit_scenario_arithmetic(self):
        result = briefs.credit_scenario("100000000", "200000000", "25", "50")
        self.assertEqual(result["stressed_cash_usd"], "75000000.00")
        self.assertEqual(result["stressed_defined_debt_usd"], "300000000.0")
        self.assertEqual(result["stressed_net_debt_usd"], "225000000.00")

    def test_generates_equity_credit_and_one_desk_briefs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            team, credit = root / "team", root / "credit"
            self._equity_fixture(team)
            self._credit_fixture(credit)

            equity_report = team / "verified_report.md"
            equity_report.write_text(self._report(), encoding="utf-8")
            equity_html = briefs.generate_investor_brief(equity_report, kind="equity", data_dirs=[team])
            equity_page = equity_html.read_text(encoding="utf-8")
            self.assertIn('href="verified_report.md" target="_blank"', equity_page)
            self.assertIn('href="investor_brief.html" target="_blank"', equity_report.read_text(encoding="utf-8"))
            self.assertIn("Situation", equity_page)
            self.assertIn("Complication", equity_page)
            self.assertIn("Question", equity_page)
            self.assertIn("Resolution", equity_page)
            self.assertIn("Assumed share price", equity_page)
            self.assertIn("data-recommendation-locked=\"true\">Hold", equity_page)
            self.assertIn("Revenue", equity_page)
            self.assertIn("tabindex=\"0\"", equity_page)
            self.assertIn("USD 1,000,000.00", equity_page)
            self.assertIn("1,250,000 USD", equity_page)
            self.assertIn("@media(max-width:780px)", equity_page)
            self.assertIn('id="analyst"', equity_page)
            self.assertLess(equity_page.index('id="analyst"'), equity_page.index('id="overview"'))
            self.assertLess(equity_page.index('id="overview"'), equity_page.index('id="financials"'))
            self.assertIn('Financial evidence</h2>', equity_page)
            equity_contents = equity_page.split('<nav class="report-nav"', 1)[1].split('</nav>', 1)[0]
            equity_targets = re.findall(r'href="#([^"]+)"', equity_contents)
            self.assertEqual(equity_targets[:3], ['at-a-glance', 'investment-recommendation', 'overview'])
            self.assertIn('price-title', equity_targets)
            self.assertIn('charts-title', equity_targets)
            self.assertIn('worksheet-calculations', equity_targets)
            self.assertIn('report-sources', equity_targets)
            self.assertNotIn('credit-title', equity_targets)
            self.assertNotIn('>SCQR<', equity_contents)
            for target in equity_targets:
                self.assertEqual(equity_page.count(f'id="{target}" tabindex="-1"'), 1)
            self.assertIn("&lt;script&gt;window.compromised=true&lt;/script&gt;", equity_page)
            self.assertNotIn("<script>window.compromised=true</script>", equity_page)

            credit_report = credit / "credit_report.md"
            credit_report.write_text(self._credit_report(), encoding="utf-8")
            credit_html = briefs.generate_investor_brief(credit_report, kind="credit", data_dirs=[credit])
            credit_page = credit_html.read_text(encoding="utf-8")
            self.assertIn("Credit stress scenarios", credit_page)
            self.assertIn("cash-decline", credit_page)
            self.assertIn("debt-increase", credit_page)
            self.assertIn("stressed defined debt", credit_page)
            self.assertIn("not forecasts or credit ratings", credit_page)
            self.assertIn("triggered: stressed cash is below the prior reported balance", credit_page)
            self.assertNotIn('<input id="share-price"', credit_page)
            self.assertIn("Comparable dated values", credit_page)
            credit_contents = credit_page.split('<nav class="report-nav"', 1)[1].split('</nav>', 1)[0]
            self.assertIn('href="#credit-title"', credit_contents)
            self.assertNotIn('href="#investment-recommendation"', credit_contents)
            self.assertNotIn('href="#price-title"', credit_contents)

            combined_report = root / "final_report.md"
            team_appendix = briefs.prefix_brief_link(briefs._brief_anchor("# Team report\n"), "team")
            credit_appendix = briefs.prefix_brief_link(briefs._brief_anchor("# Credit report\n"), "credit")
            combined_report.write_text(self._report() + "\n\n" + team_appendix + "\n\n" + credit_appendix + "\n\n" + self._credit_report(), encoding="utf-8")
            combined_html = briefs.generate_investor_brief(combined_report, kind="one-desk", data_dirs=[team, credit])
            combined_page = combined_html.read_text(encoding="utf-8")
            self.assertIn("Assumed share price", combined_page)
            self.assertIn("Credit stress scenarios", combined_page)
            self.assertIn("final_report.md", combined_page)
            combined_markdown = combined_report.read_text(encoding="utf-8")
            self.assertIn('href="team/investor_brief.html"', combined_markdown)
            self.assertIn('href="credit/investor_brief.html"', combined_markdown)

            missing_debt = root / "credit_missing_debt"
            self._credit_fixture(missing_debt)
            calculations_path = missing_debt / "calculations.json"
            calculations = json.loads(calculations_path.read_text(encoding="utf-8"))
            calculations["10-K"]["defined_debt_usd"] = None
            calculations["10-Q"]["defined_debt_usd"] = None
            calculations_path.write_text(json.dumps(calculations), encoding="utf-8")
            missing_report = missing_debt / "credit_report.md"
            missing_report.write_text(self._credit_report(), encoding="utf-8")
            missing_page = briefs.generate_investor_brief(missing_report, kind="credit", data_dirs=[missing_debt]).read_text(encoding="utf-8")
            self.assertIn("Defined-debt stress control", missing_page)
            self.assertIn("Appendix: Items not computed", missing_page)
            self.assertNotIn('<input id="debt-increase"', missing_page)
            self.assertIn("setText('stressed-debt'", missing_page)

    def test_missing_inputs_are_unavailable_and_do_not_create_charts(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "equity.md"
            report.write_text("# Example (EXM)\n\n## Overview\nNo structured facts.\n", encoding="utf-8")
            html_path = briefs.generate_investor_brief(report, kind="equity")
            page = html_path.read_text(encoding="utf-8")
            self.assertIn("Appendix: Items not computed", page)
            self.assertNotIn("Comparable dated values", page)
            self.assertIn("Share price scenario", page)
            self.assertNotIn('<h2 id="price-title">', page)
            self.assertIn("open interactive investor brief", report.read_text(encoding="utf-8").casefold())

    def test_local_markdown_viewer_opens_brief_in_new_tab(self):
        import desk_ui
        with tempfile.TemporaryDirectory(dir=desk_ui.RUNS) as tmp:
            run = Path(tmp)
            report_path = run / "final_report.md"
            report_path.write_text(briefs._brief_anchor("# Report\n"), encoding="utf-8")
            rendered = desk_ui.render_report(report_path.read_text(encoding="utf-8"), report_path)
            self.assertIn('target="_blank"', rendered)
            self.assertIn("/api/run-files/", rendered)
            self.assertIn("investor_brief.html", rendered)


if __name__ == "__main__":
    unittest.main()
