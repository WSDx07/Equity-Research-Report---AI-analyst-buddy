import unittest

from equity_desk.plain_errors import explain


class PlainErrorsTest(unittest.TestCase):
    def test_known_errors_get_a_plain_message_and_keep_the_raw_text(self):
        cases = {
            "FAILED part team: ValueError: Purdue API request failed: ReadTimeout. Check the key, model and connection.": "took too long",
            "ValueError: No 10-K or Form 10 registration found for TSM as of 2026-12-07": "20-F",
            "ValueError: No Item 2.02 8-K found for XYZ as of 2026-12-07": "earnings release",
            "ValueError: Ticker ZZZZ was not found in SEC company_tickers.json": "does not list this ticker",
            "ValueError: Invalid JSON: trailing characters at line 1 column 300": "could not read",
            "RuntimeError: Report card rendering requires Playwright and a Playwright browser.": "report card",
        }
        for raw, phrase in cases.items():
            message = explain(raw)
            self.assertIn(phrase, message.split("\n")[0])
            self.assertIn("What to do:", message)
            self.assertTrue(message.endswith(raw))

    def test_unknown_error_is_still_readable(self):
        message = explain("KeyError: 'concepts'")
        self.assertTrue(message.startswith("The run stopped because of an unexpected problem."))
        self.assertIn("Technical details: KeyError: 'concepts'", message)

    def test_empty_error(self):
        self.assertIn("none recorded", explain(""))


if __name__ == "__main__":
    unittest.main()
