import unittest
from types import SimpleNamespace

from desk_flow import EquityDeskFlow
from equity_desk.cited_numbers import cited_number_errors, keep_cited

FILINGS = {
    "10-K": "\n".join([
        "Item 7. Management's Discussion and Analysis",
        "Space Systems sales decreased $960 million, primarily due to lower volume on two restricted programs.",
        "Mission Systems sales increased $1,112 million due to higher volume on marine systems.",
        "Total sales | 41,954 | 41,033",
    ]),
    "EX-99.1": "Third quarter sales rose 4 percent to $11.6 billion.",
}


class CitedNumbersTest(unittest.TestCase):
    def test_prose_without_numbers_passes(self):
        self.assertEqual(cited_number_errors("Growth slowed as one segment declined.", FILINGS), [])

    def test_driver_with_its_filing_line_passes(self):
        line = ("Space Systems sales fell by $960 million on two restricted programs — 10-K line 2: "
                "Space Systems sales decreased $960 million, primarily due to lower volume on two restricted programs.")
        self.assertEqual(cited_number_errors(line, FILINGS), [])

    def test_scaled_amount_passes(self):
        line = "Total sales were $41.954 billion — 10-K line 4: Total sales | 41,954 | 41,033"
        self.assertEqual(cited_number_errors(line, FILINGS), [])

    def test_period_years_and_line_citations_are_not_amounts(self):
        line = ("In fiscal 2025, Mission Systems sales rose $1,112 million — 10-K line 3: "
                "Mission Systems sales increased $1,112 million due to higher volume on marine systems.")
        self.assertEqual(cited_number_errors(line, FILINGS), [])

    def test_number_without_citation_fails(self):
        self.assertTrue(cited_number_errors("Space Systems sales fell $960 million.", FILINGS))

    def test_number_not_in_cited_line_fails(self):
        line = ("Space Systems sales fell $900 million — 10-K line 2: "
                "Space Systems sales decreased $960 million, primarily due to lower volume on two restricted programs.")
        self.assertIn("900", cited_number_errors(line, FILINGS)[0])

    def test_quote_not_in_cited_line_fails(self):
        line = "Quarter sales were $11.6 billion — EX-99.1 line 1: Quarter sales were $11.6 billion."
        self.assertTrue(cited_number_errors(line, FILINGS))

    def test_ratio_as_number_fails_even_with_citation(self):
        line = "Operating margin was 10.8 percent — EX-99.1 line 1: Third quarter sales rose 4 percent to $11.6 billion."
        self.assertIn("ratio", cited_number_errors(line, FILINGS)[0])

    def test_two_numbers_on_one_line_fail(self):
        # The Verifier marks about one number per line; the second would be removed unmarked.
        line = ("Mission Systems sales rose $1,112 million while Space Systems fell $960 million — 10-K line 3: "
                "Mission Systems sales increased $1,112 million due to higher volume on marine systems.")
        self.assertIn("2 numbers", cited_number_errors(line, FILINGS)[0])

    def test_bracketed_document_name_is_tidied(self):
        # Seen in a NOC test run on Dec. 2, 2026: the model copied the template's brackets.
        line = "Total sales were $41.954 billion — <10-K> line 4: “Total sales | 41,954 | 41,033”"
        self.assertEqual(cited_number_errors(line, FILINGS), [])
        kept, removed = keep_cited([line], FILINGS)
        self.assertEqual(removed, 0)
        self.assertIn("— 10-K line 4:", kept[0])

    def test_line_range_fails(self):
        line = "Sales fell $960 million — 10-K line 2-3: Space Systems sales decreased $960 million"
        self.assertTrue(cited_number_errors(line, FILINGS))

    def test_keep_cited_counts_removed_lines(self):
        kept, removed = keep_cited(["No number here.", "Sales were $5 million."], FILINGS)
        self.assertEqual((kept, removed), (["No number here."], 1))

    def test_flow_drops_failing_lines_after_revision_and_records_it(self):
        flow = EquityDeskFlow(client=SimpleNamespace(models=None))
        flow.desk = SimpleNamespace(filing_text=FILINGS)
        good = "Total sales were $41.954 billion — 10-K line 4: Total sales | 41,954 | 41,033"
        flow.state.financial = {"observations": [good, "Sales were $5 million."], "gaps": [], "insight": ""}
        flow.state.advice = {"recommendation": "Hold", "thesis": "Mixed.", "deciding_metric": "x", "risks": ["Costs rose $7 million."], "insight": ""}
        flow.state.review = {"overall_issues": []}
        flow.drop_uncited_numbers()
        self.assertEqual(flow.state.financial["observations"], [good])
        self.assertIn("1 financial observation(s) omitted", flow.state.financial["gaps"][0])
        self.assertEqual(flow.state.advice["risks"], [])
        self.assertIn("1 advisor risk(s) omitted", flow.state.review["overall_issues"][0])


if __name__ == "__main__":
    unittest.main()
