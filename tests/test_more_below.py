import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from desk_ui import render_report
from investor_briefs import generate_investor_brief, heading_below_label, more_below_html, with_equity_opening
from tests.test_at_a_glance import REPORT


def _row(page: str) -> str:
    match = re.search(r'<nav class="more-below".*?</nav>', page, re.S)
    return match.group(0) if match else ''


class MoreBelowTest(unittest.TestCase):
    """The first screen shows that more of the report is further down, with a link to each part."""

    def test_labels_and_empty_row(self):
        self.assertEqual(heading_below_label('Verification table'), 'Numbers checked against the filings')
        self.assertEqual(heading_below_label('Macro conditions, company developments, and decision impact'), 'Macro and news')
        self.assertEqual(heading_below_label('Credit Challenge Desk: Example (EX)'), '')
        self.assertEqual(more_below_html([]), '')
        self.assertIn('1 more part below', more_below_html([('a', 'A')]))

    def test_desk_page_row_is_under_the_summary_and_every_link_has_a_target(self):
        verified = REPORT + '\nText.\n\n## Verification table\n\nRows.\n\n## Worksheet view\n\n# Worksheet: EX\n\n## Overview\n\nAgain.\n'
        report = with_equity_opening('Filings read: saved\n\n# Verified agent-team report\n\n' + verified)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'final_report.md'
            path.write_text(report, encoding='utf-8')
            web = render_report(report, path)
        row = _row(web)
        self.assertIn('4 more parts below this summary', row)
        self.assertLess(web.index('class="report-jump"'), web.index(row))
        self.assertLess(web.index(row), web.index('id="investment-recommendation"'))
        targets = re.findall(r'href="#([^"]+)"', row)
        self.assertEqual(len(targets), 4)
        for target in targets:
            self.assertIn(f'id="{target}"', web)
        self.assertEqual(row.count('Company overview'), 1)

    def test_credit_desk_page_has_the_row(self):
        report = ('# Credit Challenge Desk: Example (EX)\n\n## Credit assessment\n\nCash flow covered spending.\n\n'
                  '## Credit interpretation\n\nNeeds checks.\n\n## Financial flags\n\nCash fell.\n')
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'credit_report.md'
            path.write_text(report, encoding='utf-8')
            web = render_report(report, path)
        row = _row(web)
        self.assertIn('href="#credit-interpretation"', row)
        self.assertIn('Financial red flags', row)

    def test_brief_row_is_inside_the_summary_box_and_links_resolve(self):
        report = with_equity_opening('Filings read: saved\n\n# Verified agent-team report\n\n' + REPORT)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'final_report.md'
            path.write_text(report, encoding='utf-8')
            brief = generate_investor_brief(path, kind='one-desk').read_text(encoding='utf-8')
        row = _row(brief)
        self.assertTrue(row)
        summary = brief[brief.index('id="at-a-glance"'):]
        self.assertLess(summary.index(row), summary.index('</section>'))
        for target in re.findall(r'href="#([^"]+)"', row):
            self.assertIn(f'id="{target}"', brief)


if __name__ == '__main__':
    unittest.main()
