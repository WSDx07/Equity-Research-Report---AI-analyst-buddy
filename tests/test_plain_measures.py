import unittest

from desk_flow import plain_measures, rating_reasons


class PlainMeasuresTest(unittest.TestCase):
    """Dec 8 SNOW and TOL triggers printed calculator keys, unit words and line numbers."""

    def test_keys_become_plain_names(self):
        self.assertEqual(plain_measures("Upgrade to Buy if operating_margin_percent turns positive while revenue_growth_percent holds."),
                         "Upgrade to Buy if operating margin turns positive while revenue growth holds.")
        self.assertEqual(plain_measures("Downgrade to Sell if free_cash_flow_usd turns negative"), "Downgrade to Sell if free cash flow turns negative")

    def test_a_trailing_key_is_removed(self):
        self.assertEqual(plain_measures("Upgrade to Buy if operating margin turns positive — operating_margin_percent"),
                         "Upgrade to Buy if operating margin turns positive")

    def test_unit_words_after_a_measure_are_removed(self):
        self.assertEqual(plain_measures("if free cash flow usd turns negative while operating margin percent falls"),
                         "if free cash flow turns negative while operating margin falls")
        self.assertEqual(plain_measures("the revenue‑growth percent indicates demand"), "the revenue growth indicates demand")

    def test_numbers_in_words_and_other_text_stay(self):
        text = "Downgrade to Sell if gross margin falls below twenty percent."
        self.assertEqual(plain_measures(text), text)

    def test_line_references_are_removed(self):
        self.assertEqual(plain_measures("if inflation risk line 286 materializes"), "if inflation risk materializes")
        self.assertEqual(plain_measures("if the backlog (10-K line 40) falls"), "if the backlog falls")

    def test_report_lines_use_plain_names(self):
        advice = {"recommendation": "Hold", "why_this_rating": "Not Buy, because operating_margin_percent is negative.",
                  "rating_triggers": ["Upgrade to Buy if operating margin turns positive — operating_margin_percent"]}
        self.assertIn("Not Buy, because operating margin is negative.", rating_reasons(advice, "why"))
        self.assertIn("- Upgrade to Buy if operating margin turns positive", rating_reasons(advice, "triggers"))


if __name__ == "__main__":
    unittest.main()
