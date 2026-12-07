import unittest
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace

from equity_desk.quarter_metrics import quarter_metrics, render_quarter_metric, release_outlook, render_release_outlook
from equity_desk.desk_verifier import SemanticReview, verify

STATEMENT = '''CONSOLIDATED STATEMENTS OF INCOME
(Unaudited)
(millions, except per share figures)
13 Weeks Ended | | 39 Weeks Ended
October 31, 2026 | | November 1, 2025 | | October 31, 2026 | | November 1, 2025
Total revenue | 4,927 | 4,913 | 14,879 | 14,705
Diluted earnings per share | 0.06 | 0.04 | 0.92 | 0.48
'''


class QuarterMetricsTest(unittest.TestCase):
    def test_outlook_requires_an_exact_and_unambiguous_range(self):
        source = 'Macy’s raised its full year 2026 outlook for comparable sales growth to 1.2% - 1.6% and Adjusted EBITDA to 7.9%.\n'
        row = release_outlook(source)
        self.assertEqual(row, ('2026', '1.2', '1.6', 1))
        self.assertIn('1.2% to 1.6%', render_release_outlook(row))
        self.assertIsNone(release_outlook(source + source))
        self.assertIsNone(release_outlook(source.replace('1.2%', '1.8%')))

    def test_quarter_values_and_growth_use_first_two_columns(self):
        rows = quarter_metrics(STATEMENT, '2026-10-31')
        self.assertEqual(rows['quarter_revenue'][1], '4927 USD million')
        self.assertEqual(rows['quarter_revenue_growth'][1], '0.28%')
        self.assertEqual(rows['quarter_diluted_eps'][1], '0.06 USD/share')
        self.assertIn('10-Q line 7', render_quarter_metric('quarter_diluted_eps', rows['quarter_diluted_eps']))

    def test_wrong_period_or_incomplete_columns_are_rejected(self):
        self.assertEqual(quarter_metrics(STATEMENT, '2026-12-02'), {})
        self.assertEqual(quarter_metrics(STATEMENT.replace(' | 14,705', ''), '2026-10-31'), {})
        self.assertEqual(quarter_metrics(STATEMENT.replace('13 Weeks Ended', '39 Weeks Ended'), '2026-10-31'), {})

    def test_verifier_keeps_exact_eps_and_rejects_tampering(self):
        class Client:
            def generate_content(self, **kwargs):
                return SimpleNamespace(parsed=SemanticReview(marks=[]), text=None)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'facts.json').write_text('{}', encoding='utf-8')
            (folder / 'filings.json').write_text(json.dumps({'filings': {'10-Q': {'reportDate': '2026-10-31'}}}), encoding='utf-8')
            for form in ('10-K', '10-Q', '8-K', 'EX-99.1'):
                (folder / f'TEST_{form}_id.txt').write_text(STATEMENT if form == '10-Q' else 'Empty.', encoding='utf-8')
            row = render_quarter_metric('quarter_diluted_eps', quarter_metrics(STATEMENT)['quarter_diluted_eps'])
            report = 'Filings: test\n## Valuation Insights\n' + row + '\n'
            (folder / 'equity_research_report.md').write_text(report, encoding='utf-8')
            output = verify(folder, folder, SimpleNamespace(models=Client()), 'fake').read_text(encoding='utf-8')
            self.assertIn(row, output)
            table_row = next(line for line in output.splitlines() if '| Quarter GAAP diluted EPS |' in line and '| correct |' in line)
            delivered_line = int(table_row.split('|')[2].strip())
            final_report = 'Filings read: test\n\n# Verified agent-team report\n\n' + output
            self.assertEqual(final_report.splitlines()[delivered_line - 1], row)
            (folder / 'equity_research_report.md').write_text(report.replace('0.06 USD/share', '0.60 USD/share'), encoding='utf-8')
            output = verify(folder, folder, SimpleNamespace(models=Client()), 'fake').read_text(encoding='utf-8')
            self.assertIn('Unsupported quarterly metric', output)

    def test_verifier_checks_outlook_against_release(self):
        class Client:
            def generate_content(self, **kwargs):
                return SimpleNamespace(parsed=SemanticReview(marks=[]), text=None)
        source = 'Raised full year 2026 outlook for comparable sales growth to 1.2% - 1.6%.\n'
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'facts.json').write_text('{}', encoding='utf-8')
            for form in ('10-K', '10-Q', '8-K', 'EX-99.1'):
                (folder / f'TEST_{form}_id.txt').write_text(source if form == 'EX-99.1' else 'Empty.', encoding='utf-8')
            line = render_release_outlook(release_outlook(source))
            (folder / 'equity_research_report.md').write_text('Filings: test\n## Outlook\n' + line + '\n', encoding='utf-8')
            output = verify(folder, folder, SimpleNamespace(models=Client()), 'fake').read_text(encoding='utf-8')
            self.assertIn(line, output)
            (folder / 'equity_research_report.md').write_text('Filings: test\n## Outlook\n' + line.replace('1.6%', '1.8%') + '\n', encoding='utf-8')
            output = verify(folder, folder, SimpleNamespace(models=Client()), 'fake').read_text(encoding='utf-8')
            self.assertIn('outlook unavailable', output)


if __name__ == '__main__':
    unittest.main()
