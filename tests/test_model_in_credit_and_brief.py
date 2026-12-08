import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import credit_desk
from investor_briefs import generate_investor_brief


class ModelInCreditAndBriefTest(unittest.TestCase):
    """The credit report and the investor brief name the model that wrote the report."""

    def test_credit_report_names_the_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".env").write_text("PURDUE_MODEL=\n", encoding="utf-8")
            with patch.object(credit_desk, "ROOT", Path(tmp)):
                self.assertEqual(credit_desk.model_in_use(), "gpt-oss:120b")
                text = credit_desk.render({"name": "Synthetic", "ticker": "SYN"}, "2026-12-02", [], {}, {}, {}, {"findings": []})
        self.assertIn("**Model:** gpt-oss:120b (Purdue GenAI Studio)", text)

    def test_brief_footer_names_the_model_only_when_the_report_does(self):
        base = "# Synthetic Inc. (SYN)\nAnalysis date: 2026-12-08\n{model}\n## Investment Recommendation\n\n**Hold** — Mixed.\n"
        for model_line, expected in (("Model: gpt-oss:120b (Purdue GenAI Studio)", True), ("", False)):
            with tempfile.TemporaryDirectory() as tmp:
                report = Path(tmp) / "final_report.md"
                report.write_text(base.format(model=model_line), encoding="utf-8")
                html = generate_investor_brief(report, kind="equity").read_text(encoding="utf-8")
                self.assertEqual("Model: gpt-oss:120b (Purdue GenAI Studio)." in html, expected)


if __name__ == "__main__":
    unittest.main()
