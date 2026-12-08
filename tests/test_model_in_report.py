import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import one_desk
from equity_desk.desk_verifier import SemanticReview, verify


class ModelInReportTest(unittest.TestCase):
    """Each equity run records which model wrote it, in run.json and in the report header."""

    def test_model_comes_from_the_setting_or_the_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(one_desk, "ROOT", root):
                (root / ".env").write_text("PURDUE_MODEL=\n", encoding="utf-8")
                self.assertEqual(one_desk.model_in_use(), "gpt-oss:120b")
                (root / ".env").write_text("PURDUE_MODEL=other-model:27b\n", encoding="utf-8")
                self.assertEqual(one_desk.model_in_use(), "other-model:27b")

    def test_verifier_keeps_the_model_line_and_does_not_check_it(self):
        class Model:
            def generate_content(self, **kwargs):
                return SimpleNamespace(parsed=SemanticReview(marks=[]), text=None)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            report = "Filings: sample\n# Test (TST)\nAnalysis date: 2026-12-08\nModel: gpt-oss:120b (Purdue GenAI Studio)\n## Overview\n"
            (folder / "equity_research_report.md").write_text(report, encoding="utf-8")
            (folder / "facts.json").write_text("{}", encoding="utf-8")
            for form in ("10-K", "10-Q", "8-K", "EX-99.1"):
                (folder / f"TEST_{form}_id.txt").write_text("Text.\n", encoding="utf-8")
            verified = verify(folder, folder, SimpleNamespace(models=Model()), "fake").read_text(encoding="utf-8")
            self.assertIn("Model: gpt-oss:120b (Purdue GenAI Studio)", verified)
            marks = json.loads((folder / "verifier_output.json").read_text(encoding="utf-8"))
            self.assertEqual([m for m in marks if m.get("number") == "120"], [])


if __name__ == "__main__":
    unittest.main()
