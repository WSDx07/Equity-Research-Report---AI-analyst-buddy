import unittest

from equity_desk.desk_verifier import claim_numbers_text, numbers


class YearEndLabelTest(unittest.TestCase):
    """Dec 8 SNOW: "year‑end 2026" (non-breaking hyphen) was read as the claim number 2026."""

    def test_year_end_is_a_period_label(self):
        self.assertEqual(numbers(claim_numbers_text("Cash and cash equivalents were $2.828 billion at year‑end 2026.")), ["2.828"])
        self.assertEqual(numbers(claim_numbers_text("Total assets at year-end 2026 were $9.132 billion.")), ["9.132"])
        self.assertEqual(numbers(claim_numbers_text("At fiscal year end 2025, debt was $5 billion.")), ["5"])

    def test_a_quantity_of_2026_is_still_a_number(self):
        self.assertEqual(numbers(claim_numbers_text("The company shipped 2026 units at year-end.")), ["2026"])


if __name__ == "__main__":
    unittest.main()
