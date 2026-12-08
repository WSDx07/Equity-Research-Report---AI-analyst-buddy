import unittest
from pathlib import Path

from desk_flow import AdviceWithInsight, rating_reason_issues


class RatingReasonIssuesTest(unittest.TestCase):
    """The Manager sends the Advisor back when the rating is not justified against its neighbours."""

    def test_missing_reasons_and_triggers_are_issues(self):
        issues = rating_reason_issues({"recommendation": "Hold", "thesis": "Mixed."})
        self.assertEqual(len(issues), 2)

    def test_complete_reasons_pass(self):
        advice = {"recommendation": "Hold", "why_this_rating": "Not Buy, because losses continue.", "rating_triggers": ["Upgrade to Buy if operating income turns positive."]}
        self.assertEqual(rating_reason_issues(advice), [])

    def test_digits_are_an_issue(self):
        advice = {"recommendation": "Buy", "why_this_rating": "Margin is 12%.", "rating_triggers": ["Downgrade to Hold if growth slows."]}
        self.assertEqual(len(rating_reason_issues(advice)), 1)

    def test_insufficient_evidence_needs_no_triggers(self):
        self.assertEqual(rating_reason_issues({"recommendation": "Insufficient evidence"}), [])

    def test_schema_and_instructions_ask_for_both_fields(self):
        self.assertIn("why_this_rating", AdviceWithInsight.model_fields)
        self.assertEqual(AdviceWithInsight(recommendation="Hold", thesis="x", deciding_metric="y", risks=[]).rating_triggers, [])
        self.assertIn("why_this_rating", AdviceWithInsight.model_json_schema()["required"])
        self.assertIn("rating_triggers", AdviceWithInsight.model_json_schema()["required"])
        self.assertEqual(AdviceWithInsight.model_validate({"recommendation": "Hold", "thesis": "x", "deciding_metric": "y", "risks": []}).why_this_rating, "")
        text = (Path(__file__).resolve().parents[1] / "roles" / "investment_advisor.txt").read_text(encoding="utf-8")
        self.assertIn("why_this_rating", text)
        self.assertIn("rating_triggers", text)


if __name__ == "__main__":
    unittest.main()
