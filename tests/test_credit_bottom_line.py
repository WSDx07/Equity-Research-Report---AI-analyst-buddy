import unittest

from investor_briefs import credit_bottom_line

CALCS = {'10-K': {'interest_coverage_x': '7.410071942446043165467625899', 'operating_cash_flow_less_capex_usd': '1057000000'}}
FLAGS = {'flags': [
    {'label': 'Negative free cash flow', 'status': 'no_flag'},
    {'label': 'Declining cash', 'status': 'triggered'},
    {'label': 'Rising debt (defined coverage)', 'status': 'insufficient_evidence'},
    {'label': 'Declining cash since the last 10-K (latest 10-Q)', 'status': 'triggered'},
]}


class CreditBottomLineTest(unittest.TestCase):
    def test_strengths_watch_and_unknowns_from_saved_data(self):
        line = credit_bottom_line(CALCS, FLAGS)
        self.assertTrue(line.startswith('Credit bottom line (not a rating): Strengths: operating income covered interest expense 7.4 times in the latest annual filing; '
                                        'operating cash flow exceeded capital spending by $1,057 million in the latest annual filing.'))
        self.assertIn('Watch: declining cash; declining cash since the last 10-K.', line)
        self.assertIn('Our automatic review could not establish: rising debt.', line)
        self.assertNotIn('negative free cash flow', line)

    def test_cash_shortfall_is_a_watch_item(self):
        line = credit_bottom_line({'10-K': {'operating_cash_flow_less_capex_usd': '-25000000'}}, None)
        self.assertIn('Watch: capital spending exceeded operating cash flow by $25 million.', line)

    def test_no_saved_data_gives_no_line(self):
        self.assertEqual(credit_bottom_line(None, None), '')


if __name__ == '__main__':
    unittest.main()
