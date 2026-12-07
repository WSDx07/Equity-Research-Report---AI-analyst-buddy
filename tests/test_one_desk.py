import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import one_desk


class EmptyScreenTest(unittest.TestCase):
    def test_optional_credit_links_and_verifier_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            def synthetic_command(label, command, **kwargs):
                if label == 'agent team':
                    team = Path(command[command.index('--run-dir') + 1]); team.mkdir()
                    (team / 'facts.json').write_text('{"company":{"ticker":"SYN","cik":1},"concepts":{}}', encoding='utf-8')
                    (team / 'verified_report.md').write_text('Verified team.\n', encoding='utf-8')
                    (team / 'verifier_output.json').write_text('original marks', encoding='utf-8')
                    return f'Verified report: {team / "verified_report.md"}\n', 0.0
                team = Path(command[command.index('--run') + 1])
                worksheet = team / 'worksheet.md'; worksheet.write_text('Worksheet.\n', encoding='utf-8')
                return f'Worksheet: {worksheet}\n', 0.0

            def fake_credit(ticker, run_dir):
                run_dir.mkdir()
                (run_dir / 'companyfacts.json').write_text('{}', encoding='utf-8')
                report = run_dir / 'credit_report.md'
                (run_dir / 'credit_perspectives.md').write_text('Review', encoding='utf-8')
                report.write_text('[facts](companyfacts.json) [SEC](https://sec.gov) [review](credit_perspectives.md)\n', encoding='utf-8')
                return report

            with patch.object(one_desk, 'RUNS', Path(tmp)), patch.object(one_desk, 'latest_registry', return_value=None), \
                    patch.object(one_desk, 'run_command', side_effect=synthetic_command), \
                    patch.object(one_desk, 'worksheet_hook'), patch('credit_desk.run', side_effect=fake_credit):
                report = one_desk.run('SYN', None, include_credit=True)
            text = report.read_text(encoding='utf-8')
            self.assertIn('[facts](credit/companyfacts.json)', text)
            self.assertIn('[SEC](https://sec.gov)', text)
            self.assertIn('[review](credit/credit_perspectives.md)', text)
            self.assertTrue((report.parent / 'credit/companyfacts.json').is_file())
            self.assertEqual((report.parent / 'team/verifier_output.json').read_text(encoding='utf-8'), 'original marks')

    def test_synthetic_ticker_report_adds_unavailable_flags_without_extra_stages(self):
        # SYNTHETIC saved evidence; no live data, providers, or worksheet execution.
        with tempfile.TemporaryDirectory() as tmp:
            calls = []
            original_marks = '[{"mark": "correct", "reason": "SYNTHETIC"}]\n'

            def synthetic_command(label, command, **kwargs):
                calls.append(label)
                if label == "agent team":
                    team = Path(command[command.index("--run-dir") + 1])
                    team.mkdir()
                    (team / "facts.json").write_text('{"company":{"ticker":"SYN","cik":1},"concepts":{}}', encoding="utf-8")
                    (team / "verified_report.md").write_text("SYNTHETIC verified report.\n", encoding="utf-8")
                    (team / "verifier_output.json").write_text(original_marks, encoding="utf-8")
                    return f"Verified report: {team / 'verified_report.md'}\n", 0.0
                team = Path(command[command.index("--run") + 1])
                worksheet = team / "worksheet.md"
                worksheet.write_text("SYNTHETIC worksheet.\n", encoding="utf-8")
                return f"Worksheet: {worksheet}\n", 0.0

            with patch.object(one_desk, "RUNS", Path(tmp)), patch.object(one_desk, "latest_registry", return_value=None), \
                    patch.object(one_desk, "run_command", side_effect=synthetic_command), \
                    patch.object(one_desk, "worksheet_hook") as validation:
                report = one_desk.run("SYN", None)
            text = report.read_text(encoding="utf-8")
            self.assertEqual(calls, ["agent team", "worksheet"])
            self.assertEqual(text.count("## Financial flags"), 1)
            self.assertEqual(text.count("Unavailable: insufficient evidence"), 3)
            self.assertLess(text.index("## Financial flags"), text.index("## Worksheet view"))
            self.assertIn("SYNTHETIC verified report.\n", text)
            self.assertEqual((report.parent / "team/verifier_output.json").read_text(encoding="utf-8"), original_marks)
            self.assertTrue((report.parent / "team/financial_flags.json").is_file())
            validation.assert_called_once()

    def test_empty_screen_saves_report_marks_ticker_stages_na_and_replays(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs = Path(tmp).resolve()

            def fake_run_command(label, command, **kwargs):
                output = Path(command[command.index("--output") + 1])
                report = output / "spinoff-screen-test.md"
                registry = output / "registry-test.json"
                report.write_text(
                    "Run date: 2026-11-16 | Price date: unavailable | Index date: 2026-11-14\n\n"
                    "## In window, ranked\nNone established.\n\n"
                    "## Watch list\nNone established.\n\n"
                    "screens, not recommendations\n",
                    encoding="utf-8",
                )
                registry.write_text("{}\n", encoding="utf-8")
                (output / "filing_reads.json").write_text('{"filings": []}\n', encoding="utf-8")
                return f"Screen report: {report}\nFact registry: {registry}\n", 0.25

            with patch.object(one_desk, "RUNS", runs), patch.object(one_desk, "run_command", side_effect=fake_run_command):
                report = one_desk.run("screen", None)

            run_dir = report.parent
            metadata = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
            self.assertTrue(metadata["empty_screen"])
            self.assertIsNone(metadata["ticker"])
            self.assertEqual(
                [(part["part"], part.get("status")) for part in metadata["parts"]],
                [
                    ("seeker", None),
                    ("pick", "not applicable"),
                    ("agent team", "not applicable"),
                    ("worksheet", "not applicable"),
                    ("hook", None),
                ],
            )
            self.assertTrue((run_dir / "pick.json").is_file())
            self.assertFalse((run_dir / "team").exists())
            report_text = report.read_text(encoding="utf-8")
            self.assertIn('<a href="investor_brief.html" target="_blank" rel="noopener noreferrer">Open interactive investor brief</a>', report_text)
            self.assertIn("Filings read: none identified\n", report_text)
            self.assertTrue((run_dir / "investor_brief.html").is_file())
            self.assertIn("## Worksheet\n\nNot applicable", report_text)
            with patch.object(one_desk, "RUNS", runs):
                replayed = one_desk.replay(run_dir)
            self.assertEqual(replayed.read_text(encoding="utf-8"), report_text)

    def test_changed_amount_in_final_report_copy_is_refused_by_report_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            team = Path(tmp) / "team"
            team.mkdir()
            worksheet = team / "worksheet.md"
            worksheet.write_text(
                '- After-tax earnings: 575 USD millions [filing file="VYLR_Form 10.txt" line=12 '
                'section="Combined Statements of Operations" tag=historical period=FY2025 source_run=target]\n',
                encoding="utf-8",
            )
            verified = team / "verified_report.md"
            verified.write_text("Verified team report.\n", encoding="utf-8")
            report = team / "seeded-copy-final-report.md"
            report.write_text(
                "Filings read: Form 10\n\n# Verified agent-team report\n\n"
                "Verified team report.\n\n## Worksheet view\n\n"
                '- After-tax earnings: 576 USD millions [filing file="VYLR_Form 10.txt" line=12 '
                'section="Combined Statements of Operations" tag=historical period=FY2025 source_run=target]\n',
                encoding="utf-8",
            )
            sys_path = str(one_desk.GUARD_DIR)
            if sys_path not in sys.path:
                sys.path.insert(0, sys_path)
            import worksheet_guard

            calls = 0

            def validate(path, **kwargs):
                nonlocal calls
                calls += 1
                if calls == 1:
                    return []
                return [
                    'line 1: filing line 12 does not contain 576 | '
                    '- After-tax earnings: 576 USD millions [filing file="VYLR_Form 10.txt" '
                    'line=12 section="Combined Statements of Operations"]'
                ]

            with patch.object(worksheet_guard, "validate_worksheet", side_effect=validate):
                with self.assertRaises(one_desk.RefusalError) as caught:
                    one_desk.worksheet_hook(report, worksheet, verified, team, Path("rules.md"))

            self.assertEqual(
                str(caught.exception),
                "refused: line 9, 576 is not in VYLR_Form 10.txt, Combined Statements of Operations",
            )


if __name__ == "__main__":
    unittest.main()
