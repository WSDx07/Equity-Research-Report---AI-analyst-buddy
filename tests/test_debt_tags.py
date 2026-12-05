import unittest

from equity_research_data_desk import CONCEPTS, Desk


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


if __name__ == "__main__":
    unittest.main()
