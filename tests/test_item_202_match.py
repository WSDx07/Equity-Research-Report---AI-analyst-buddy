import tempfile
import unittest
from pathlib import Path
from unittest import mock

import equity_research_data_desk as desk_module


class ItemTwoZeroTwoMatchTest(unittest.TestCase):
    def choose(self, main_text):
        desk = desk_module.Desk("EXM", [], None, None, run_dir=Path(tempfile.mkdtemp()))
        rows = [
            {"form": "10-K", "filingDate": "2025-12-18", "accessionNumber": "a1", "items": ""},
            {"form": "10-Q", "filingDate": "2026-08-27", "accessionNumber": "a2", "items": ""},
            {"form": "8-K", "filingDate": "2026-11-25", "accessionNumber": "a3", "items": "2.02,7.01,9.01"},
        ]
        documents = {"documents": [{"type": "8-K", "url": "https://www.sec.gov/main.htm"}, {"type": "EX-99.1", "url": "https://www.sec.gov/ex.htm"}], "accepted": None, "index_url": ""}
        with mock.patch.object(desk, "company_info", return_value={"cik": "1"}), \
             mock.patch.object(desk, "submissions", return_value={"rows": rows, "url": ""}), \
             mock.patch.object(desk, "index_details", return_value=documents), \
             mock.patch.object(desk.client, "get", return_value="<p>x</p>"), \
             mock.patch.object(desk_module, "text_from_html", return_value=main_text):
            return desk.choose_filings()

    def test_heading_with_no_space_after_item_number(self):
        result = self.choose("Item 2.02Results of Operations and Financial Condition")
        self.assertEqual(result["8-K"]["accessionNumber"], "a3")

    def test_other_item_number_is_not_matched(self):
        with self.assertRaises(ValueError):
            self.choose("Item 2.021 Something else")


if __name__ == "__main__":
    unittest.main()
