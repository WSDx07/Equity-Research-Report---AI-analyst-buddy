import contextlib
import io
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import equity_desk.equity_research_roles as roles

PLAN = '{"research_task":"a","financial_task":"b","advisor_task":"c"}'
OK = SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"choices": [{"message": {"content": PLAN}}]})
CONFIG = SimpleNamespace(response_schema=roles.Plan, system_instruction="test")


class PurdueTimeoutRetryTest(unittest.TestCase):
    def call(self, effects):
        with patch.object(roles.requests, "post", side_effect=effects) as post, contextlib.redirect_stdout(io.StringIO()):
            pool = roles.ProviderRouter(None, "test-key")
            try:
                return pool.generate_content(model="test", contents="{}", config=CONFIG), post.call_count
            except ValueError as exc:
                return exc, post.call_count

    def test_one_timeout_is_tried_once_more(self):
        result, calls = self.call([roles.requests.ReadTimeout("slow"), OK])
        self.assertNotIsInstance(result, ValueError)
        self.assertEqual(calls, 2)

    def test_two_timeouts_stop_the_call(self):
        result, calls = self.call([roles.requests.ReadTimeout("slow"), roles.requests.ReadTimeout("slow"), OK])
        self.assertIsInstance(result, ValueError)
        self.assertIn("ReadTimeout", str(result))
        self.assertEqual(calls, 2)

    def test_other_request_errors_are_not_retried(self):
        result, calls = self.call([roles.requests.TooManyRedirects("x"), OK])
        self.assertIsInstance(result, ValueError)
        self.assertEqual(calls, 1)


if __name__ == "__main__":
    unittest.main()
