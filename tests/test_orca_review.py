import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("orca_review", ROOT / "scripts" / "orca_review.py")
orca = importlib.util.module_from_spec(SPEC)
sys.modules["orca_review"] = orca
SPEC.loader.exec_module(orca)

REPORT = "# Report\n\n- Company: TEST | release accession 000000000126000001 | acceptance 2026-11-30T21:00:00+00:00.\n"
WEEK = "runs/live/Week 11-30to12-6"


class OrcaReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.getcwd()
        os.chdir(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "bot@example.invalid")
        self.git("config", "user.name", "bot")
        self.write("README.md", "start\n")
        self.base = self.commit("start", "2026-11-30T12:00:00-05:00")

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def git(self, *args, date=None):
        env = dict(os.environ)
        if date:
            env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True, env=env).stdout.strip()

    def write(self, path, text):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(text, encoding="utf-8")

    def commit(self, message, date):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, date=date)
        return self.git("rev-parse", "HEAD")

    def review(self, head):
        review = orca.Review()
        files = orca.changed_files(self.base, head)
        orca.check_secrets(review, self.base, head, files)
        orca.check_market_data(review, files)
        orca.check_live_record(review, self.base, head, files)
        return review

    def test_env_file_fails(self):
        self.write(".env", "SEC_USER_AGENT=someone\n")
        head = self.commit("env", "2026-12-01T09:00:00-05:00")
        self.assertTrue(any(".env" in item for item in self.review(head).failures))

    def test_key_value_fails_and_placeholder_passes(self):
        self.write("config.py", 'PURDUE_API_KEY = "your-key-goes-here"\n')
        head = self.commit("placeholder", "2026-12-01T09:00:00-05:00")
        self.assertEqual(self.review(head).failures, [])
        fake = "abcd1234" + "efgh5678ijkl"  # built at run time so this file does not trip the check
        self.write("config.py", f'PURDUE_API_KEY = "{fake}"\n')
        head = self.commit("real", "2026-12-01T09:05:00-05:00")
        self.assertTrue(any("PURDUE_API_KEY" in item for item in self.review(head).failures))

    def test_market_data_warns(self):
        self.write("one_desk_runs/X/team/price-bars-lseg.json", "{}\n")
        head = self.commit("bars", "2026-12-01T09:00:00-05:00")
        review = self.review(head)
        self.assertEqual(review.failures, [])
        self.assertEqual(len(review.warnings), 1)

    def test_live_report_inside_window(self):
        self.write(f"{WEEK}/Ryan_TEST/run/final_report.md", REPORT)
        self.write(f"{WEEK}/Ryan_TEST/run/team/verifier_output.json", '[{"mark": "correct"}, {"mark": "wrong"}]')
        head = self.commit("record", "2026-12-01T09:00:00-05:00")
        review = self.review(head)
        row = review.live_rows[0]
        self.assertEqual(row[1], "8-K 0000000001-26-000001")
        self.assertEqual(row[4], "17.0")  # Nov 30 4:00 PM ET to Dec 1 9:00 AM ET
        self.assertEqual(row[5], "yes")
        self.assertIn("1 Wrong", row[6])

    def test_live_report_outside_window_warns(self):
        self.write(f"{WEEK}/Ryan_TEST/run/final_report.md", REPORT)
        head = self.commit("late", "2026-12-02T08:00:00-05:00")
        review = self.review(head)
        self.assertEqual(review.live_rows[0][5], "**NO**")
        self.assertTrue(any("24-hour window" in item for item in review.warnings))

    def test_moved_report_keeps_first_commit_time(self):
        self.write("one_desk_runs/run/final_report.md", REPORT)
        self.commit("first", "2026-12-01T09:00:00-05:00")
        Path(f"{WEEK}/Ryan_TEST").mkdir(parents=True)
        self.git("mv", "one_desk_runs/run", f"{WEEK}/Ryan_TEST/run")
        head = self.commit("move", "2026-12-03T09:00:00-05:00")
        review = self.review(head)
        self.assertEqual(review.live_rows[0][5], "yes")
        self.assertTrue(any("added to `runs/live/`" in note for note in review.notes))

    def test_render_marks_failure(self):
        review = orca.Review(failures=["x"], tests="passed")
        self.assertIn("Orca review: FAIL", orca.render(review, "t"))


if __name__ == "__main__":
    unittest.main()
