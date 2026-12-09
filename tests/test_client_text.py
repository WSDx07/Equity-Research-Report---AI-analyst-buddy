import unittest
from pathlib import Path

from equity_desk.report_metrics import render_metric


class ClientTextTest(unittest.TestCase):
    def test_dollar_amounts_are_grouped(self):
        row = ('Free cash flow', '1057000000', 'USD', 'inputs')
        self.assertTrue(render_metric('free_cash_flow_usd', row).startswith('| Free cash flow | 1,057,000,000 USD |'))

    def test_percent_ratio_and_eps_are_unchanged(self):
        self.assertIn('| 4.55 % |', render_metric('operating_margin_percent', ('Operating margin', '4.55', '%', 'x')))
        self.assertIn('| 0.5004 ratio |', render_metric('debt_to_equity', ('Debt to equity', '0.5004', 'ratio', 'x')))
        self.assertIn('| 2.32 USD/share |', render_metric('diluted_eps_current', ('diluted eps current', '2.32', 'USD/share', 'x')))

    def test_report_does_not_print_insight_placeholders(self):
        source = Path(__file__).resolve().parents[1].joinpath('desk_flow.py').read_text(encoding='utf-8')
        body = source[source.index('def compile_report'):source.index('@listen(strategy_manager)')]
        self.assertNotIn("lines.append(sourced_insight(", body)
        self.assertEqual(body.count("startswith('Insight: unavailable;')"), 3)


if __name__ == '__main__':
    unittest.main()
