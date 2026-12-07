import unittest

import investor_briefs as briefs

CREDIT_QUESTION = "What do the available filings suggest about this company's financial cushion?"
REPORT = "# Report\n\n## Credit Challenge Desk\n\n> **The question:** " + CREDIT_QUESTION + "\n"


class BriefQuestionTest(unittest.TestCase):
    def test_credit_brief_uses_the_credit_question(self):
        self.assertEqual(briefs._question(REPORT, "", "credit", "Unavailable in this report"), CREDIT_QUESTION)

    def test_one_desk_brief_does_not_use_the_credit_question(self):
        question = briefs._question(REPORT, "", "one-desk", "Hold")
        self.assertNotIn("financial cushion", question)
        self.assertIn("Hold", question)


if __name__ == "__main__":
    unittest.main()
