import unittest

from desk_flow import metric_key

CALCULATIONS = {"operating_margin_percent": 4.55, "debt_to_equity": None, "inputs": {}}


class MetricKeyTest(unittest.TestCase):
    def test_text_after_the_key_is_dropped(self):
        chosen = "operating_margin_percent. The operating margin reflects the profitability of the core retail operations."
        self.assertEqual(metric_key(chosen, CALCULATIONS), "operating_margin_percent")

    def test_backticks_and_plain_key(self):
        self.assertEqual(metric_key("`operating_margin_percent`", CALCULATIONS), "operating_margin_percent")
        self.assertEqual(metric_key("operating_margin_percent", CALCULATIONS), "operating_margin_percent")

    def test_unknown_or_empty_value_is_unchanged(self):
        self.assertEqual(metric_key("gross margin", CALCULATIONS), "gross margin")
        self.assertIsNone(metric_key(None, CALCULATIONS))
        self.assertEqual(metric_key("", CALCULATIONS), "")


if __name__ == "__main__":
    unittest.main()
