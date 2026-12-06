import unittest

from desk_flow import false_missing


class FalseMissingTest(unittest.TestCase):
    def test_saved_macys_notes_are_dropped_when_the_section_exists(self):
        present = {"Valuation Insights"}
        self.assertTrue(false_missing("Valuation Insights section is missing – one of the five required sections is not present.", present))
        self.assertTrue(false_missing("The filings do not provide market-valuation metrics; therefore a Valuation Insights section cannot be populated.", present))

    def test_other_notes_are_kept(self):
        present = {"Valuation Insights"}
        self.assertFalse(false_missing("Valuation Insights section is missing.", set()))
        self.assertFalse(false_missing("Valuation Insights has no financial observations.", present))
        self.assertFalse(false_missing("Long-term debt is missing from the XBRL facts.", present))


if __name__ == "__main__":
    unittest.main()
