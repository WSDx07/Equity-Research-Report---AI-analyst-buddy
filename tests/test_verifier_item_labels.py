import unittest

from equity_desk.desk_verifier import claim_numbers_text, numbers


class ItemLabelTest(unittest.TestCase):
    """Dec 8 SNOW and TOL runs: the Verifier read "Item 1" and "line 209" in Evidence gaps as claim numbers."""

    def test_item_labels_are_not_numbers(self):
        self.assertEqual(numbers(claim_numbers_text("- 10-K Item 1: Network-effect benefits are not quantified.")), [])
        self.assertEqual(numbers(claim_numbers_text("- 10-K Item 1A: risk statements only.")), [])
        self.assertEqual(numbers(claim_numbers_text("- Items 1 and 7 do not give market share.")), [])
        self.assertEqual(numbers(claim_numbers_text("- The 8-K Item 2.02 release gives no driver.")), [])

    def test_bare_line_references_are_not_numbers(self):
        self.assertEqual(numbers(claim_numbers_text("- Postgres general availability (e.g., in a later quarter, line 209) is a pledge.")), [])
        self.assertEqual(numbers(claim_numbers_text("- Lines 372‑376 discuss possible slowdowns.")), [])

    def test_real_quantities_are_still_checked(self):
        self.assertEqual(numbers(claim_numbers_text("- 10-K Item 8: the $9.8 billion RPO is not broken down.")), ["9.8"])
        self.assertEqual(numbers(claim_numbers_text("- 10-K Item 1: 19 claims omitted.")), ["19"])
        self.assertEqual(numbers(claim_numbers_text("- Item 7 reports 29% revenue growth.")), ["29%"])


if __name__ == "__main__":
    unittest.main()
