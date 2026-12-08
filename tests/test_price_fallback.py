import json
import types
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from equity_desk.price_fallback import get_bars


class PriceFallbackTest(unittest.TestCase):
    def test_lseg_is_preferred_when_verified_reader_succeeds(self):
        def run(args, **kwargs):
            output = Path(args[args.index('--output') + 1])
            output.write_text(json.dumps({'ticker': 'M', 'cik': '794367', 'basis': 'official_unadjusted', 'bars': [{'close': '20'}]}), encoding='utf-8')
            return types.SimpleNamespace(returncode=0)
        with patch('equity_desk.price_fallback.subprocess.run', side_effect=run):
            path = get_bars(Path.cwd(), 'M', '794367', '2025-01-03', lseg_evidence='listing.json')
        self.assertEqual(json.loads(path.read_text(encoding='utf-8'))['bars'][0]['close'], '20')

    def test_yahoo_is_labeled_and_future_rows_are_excluded(self):
        stamp = types.SimpleNamespace(date=lambda: date(2025, 1, 2))
        future = types.SimpleNamespace(date=lambda: date(2025, 1, 4))
        frame = types.SimpleNamespace(iterrows=lambda: iter([
            (stamp, {'Close': 20.38, 'Volume': 1000}),
            (future, {'Close': 30, 'Volume': 2000}),
        ]))
        ticker = types.SimpleNamespace(history=lambda **kwargs: frame)
        yahoo = types.SimpleNamespace(Ticker=lambda symbol: ticker)
        with patch.dict('sys.modules', {'yfinance': yahoo}), patch.dict('os.environ', {}, clear=True):
            path = get_bars(Path.cwd(), 'M', '794367', '2025-01-03')
        data = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(data['basis'], 'yahoo_close_fallback')
        self.assertEqual([row['date'] for row in data['bars']], ['2025-01-02'])
        self.assertEqual(data['bars'][0]['close'], '20.38')
        self.assertIn('not exchange-verified', data['source'])

    def test_source_failure_leaves_no_price(self):
        yahoo = types.SimpleNamespace(Ticker=lambda symbol: (_ for _ in ()).throw(RuntimeError('unavailable')))
        with patch.dict('sys.modules', {'yfinance': yahoo}), patch.dict('os.environ', {}, clear=True):
            self.assertIsNone(get_bars(Path.cwd(), 'M', '794367', '2025-01-03'))


if __name__ == '__main__':
    unittest.main()
