import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from equity_desk.five_year import build, render_markdown
from equity_research_data_desk import CONCEPTS
from investor_briefs import generate_investor_brief, with_equity_opening
from tests.test_at_a_glance import REPORT

# Fiscal years end near Jan 31 (52/53-week years), like a retailer.
YEARS = [('2021-02-01', '2022-01-29'), ('2022-01-30', '2023-01-28'), ('2023-01-29', '2024-02-03'),
         ('2024-02-04', '2025-02-01'), ('2025-02-02', '2026-01-31')]


def record(start, end, val, accn='A-1', filed='2026-03-27', form='10-K'):
    return {'start': start, 'end': end, 'val': val * 1_000_000, 'accn': accn, 'filed': filed, 'form': form}


def facts():
    old = [record(s, e, v, 'A-old', '2023-03-20') for (s, e), v in zip(YEARS[:2], (1000, 1100))]
    new = [record(s, e, v) for (s, e), v in zip(YEARS[2:], (1210, 1150, 1200))]
    restated = [record(*YEARS[3], 999, 'A-old', '2025-03-20')]  # replaced by the later filing (1150)
    quarterly = [record('2025-11-01', '2026-01-31', 300, form='10-Q')]
    too_late = [record(*YEARS[4], 5000, 'A-late', '2026-12-31')]  # filed after the analysis date
    usd = lambda rows: {'units': {'USD': rows}}
    return {'us-gaap': {
        'RevenueFromContractWithCustomerExcludingAssessedTax': usd(old),
        'Revenues': usd(new + restated + quarterly + too_late),
        'OperatingIncomeLoss': usd([record(s, e, v) for (s, e), v in zip(YEARS, (100, 110, 60, 92, 120))]),
        'NetIncomeLoss': usd([record(s, e, v) for (s, e), v in zip(YEARS, (50, 55, 2, 40, 60))]),
        'NetCashProvidedByUsedInOperatingActivities': usd([record(s, e, v) for (s, e), v in zip(YEARS, (150, 160, 140, 130, 170))]),
        'PaymentsToAcquirePropertyPlantAndEquipment': usd([record(s, e, v) for (s, e), v in zip(YEARS[1:], (40, 45, 50, 55))]),
    }}


class FiveYearTest(unittest.TestCase):
    def setUp(self):
        self.data = build(facts(), '2026-01-31', CONCEPTS, '2026-12-08', 'https://example.test/facts.json')

    def test_years_tags_restatements_and_filters(self):
        self.assertEqual(self.data['fiscal_year_ends'], [end for _, end in YEARS])
        revenue = self.data['measures']['total_revenue']['values']
        self.assertEqual([item['val'] for item in revenue], [str(v * 1_000_000) for v in (1000, 1100, 1210, 1150, 1200)])
        self.assertEqual(revenue[0]['tag'], 'us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax')
        self.assertEqual(revenue[4]['tag'], 'us-gaap:Revenues')
        self.assertEqual(revenue[3]['filed'], '2026-03-27')

    def test_calculations_and_missing_values(self):
        derived = self.data['derived']
        self.assertEqual(derived['operating_margin_percent'][0], '10.00')
        self.assertEqual(derived['revenue_change_percent'][:3], [None, '10.00', '10.00'])
        self.assertIsNone(derived['free_cash_flow'][0])  # capital spending not reported that year
        self.assertEqual(derived['free_cash_flow'][4], '115000000')
        text = render_markdown(self.data)
        self.assertIn('| Revenue (USD millions) | 1,000.0 | 1,100.0 | 1,210.0 | 1,150.0 | 1,200.0 |', text)
        self.assertIn('| Revenue change from the prior year | — | 10.00% |', text)
        self.assertIn('| Free cash flow (USD millions) | not reported |', text)
        self.assertIn('No model wrote these numbers.', text)
        self.assertIn('us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax, us-gaap:Revenues', text)
        self.assertIn('- FY ended 2022-01-29: 10-K A-1, filed 2026-03-27; 10-K A-old, filed 2023-03-20', text)

    def test_unavailable_never_guesses(self):
        self.assertEqual(build(facts(), '2027-01-30', CONCEPTS, '2026-12-08')['fiscal_year_ends'], [])
        self.assertIn('Unavailable', render_markdown(build(facts(), '2027-01-30', CONCEPTS, '2026-12-08')))
        self.assertIn('Unavailable: the five-year table could not be built (KeyError).',
                      render_markdown({'error': 'the five-year table could not be built (KeyError)'}))

    def test_brief_shows_the_table_and_links_to_it(self):
        report = with_equity_opening('Filings read: saved\n\n# Verified agent-team report\n\n' + REPORT)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'final_report.md'
            path.write_text(report, encoding='utf-8')
            (Path(tmp) / 'five_year.json').write_text(json.dumps(self.data), encoding='utf-8')
            brief = generate_investor_brief(path, kind='one-desk', data_dirs=[Path(tmp)]).read_text(encoding='utf-8')
        self.assertIn('id="five-year-title"', brief)
        self.assertRegex(brief, r'<td[^>]*>1,210\.0</td>')
        self.assertIn('href="#five-year-title">Five-year history</a>', brief)


if __name__ == '__main__':
    unittest.main()
