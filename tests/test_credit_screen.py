import unittest
from equity_desk.credit_screen import classify_agency_evidence, select_filing_fact


class CreditScreenTests(unittest.TestCase):
    def test_cumulative_quarter_and_conflicts(self):
        filing = {'accession': 'a', 'form': '10-Q', 'period_end': '2026-09-30', 'filed': '2026-11-01'}
        def row(start, val):
            return {'accn': 'a', 'form': '10-Q', 'start': start, 'end': '2026-09-30', 'val': val}
        rows = [row('2026-01-01', 90), row('2026-07-01', 30)]
        raw = {'facts': {'us-gaap': {'Cash': {'units': {'USD': rows}}}}}
        self.assertEqual(select_filing_fact(raw, 'Cash', filing, 'cumulative')['value'], '90')
        self.assertEqual(select_filing_fact(raw, 'Cash', filing, 'quarter')['value'], '30')
        self.assertIsNone(select_filing_fact(raw, 'Cash', filing, 'annual'))
        rows.append(row('2026-01-01', 91))
        self.assertIsNone(select_filing_fact(raw, 'Cash', filing, 'cumulative'))

    def test_annual_selection_and_wrong_accession(self):
        filing = {'accession': 'a', 'form': '10-K', 'period_end': '2025-12-31', 'filed': '2026-02-01'}
        rows = [{'accn': 'a', 'form': '10-K', 'start': '2025-01-01', 'end': '2025-12-31', 'val': 12},
                {'accn': 'b', 'form': '10-K', 'start': '2025-01-01', 'end': '2025-12-31', 'val': 99}]
        raw = {'facts': {'us-gaap': {'Income': {'units': {'USD': rows}}}}}
        self.assertEqual(select_filing_fact(raw, 'Income', filing, 'annual')['value'], '12')

    def test_rating_statuses(self):
        r = {'agency': 'Example', 'issuer': 'Example Corp', 'rating': 'BBB', 'rating_date': '2025-01-01', 'outlook': 'stable', 'source': 'https://example.com', 'scope': 'issuer'}
        self.assertEqual(classify_agency_evidence(None, '2026-06-01'), 'unavailable')
        self.assertEqual(classify_agency_evidence(r, '2026-06-01'), 'stale')
        self.assertEqual(classify_agency_evidence(r | {'status': 'withdrawn'}, '2025-06-01'), 'withdrawn')
        self.assertEqual(classify_agency_evidence(r | {'scope': 'bond'}, '2025-06-01'), 'bond-specific or ambiguous')
        self.assertEqual(classify_agency_evidence(r, '2024-01-01'), 'after analysis date')
        self.assertEqual(classify_agency_evidence(r, '2025-06-01'), 'dated evidence; current status unconfirmed')


if __name__ == '__main__':
    unittest.main()
