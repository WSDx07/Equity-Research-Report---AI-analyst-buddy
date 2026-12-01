import unittest

from equity_research_data_desk import CONCEPTS, Desk


def annual(end: str, start: str, val: int) -> dict:
    return {"start": start, "end": end, "val": val, "form": "10-K", "fp": "FY", "filed": "2000-01-01" if end < "2000" else end[:4] + "-09-15"}


class RevenueTagTest(unittest.TestCase):
    def choose(self, facts: dict) -> tuple:
        tags, unit, duration = CONCEPTS["total_revenue"]
        desk = object.__new__(Desk)
        return desk.choose_tag({"us-gaap": facts}, tags, unit, duration)

    def test_including_assessed_tax_is_used_when_it_is_the_only_current_tag(self):
        # Shape of a filer that stopped using Revenues in 2020 and now reports
        # RevenueFromContractWithCustomerIncludingAssessedTax.
        facts = {
            "Revenues": {"units": {"USD": [annual("2020-07-31", "2019-08-01", 100)]}},
            "RevenueFromContractWithCustomerIncludingAssessedTax": {"units": {"USD": [
                annual("2025-07-31", "2024-08-01", 300),
                annual("2026-07-31", "2025-08-01", 400),
            ]}},
        }
        tag, records = self.choose(facts)
        self.assertEqual(tag, "RevenueFromContractWithCustomerIncludingAssessedTax")
        self.assertEqual(max(record["end"] for record in records), "2026-07-31")

    def test_excluding_assessed_tax_keeps_priority_on_the_same_period(self):
        same = [annual("2026-01-31", "2025-02-01", 500)]
        facts = {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {"units": {"USD": same}},
            "RevenueFromContractWithCustomerIncludingAssessedTax": {"units": {"USD": same}},
        }
        tag, _ = self.choose(facts)
        self.assertEqual(tag, "RevenueFromContractWithCustomerExcludingAssessedTax")


if __name__ == "__main__":
    unittest.main()
