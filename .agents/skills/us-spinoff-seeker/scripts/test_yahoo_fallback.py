import unittest
from unittest.mock import patch
from datetime import date
import seeker


class YahooFallbackTests(unittest.TestCase):
    def test_primary_failure_and_missing_price_use_fallback(self):
        fallback = lambda record, today: {'first': {'date': '2025-01-02'}, 'last': {'date': '2025-01-03'}}
        def failed(record, today):
            raise RuntimeError('LSEG unavailable')
        for primary in (failed, lambda record, today: {'first': None, 'last': None}, None):
            self.assertEqual(seeker.FallbackProvider(primary, fallback)({}, date(2025, 1, 3))['last']['date'], '2025-01-03')

    def test_fallback_rejects_ambiguous_sec_ticker(self):
        provider = seeker.YahooFallbackProvider(None, {'0': {'cik_str': 123, 'ticker': 'XYZ'},
                                                     '1': {'cik_str': 123, 'ticker': 'ABC'}})
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            provider({'cik': '123', 'distribution_date': {'value': '2025-01-01'}}, date(2025, 1, 3))

    def test_provider_uses_sec_ticker_and_labels_prices(self):
        record = {'cik': '123', 'distribution_date': {'value': '2025-01-01'}}
        bars = [{'date': '2025-01-02', 'close': '10'}, {'date': '2025-01-03', 'close': '8'}]
        with patch('equity_desk.yahoo_bars.fetch_yahoo_bars', return_value=bars):
            provider = seeker.YahooFallbackProvider(None, {'0': {'cik_str': 123, 'ticker': 'XYZ'}})
            result = provider(record, date(2025, 1, 3))
        self.assertEqual(result['last']['basis'], 'yahoo_close_fallback')
        self.assertIn('not exchange-verified', result['last']['source'])
        factors, explanations = seeker.factor_inputs('2025-01-01', result['first'], result['last'], None, None)
        self.assertEqual(factors['weakness'], 20.0)
        self.assertIn('Yahoo', explanations['weakness'])
