import unittest

from equity_desk.filing_excerpts import annual_sections, cited_excerpts, numbered_excerpt, statement_excerpt


class FilingExcerptsTest(unittest.TestCase):
    def test_items_skip_contents_and_preserve_source_lines(self):
        text = '\n'.join(['Item 1. Business', 'Item 1A. Risk Factors', 'Item 7. Management', 'Item 8. Financial',
                          'Item 1. Business', 'Business fact', 'More business', 'Item 1A. Risk Factors',
                          'Risk fact', 'Item 1B. Comments', 'Item 7. Management', 'Discussion fact',
                          'Item 7A. Market Risk', 'Item 8. Financial', 'Cash fact', 'Item 9. Changes'])
        sections = annual_sections(text)
        self.assertIn('6: Business fact', sections['1']['text'])
        self.assertIn('9: Risk fact', sections['1A']['text'])
        self.assertIn('12: Discussion fact', sections['7']['text'])
        self.assertIn('15: Cash fact', sections['8']['text'])
        self.assertNotIn('Cash fact', sections['7']['text'])

    def test_cited_only_does_not_fall_back_to_whole_filing(self):
        self.assertEqual(cited_excerpts('No citation', {'10-K': 'Private filing text'}, only_cited=True), {})

    def test_cited_only_prioritizes_claim_lines_over_neighbors(self):
        text = '\n'.join(['a' * 80, 'first cited', 'b' * 80, 'second cited', 'c' * 80])
        result = cited_excerpts('10-K line 2; 10-K line 4', {'10-K': text}, 40, only_cited=True)['10-K']
        self.assertIn('2: first cited', result)
        self.assertIn('4: second cited', result)
        self.assertNotIn('a' * 80, result)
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
