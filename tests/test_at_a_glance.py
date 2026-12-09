import unittest

from investor_briefs import at_a_glance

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

    def test_no_rating_gives_nothing(self):
        self.assertEqual(at_a_glance('# Example\n\n## Overview\n\nText.'), [])


if __name__ == '__main__':
    unittest.main()
