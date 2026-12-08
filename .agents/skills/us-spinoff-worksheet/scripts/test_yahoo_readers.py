import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import read_user_asserted_bars
import read_workspace_bars


class YahooReaderFallbackTests(unittest.TestCase):
    def test_both_readers_label_the_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            evidence = folder / 'evidence.json'
            evidence.write_text(json.dumps({'ticker': 'XYZ', 'cik': '123', 'ric': 'XYZ.N',
                'exchange': 'NYSE', 'listing_url': 'https://example.test', 'regular_way': True,
                'exchange_url': 'https://example.test', 'reference_date': '2025-01-02',
                'reference_close': '10'}), encoding='utf-8')
            bars = [{'ticker': 'XYZ', 'date': '2025-01-02', 'close': '10', 'volume': '10',
                     'basis': 'yahoo_close_fallback', 'session': 'regular', 'when_issued': False}]
            for module, extra in ((read_workspace_bars, ['--evidence', str(evidence)]),
                    (read_user_asserted_bars, ['--ticker', 'XYZ', '--cik', '123', '--ric', 'XYZ.N', '--exchange', 'NYSE'])):
                output = folder / (module.__name__ + '.json')
                argv = ['reader', '--env', str(folder / 'missing.env'), '--start', '2025-01-01',
                        '--end', '2025-01-03', '--output', str(output)] + extra
                with patch.object(module, 'main', side_effect=RuntimeError('LSEG unavailable')), \
                     patch.object(module, 'fetch_yahoo_bars', return_value=bars), patch.object(sys, 'argv', argv):
                    module.main_with_fallback()
                data = json.loads(output.read_text(encoding='utf-8'))
                self.assertEqual(data['basis'], 'yahoo_close_fallback')
                self.assertIn('not exchange-verified', data['source'])
                self.assertEqual(data['bars'], bars)
