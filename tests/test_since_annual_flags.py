import json
import unittest
from pathlib import Path

from credit_desk import since_annual_flags

CADRE = Path(__file__).resolve().parents[1] / "one_desk_runs" / "CREDIT_CDRE_2026-12-03_09-21-41_543941_-0500" / "facts.json"


def fact(tag, value, end):
    return {"tag": tag, "value": value, "unit": "USD", "start": None, "end": end, "filed": "2026-11-04", "accession": "0000000000-26-000001"}


class SinceAnnualFlagsTest(unittest.TestCase):
    @unittest.skipUnless(CADRE.is_file(), "saved Cadre run not present")
    def test_cadre_cash_and_debt_since_the_10k(self):
        facts = json.loads(CADRE.read_text(encoding="utf-8"))
        rows = {row["key"]: row for row in since_annual_flags(facts["metrics_by_filing"], facts["as_of"])}
        self.assertEqual(rows["declining_cash_since_10k"]["value"], "-58982000")      # 63,916,000 - 122,898,000
        self.assertEqual(rows["rising_debt_since_10k"]["value"], "62225000")          # 369,478,000 - 307,253,000
        self.assertEqual({row["status"] for row in rows.values()}, {"triggered"})

    def test_no_10q_gives_unknown_rows_not_zero(self):
        annual = {"cash": fact("us-gaap:CashAndCashEquivalentsAtCarryingValue", "100", "2025-12-31")}
        rows = since_annual_flags({"10-K": annual}, "2026-12-03")
        self.assertEqual([row["status"] for row in rows], ["insufficient_evidence", "insufficient_evidence"])

    def test_a_changed_tag_is_not_compared(self):
        metrics = {"10-K": {"cash": fact("us-gaap:CashAndCashEquivalentsAtCarryingValue", "100", "2025-12-31")},
                   "10-Q": {"cash": fact("us-gaap:Cash", "50", "2026-09-30")}}
        rows = {row["key"]: row for row in since_annual_flags(metrics, "2026-12-03")}
        self.assertEqual(rows["declining_cash_since_10k"]["status"], "insufficient_evidence")


if __name__ == "__main__":
    unittest.main()
