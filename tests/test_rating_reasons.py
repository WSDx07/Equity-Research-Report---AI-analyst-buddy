import unittest

from desk_flow import rating_reasons


class RatingReasonsTest(unittest.TestCase):
    """The report must say why the rating is not the neighbouring one, and what would change it."""

    advice = {"recommendation": "Hold", "thesis": "Mixed.", "why_this_rating": "Not Buy, because losses continue. Not Sell, because free cash flow is positive.",
              "rating_triggers": ["Upgrade to Buy if operating income turns positive.", "Downgrade to Sell if free cash flow turns negative."]}

    def test_hold_names_both_neighbours(self):
        lines = rating_reasons(self.advice, "why")
        self.assertIn("### Why Hold, not Buy or Sell", lines)
        self.assertIn(self.advice["why_this_rating"], lines)

    def test_buy_names_hold(self):
        self.assertIn("### Why Buy, not Hold", rating_reasons(self.advice | {"recommendation": "Buy"}, "why"))

    def test_triggers_are_listed_and_marked_as_judgment(self):
        lines = rating_reasons(self.advice, "triggers")
        self.assertIn("### What would change the rating", lines)
        self.assertIn("- Downgrade to Sell if free cash flow turns negative.", lines)
        self.assertTrue(any("judgment" in line for line in lines))

    def test_old_runs_without_the_fields_print_nothing(self):
        old = {"recommendation": "Hold", "thesis": "Mixed.", "risks": []}
        self.assertEqual(rating_reasons(old, "why"), [])
        self.assertEqual(rating_reasons(old, "triggers"), [])
        self.assertEqual(rating_reasons(self.advice | {"recommendation": "Insufficient evidence"}, "why"), [])


if __name__ == "__main__":
    unittest.main()
