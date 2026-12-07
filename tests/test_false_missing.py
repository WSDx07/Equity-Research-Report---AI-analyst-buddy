import unittest

from desk_flow import false_missing, false_debt_absence, sourced_insight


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

    def test_debt_absence_is_only_filtered_if_a_fact_is_available(self):
        facts = {'concepts': {'long_term_debt_noncurrent': {'current': {'val': 2432000000}}}}
        self.assertTrue(false_debt_absence('Lack of disclosed long-term debt', facts))
        self.assertTrue(false_debt_absence('Long-term debt is not disclosed', facts))
        self.assertFalse(false_debt_absence('Long-term debt may rise', facts))
        self.assertFalse(false_debt_absence('Long-term debt is not disclosed', {}))

    def test_unsourced_insight_placeholder_is_not_printed_as_fact(self):
        self.assertEqual(sourced_insight('Insight: no insight because earnings are missing', 'financial'),
                         'Insight: unavailable; no sourced financial insight was supplied.')
        sourced = 'Insight: A claim — 10-K line 3: Exact filing text'
        self.assertEqual(sourced_insight(sourced, 'financial'), sourced)


if __name__ == "__main__":
    unittest.main()
