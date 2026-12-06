import unittest

import json
from pathlib import Path

from equity_desk.report_metrics import metrics
from equity_research_data_desk import CONCEPTS, Desk

MACYS = Path(__file__).resolve().parents[1] / "one_desk_runs" / "M_2026-12-02_17-18-38_338699_-0500" / "team" / "facts.json"


def instant(end: str, val: int) -> dict:
    return {"end": end, "val": val, "form": "10-K", "fp": "FY", "filed": end[:4] + "-03-27"}


class DebtTagTest(unittest.TestCase):
    def choose(self, facts: dict, ceiling: str) -> tuple:
        tags, unit, duration = CONCEPTS["long_term_debt_noncurrent"]
        desk = object.__new__(Desk)
        return desk.choose_tag({"us-gaap": facts}, tags, unit, duration, ceiling)

    def test_debt_with_finance_leases_is_used_when_long_term_debt_stopped(self):
        # Shape of the Macy's facts (Dec 2026): LongTermDebt ends in 2024, and the
        # balance sheet line "Long-Term Debt 2,432 / 2,773" uses the lease-inclusive tag.
        facts = {
            "LongTermDebt": {"units": {"USD": [instant("2024-02-03", 2998000000)]}},
            "LongTermDebtAndCapitalLeaseObligations": {"units": {"USD": [
                instant("2024-02-03", 2998000000), instant("2025-02-01", 2773000000), instant("2026-01-31", 2432000000)]}},
        }
        tag, records = self.choose(facts, "2026-01-31")
        self.assertEqual(tag, "LongTermDebtAndCapitalLeaseObligations")
        self.assertIn(2432000000, [record["val"] for record in records if record["end"] == "2026-01-31"])

    def test_noncurrent_tag_keeps_priority_on_the_same_period(self):
        same = [instant("2026-01-31", 100)]
        facts = {"LongTermDebtNoncurrent": {"units": {"USD": same}},
                 "LongTermDebtAndCapitalLeaseObligations": {"units": {"USD": same}}}
        tag, _ = self.choose(facts, "2026-01-31")
        self.assertEqual(tag, "LongTermDebtNoncurrent")

    def test_current_debt_falls_back_to_debt_current(self):
        tags, unit, duration = CONCEPTS["long_term_debt_current"]
        desk = object.__new__(Desk)
        tag, _ = desk.choose_tag({"us-gaap": {"DebtCurrent": {"units": {"USD": [instant("2026-01-31", 0)]}}}}, tags, unit, duration, "2026-01-31")
        self.assertEqual(tag, "DebtCurrent")


class DebtToEquityTest(unittest.TestCase):
    @unittest.skipUnless(MACYS.is_file(), "saved Macy's run not present")
    def test_debt_to_equity_uses_debt_with_finance_leases(self):
        facts = json.loads(MACYS.read_text(encoding="utf-8"))
        equity = facts["concepts"]["stockholders_equity"]["current"]
        record = lambda val: dict(equity, val=val)
        facts["concepts"]["long_term_debt_noncurrent"] = {"tag": "us-gaap:LongTermDebtAndCapitalLeaseObligations", "unit": "USD", "current": record(2432000000), "prior": record(2773000000)}
        facts["concepts"]["long_term_debt_current"] = {"tag": "us-gaap:DebtCurrent", "unit": "USD", "current": record(0), "prior": record(6000000)}
        rows = metrics(facts, {}, None)
        self.assertEqual(rows["debt_to_equity"][1], "0.5004")  # (2,432 + 0) / 4,860

    @unittest.skipUnless(MACYS.is_file(), "saved Macy's run not present")
    def test_total_long_term_debt_tag_still_gives_no_ratio(self):
        facts = json.loads(MACYS.read_text(encoding="utf-8"))
        equity = facts["concepts"]["stockholders_equity"]["current"]
        facts["concepts"]["long_term_debt_noncurrent"] = {"tag": "us-gaap:LongTermDebt", "unit": "USD", "current": dict(equity, val=2432000000), "prior": None}
        facts["concepts"]["long_term_debt_current"] = {"tag": "us-gaap:DebtCurrent", "unit": "USD", "current": dict(equity, val=0), "prior": None}
        self.assertNotIn("debt_to_equity", metrics(facts, {}, None))


if __name__ == "__main__":
    unittest.main()
