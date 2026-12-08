import contextlib
import io
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import equity_desk.equity_research_roles as roles

CONFIG = SimpleNamespace(response_schema=roles.Plan, system_instruction="test")
PLAN = '{"research_task":"a","financial_task":"b","advisor_task":"c"}'


def reply(content):
    return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"choices": [{"message": {"content": content}, "finish_reason": "stop"}]})


class FirstJsonObjectTest(unittest.TestCase):
    """Dec 5 Macy's, Dec 6 NVDA and Dec 8 TOL stopped on "Invalid JSON: trailing characters" after a complete reply."""

    def call(self, content):
        with patch.object(roles.requests, "post", return_value=reply(content)), contextlib.redirect_stdout(io.StringIO()) as out:
            try:
                result = roles.ProviderRouter(None, "key").generate_content(model="m", contents="{}", config=CONFIG)
            except ValueError as exc:
                result = exc
        return result, out.getvalue()

    def test_text_after_a_complete_object_is_ignored_and_logged(self):
        result, out = self.call(PLAN + "\n}\n")
        self.assertEqual(result.parsed.advisor_task, "c")
        self.assertIn("text after the JSON reply was ignored", out)

    def test_a_clean_reply_is_unchanged(self):
        result, out = self.call(PLAN)
        self.assertEqual(result.parsed.research_task, "a")
        self.assertEqual(out, "")

    def test_broken_json_still_fails(self):
        result, _ = self.call('{"research_task": "a", ')
        self.assertIsInstance(result, ValueError)

    def test_a_valid_first_object_with_missing_fields_still_fails(self):
        result, _ = self.call('{"research_task": "a"} extra')
        self.assertIsInstance(result, ValueError)


if __name__ == "__main__":
    unittest.main()
