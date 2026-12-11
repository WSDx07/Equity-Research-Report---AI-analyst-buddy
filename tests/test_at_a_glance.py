import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from desk_ui import render_report
from investor_briefs import at_a_glance, generate_equity_report, generate_investor_brief, report_opening, with_equity_opening

REPORT = """# Example Inc. (EX)
Analysis date: 2026-12-08

## Investment Recommendation

**Hold** — Margins are stable but sales are falling.

### Why Hold, not Buy or Sell

A Hold is chosen because the margin prevents a sell call, while falling sales stop a buy call. Cash flow is solid.

Deciding metric selected by the advisor:

| Measure | Result | Inputs, source and calculation |
|---|---:|---|
| Operating margin | 4.55 % | inputs | <!-- DESK_METRIC {"key":"operating_margin_percent"} -->

### What would change the rating

- Upgrade to Buy if revenue growth turns positive.
- Upgrade to Buy if comparable sales rise.
- Downgrade to Sell if the operating margin turns negative.

## Overview
"""


class AtAGlanceTest(unittest.TestCase):
    def test_rating_reason_metric_and_triggers(self):
        rows = dict(at_a_glance(REPORT))
        self.assertEqual(rows['Rating'], 'Hold')
        self.assertEqual(rows['Why'], 'A Hold is chosen because the margin prevents a sell call, while falling sales stop a buy call.')
        self.assertEqual(rows['Deciding metric'], 'Operating margin: 4.55 %')
        self.assertEqual(rows['What would change it'], 'Upgrade to Buy if revenue growth turns positive. Downgrade to Sell if the operating margin turns negative.')

    def test_triggers_without_periods_are_separate_sentences(self):
        saved = REPORT.replace('turns positive.', 'turns positive').replace('turns negative.', 'turns negative')
        rows = dict(at_a_glance(saved))
        self.assertEqual(rows['What would change it'], 'Upgrade to Buy if revenue growth turns positive. Downgrade to Sell if the operating margin turns negative.')

    def test_no_rating_gives_nothing(self):
        self.assertEqual(at_a_glance('# Example\n\n## Overview\n\nText.'), [])

    def test_missing_or_conflicting_recommendation_does_not_guess(self):
        conflict = REPORT.replace('### Why', '**Sell** — Cash is falling.\n\n### Why')
        self.assertIn('recommendation is unavailable', report_opening(conflict, 'equity'))
        no_reason = '## Investment Recommendation\n\n**Hold**\n'
        self.assertIn('does not give a clear reason', report_opening(no_reason, 'equity'))

    def test_legacy_thesis_supplies_reason_risk_and_condition(self):
        saved = ('## Investment Recommendation\n\n**Hold** — Subscription sales are growing. '
                 'The advisor is cautious pending clearer evidence on costs.\n\n'
                 '- Risk: New services could raise costs.\n')
        opening = report_opening(saved, 'equity')
        self.assertIn('Subscription sales are growing.', opening)
        self.assertIn('New services could raise costs.', opening)
        self.assertIn('waiting for clearer evidence on costs.', opening)

    def test_equity_markdown_web_and_brief_preserve_detail(self):
        verified = REPORT.replace('## Investment Recommendation', '## Financial research\n\nSaved evidence.\n\n## Investment Recommendation')
        base = 'Filings read: saved\n\n# Verified agent-team report\n\n' + verified
        report = with_equity_opening(base)
        self.assertTrue(report.startswith('Filings read: saved\n\n## Investment decision'))
        self.assertTrue(report.endswith(verified))
        self.assertEqual(with_equity_opening(report), report)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'final_report.md'
            path.write_text(report, encoding='utf-8')
            web = render_report(report, path)
            brief = generate_investor_brief(path, kind='one-desk').read_text(encoding='utf-8')
            self.assertIn('href="#investment-recommendation" class="report-jump"', web)
            self.assertIn('id="investment-recommendation" tabindex="-1"', web)
            self.assertLess(web.index('Analyst recommendation'), web.index('id="investment-recommendation"'))
            self.assertLess(web.index('id="investment-recommendation"'), web.index('Saved evidence.'))
            self.assertIn('href="#analyst"', brief)
            self.assertLess(brief.index('Analyst recommendation'), brief.index('id="analyst" tabindex="-1"'))
            self.assertIn('Upgrade to Buy if comparable sales rise.', brief)
            self.assertIn('>4.55 %</td>', brief)
            self.assertTrue(path.read_text(encoding='utf-8').endswith(verified))

            verified_path = path.with_name('verified_report.md')
            verified_path.write_text(verified, encoding='utf-8')
            original = verified_path.read_bytes()
            standalone = generate_equity_report(verified_path, [path.parent]).read_text(encoding='utf-8')
            self.assertLess(standalone.index('## Investment Recommendation'), standalone.index('Saved evidence.'))
            self.assertEqual(verified_path.read_bytes(), original)

    def test_credit_summary_stays_distinct_from_dated_agency_rating(self):
        report = ('# Credit Challenge Desk: Example (EX)\n\n## Credit assessment\n\n'
                  'Cash flow covered spending. Debt could rise.\n\n## Agency rating evidence\n\n'
                  'Fitch gave a BBB issuer rating on 2026-12-01.\n\n## Credit interpretation\n\n'
                  'This report still needs filing-line source checks.\n')
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'credit_report.md'
            path.write_text(report, encoding='utf-8')
            web = render_report(report, path)
            brief = generate_investor_brief(path, kind='credit').read_text(encoding='utf-8')
            self.assertIn('href="#credit-interpretation" class="report-jump"', web)
            self.assertIn('id="credit-interpretation" tabindex="-1"', web)
            self.assertIn('Fitch gave a BBB issuer rating on 2026-12-01.', web)
            for page in (web, brief):
                self.assertIn('Cash flow covered spending. Debt could rise.', page)
                self.assertNotIn('Analyst recommendation', page)
            self.assertIn('href="#financials"', brief)
            self.assertIn('id="financials" tabindex="-1"', brief)
            self.assertIn('This report still needs filing-line source checks.', brief)

if __name__ == '__main__':
    unittest.main()
