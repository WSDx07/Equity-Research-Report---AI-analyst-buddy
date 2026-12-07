import contextlib
import io
import unittest

from equity_research_data_desk import Desk

# Lines in the shape of the Macy's release (EX-99.1, Dec 2, 2026).
MACYS_RELEASE = "\n".join([
    "Selling, general and administrative expense of $2.1 billion increased $70 million. As a percent of total revenue, SG&A expense increased 130 basis points to 42.5%.",
    "GAAP net income was $16 million, or 0.3% of total revenue.",
    "Total revenue | | $ | | % to",
    "Total revenue | 4,927 | | | | | | | 4,913",
    "GAAP EPS was $0.06 and Adjusted diluted EPS was $(0.06).",
])


def picked(text: str) -> str:
    desk = object.__new__(Desk)
    desk.filing_text = {"EX-99.1": text}
    desk.downloads = {"EX-99.1": "saved release"}
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        desk.release_lines()
    return output.getvalue()


class QuarterRevenueTest(unittest.TestCase):
    def test_share_of_revenue_and_header_rows_are_skipped(self):
        out = picked(MACYS_RELEASE)
        self.assertIn("Quarter revenue (saved release line 4): Total revenue | 4,927", out)
        self.assertNotIn("SG&A", out)
        self.assertIn("Diluted EPS (saved release line 5): GAAP EPS was $0.06", out)

    def test_a_stated_revenue_sentence_is_still_found(self):
        out = picked("Total revenue was $461.5 million, a 32% increase compared to $350.2 million.")
        self.assertIn("Quarter revenue (saved release line 1): Total revenue was $461.5 million", out)

    def test_reported_revenue_for_quarter(self):
        line = "NVIDIA today reported revenue for the third quarter ended October 25, 2026, of $115.8 billion."
        self.assertIn("Quarter revenue (saved release line 1): " + line, picked(line))


if __name__ == "__main__":
    unittest.main()
