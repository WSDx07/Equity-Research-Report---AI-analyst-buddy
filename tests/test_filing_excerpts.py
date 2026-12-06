import unittest

from equity_desk.filing_excerpts import cited_excerpts, numbered_excerpt, statement_excerpt


class FilingExcerptsTest(unittest.TestCase):
    def test_bounded_excerpt_preserves_line_numbers_and_discloses_omissions(self):
        text = "\n".join(["ordinary sentence"] * 100 + ["Revenue grew"] + ["other sentence"] * 100)
        excerpt = numbered_excerpt(text, 500)
        self.assertLessEqual(len(excerpt), 500)
        self.assertIn("omitted lines", excerpt)
        self.assertIn("101: Revenue grew", excerpt)

    def test_verifier_receives_cited_line_and_neighbors(self):
        text = "\n".join(f"line content {i}" for i in range(1, 100))
        result = cited_excerpts("- Claim — 10-K line 57: line content 57", {"10-K": text}, 1000)
        self.assertIn("57: line content 57", result["10-K"])
        self.assertIn("56: line content 56", result["10-K"])
        self.assertIn("omitted", result["10-K"])

    def test_statement_excerpt_keeps_statement_rows_and_their_line_numbers(self):
        text = "\n".join(["Consolidated Statements of Income for the fiscal years ended January 31, 2026"] + ["note text"] * 50
                         + ["CONSOLIDATED BALANCE SHEETS", "(millions)", "Long-Term Debt | 2,432 | | | 2,773",
                            "The accompanying notes are an integral part of these Consolidated Financial Statements.", "Note 1 text"])
        excerpt = statement_excerpt(text)
        self.assertIn("54: Long-Term Debt | 2,432 | | | 2,773", excerpt)
        self.assertNotIn("Note 1 text", excerpt)
        self.assertNotIn("fiscal years ended", excerpt)  # a contents line is not a statement heading


if __name__ == "__main__":
    unittest.main()
