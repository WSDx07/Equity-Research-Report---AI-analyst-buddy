import unittest

import investor_briefs as briefs


class BriefRiskFilterTest(unittest.TestCase):
    def test_removal_notes_are_not_risks(self):
        report = (
            "# Report\n\n## Evidence gaps\n\n"
            "- Unsupported numeric claim removed; see the verification table for all affected report lines and reasons.\n"
            "- Unsupported claim removed.\n"
            "- Risk: Elevated leverage could constrain financial flexibility.\n"
        )
        self.assertEqual(briefs._risks(report), ["Risk: Elevated leverage could constrain financial flexibility."])


if __name__ == "__main__":
    unittest.main()
