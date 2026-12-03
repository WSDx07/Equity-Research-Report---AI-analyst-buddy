import unittest
from copy import deepcopy
from credit_desk import calculate_metrics, extract_metrics, render, build_flags, search_distress_history, choose_newest_rating


def fact(value, start=None, end='2026-09-30', unit='USD'):
    return {'value': str(value), 'start': start, 'end': end, 'unit': unit, 'accession': 'a'}


class CreditDeskTests(unittest.TestCase):
    def test_credit_report_appends_perspectives(self):
        import tempfile
        from pathlib import Path
        from credit_desk import append_perspectives
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'credit_perspectives.md').write_text('# Three-perspective credit review\n\n## Credit Review Judge\n', encoding='utf-8')
            append_perspectives(folder, '# Original credit report\n')
            text = (folder / 'credit_report.md').read_text(encoding='utf-8')
            self.assertLess(text.index('# Original credit report'), text.index('# Three-perspective credit review'))
            self.assertIn('## Credit Review Judge', text)

    def test_latest_available_rating_beats_old_search_and_future_catalog(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for day, grade in [('2025-07-02', 'BBB'), ('2026-07-09', 'BBB-'), ('2027-01-01', 'BB+')]:
                path = Path(tmp) / (day + '.json')
                path.write_text(json.dumps({'rating_date': day, 'rating': grade}), encoding='utf-8')
                paths.append(path)
            verifier = lambda r, c, d: r | {'status': 'dated action; current status unconfirmed'}
            found = {'rating_date': '2025-08-01', 'rating': 'BBB', 'status': 'dated action'}
            self.assertEqual(choose_newest_rating(found, paths, {}, '2026-12-02', verifier)['rating'], 'BBB-')
            self.assertEqual(choose_newest_rating(None, paths, {}, '2025-12-02', verifier)['rating'], 'BBB')

    def test_independent_measures_and_negative_income(self):
        d = {'cash': fact(5), 'debt_current': fact(10), 'debt_noncurrent': fact(20),
             'operating_income': fact(-10, '2026-07-01'), 'interest_expense': fact(5, '2026-07-01'),
             'cash_from_operations': fact(40, '2026-07-01'), 'capex': fact(12, '2026-07-01')}
        result = calculate_metrics({'10-Q': d})['10-Q']
        self.assertEqual(result['net_debt_usd'], '25')
        self.assertEqual(result['interest_coverage_x'], '-2')
        self.assertEqual(result['operating_cash_flow_less_capex_usd'], '28')
        del d['interest_expense']; del d['debt_current']
        result = calculate_metrics({'10-Q': d})['10-Q']
        self.assertIsNone(result['defined_debt_usd'])
        self.assertIsNone(result['interest_coverage_x'])
        self.assertEqual(result['operating_cash_flow_less_capex_usd'], '28')

    def test_incompatible_periods_units_and_negative_capex(self):
        d = {'debt_current': fact(1), 'debt_noncurrent': fact(2, unit='EUR'),
             'cash_from_operations': fact(8, '2026-01-01'), 'capex': fact(3, '2026-07-01')}
        r = calculate_metrics({'10-Q': d})['10-Q']
        self.assertIsNone(r['defined_debt_usd'])
        self.assertIsNone(r['operating_cash_flow_less_capex_usd'])
        d['capex'] = fact(-3, '2026-01-01')
        self.assertIsNone(calculate_metrics({'10-Q': d})['10-Q']['operating_cash_flow_less_capex_usd'])

    def test_quarter_cash_flow_requires_fiscal_year_start(self):
        filings = [{'form': '10-K', 'period_end': '2025-12-31', 'accession': 'b', 'filed': '2026-02-01'},
                   {'form': '10-Q', 'period_end': '2026-09-30', 'accession': 'a', 'filed': '2026-11-01'}]
        row = {'accn': 'a', 'form': '10-Q', 'start': '2026-07-01', 'end': '2026-09-30', 'val': 10}
        raw = {'facts': {'us-gaap': {'NetCashProvidedByUsedInOperatingActivities': {'units': {'USD': [row]}}}}}
        self.assertNotIn('cash_from_operations', extract_metrics(raw, filings)['10-Q'])
        row['start'] = '2026-01-01'
        self.assertIn('cash_from_operations', extract_metrics(raw, filings)['10-Q'])

    def test_report_discloses_verifier_and_rating_scope(self):
        flags = build_flags({}, '2026-12-02')
        result = render({'name': 'Synthetic', 'ticker': 'SYN'}, '2026-12-02', [], {}, {}, flags, {'findings': []})
        self.assertIn('bond rating is not an issuer rating', result)
        self.assertIn('team verifier did not verify', result)
        self.assertNotIn('investment-grade-like', result)

    def test_interest_alternatives_and_conflicts(self):
        filing = {'form': '10-K', 'period_end': '2025-12-31', 'accession': 'a', 'filed': '2026-02-01'}
        def tag(value):
            return {'units': {'USD': [{'accn': 'a', 'form': '10-K', 'start': '2025-01-01', 'end': '2025-12-31', 'val': value}]}}
        raw = {'facts': {'us-gaap': {'InterestExpense': tag(5)}}}
        self.assertEqual(extract_metrics(raw, [filing])['10-K']['interest_expense']['value'], '5')
        raw['facts']['us-gaap']['InterestExpenseNonoperating'] = tag(7)
        self.assertNotIn('interest_expense', extract_metrics(raw, [filing])['10-K'])
        raw['facts']['us-gaap']['InterestExpenseNonoperating'] = tag(5)
        self.assertEqual(extract_metrics(raw, [filing])['10-K']['interest_expense']['value'], '5')

    def test_notes_are_separate_from_defined_debt(self):
        d = {'notes_current': fact(10), 'notes_noncurrent': fact(20), 'cash': fact(5)}
        result = calculate_metrics({'10-Q': d})['10-Q']
        self.assertIsNone(result['defined_debt_usd'])
        self.assertEqual(result['notes_and_loans_usd'], '30')
        self.assertEqual(result['notes_and_loans_less_cash_usd'], '25')

    def test_prior_cash_from_same_filing_is_available_to_flag(self):
        filing = {'form': '10-K', 'period_end': '2026-09-30', 'accession': 'a', 'filed': '2026-11-01'}
        x = fact(5); x.update({'tag': 'us-gaap:CashAndCashEquivalentsAtCarryingValue', 'filed': filing['filed']})
        row = {'accn': 'a', 'form': '10-K', 'end': '2025-09-30', 'val': 8}
        raw = {'facts': {'us-gaap': {'CashAndCashEquivalentsAtCarryingValue': {'units': {'USD': [row]}}}}}
        result = build_flags({'10-K': {'cash': x}}, '2026-12-02', raw, [filing])
        self.assertEqual(next(f for f in result['flags'] if f['key'] == 'declining_cash')['status'], 'triggered')

    def test_historical_search_saves_dated_leads_not_events(self):
        import tempfile
        from pathlib import Path
        from datetime import date
        class Client:
            def json(self, url):
                def hit(day, accession, doc):
                    return {'_id': accession + ':' + doc, '_source': {'file_date': day, 'form': '10-K'}}
                return {'hits': {'total': {'value': 2, 'relation': 'eq'}, 'hits': [
                    hit('2024-01-01', '0000000001-24-000001', 'a.htm'),
                    hit('2027-01-01', '0000000001-27-000001', 'b.htm')]}}
            def get(self, url):
                return b'<p>A customer filed for bankruptcy; this is not an issuer event.</p>'
        with tempfile.TemporaryDirectory() as tmp:
            result = search_distress_history(Client(), {'cik': 1}, date(2026, 12, 2), Path(tmp))
            self.assertEqual(len(result['scanned']), 1)
            self.assertTrue((Path(tmp) / result['scanned'][0]['file']).exists())
            self.assertEqual(result['mentions'][0]['filed'], '2024-01-01')
            self.assertIn('customer', result['mentions'][0]['text'])

    def test_historical_search_failure_is_unavailable(self):
        import tempfile
        from pathlib import Path
        from datetime import date
        class Client:
            def json(self, url):
                raise OSError('offline')
        with tempfile.TemporaryDirectory() as tmp:
            result = search_distress_history(Client(), {'cik': 1}, date(2026, 12, 2), Path(tmp))
            self.assertEqual(result['status'], 'unavailable')
            self.assertTrue(result['errors'])


if __name__ == '__main__':
    unittest.main()
