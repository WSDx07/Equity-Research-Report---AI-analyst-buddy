import json
import unittest
from pathlib import Path

from desk_flow import crosscheck_lines


def row(concept, period, status):
    return {"concept": concept, "period_label": period, "status": status}


class CrosscheckLinesTest(unittest.TestCase):
    def test_matches_are_reported_with_their_period(self):
        lines = crosscheck_lines({"status": "completed", "rows": [
            row("total_revenue", "current", "numeric_match"), row("total_revenue", "prior", "not_comparable"),
            row("net_income", "current", "difference")]})
        self.assertIn("Exact numeric matches: total_revenue (current).", lines)
        self.assertIn("Differences require review: net_income (current).", lines)
        self.assertIn("Not comparable or unavailable: total_revenue (prior).", lines)

    def test_no_match_and_unavailable_check(self):
        self.assertIn("Exact numeric matches: none.", crosscheck_lines({"status": "completed", "rows": []}))
        self.assertEqual(crosscheck_lines({"status": "unavailable", "reason": "no key"}),
                         ["Financial Datasets cross-check unavailable: no key"])

    def test_saved_macys_comparison_shows_six_matches(self):
        path = Path("one_desk_runs/M_2026-12-02_17-18-38_338699_-0500/team/financialdatasets_comparison.json")
        if not path.is_file():
            self.skipTest("saved run is not in this checkout")
        saved = json.loads(path.read_text(encoding="utf-8"))
        lines = crosscheck_lines({"status": "completed", "rows": saved["rows"]})
        matched = next(line for line in lines if line.startswith("Exact numeric matches:"))
        self.assertEqual(matched.count("(current)"), 6)


if __name__ == "__main__":
    unittest.main()
