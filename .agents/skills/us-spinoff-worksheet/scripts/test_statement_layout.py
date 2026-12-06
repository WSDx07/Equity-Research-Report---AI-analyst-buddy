"""One-line table rows, "(millions)" headers and January fiscal year ends (layout of the Macy's 10-K, Dec 2026)."""
import tempfile
import unittest
from pathlib import Path

import worksheet_evidence

ACCESSION = '0000000000-26-000001'
TENK = """CONSOLIDATED STATEMENTS OF INCOME
(millions, except per share data)
2025 | | 2024 | | 2023
Total revenue | 22,621 | | | 23,006 | | | 23,866
Net income | $ | 642 | | | $ | 582 | | | $ | 45
The accompanying notes are an integral part of these Consolidated Financial Statements.
CONSOLIDATED STATEMENTS OF CASH FLOWS
(millions)
2025 | | 2024 | | 2023
Net income | $ | 642 | | | $ | 582 | | | $ | 45
Depreciation and amortization | 894 | | | 881 | | | 897
Purchase of property and equipment | (373) | | | (518) | | | (631)
"""


def fact(tag, val):
    record = {'val': val, 'start': '2025-02-02', 'end': '2026-01-31', 'accn': ACCESSION, 'filed': '2026-03-27', 'form': '10-K'}
    return {'tag': tag, 'unit': 'USD', 'current': record}


class StatementLayoutTest(unittest.TestCase):
    def read(self, net_income=642000000):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            (run / f'X_10-K_{ACCESSION}.txt').write_text(TENK, encoding='utf-8')
            facts = {'as_of': '2026-12-02', 'fiscal_year_end': '2026-01-31', 'company': {'ticker': 'X'},
                     'concepts': {'net_income': fact('us-gaap:NetIncomeLoss', net_income),
                                  'additions_to_property_and_equipment': fact('us-gaap:PaymentsToAcquirePropertyPlantAndEquipment', 373000000)}}
            return worksheet_evidence.read_financial_inputs(run, facts)

    def test_reads_one_line_rows_with_their_lines(self):
        found = self.read()
        self.assertEqual((found['after_tax_earnings']['value'], found['after_tax_earnings']['line']), ('642000000', 5))
        self.assertEqual((found['capital_spending']['value'], found['capital_spending']['line']), ('373000000', 12))
        self.assertEqual((found['depreciation']['value'], found['depreciation']['line']), ('894000000', 11))

    def test_a_different_xbrl_value_is_not_matched(self):
        self.assertNotIn('after_tax_earnings', self.read(net_income=641000000))

    def test_fiscal_year_label(self):
        self.assertTrue(worksheet_evidence._fiscal_year_matches(2025, '2026-01-31'))
        self.assertFalse(worksheet_evidence._fiscal_year_matches(2025, '2026-06-30'))


if __name__ == '__main__':
    unittest.main()
