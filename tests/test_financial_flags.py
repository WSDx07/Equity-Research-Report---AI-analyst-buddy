"""Offline regression tests. All observations and source identifiers are SYNTHETIC."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from equity_desk.financial_flags import TAGS, calculate_flags, from_saved_facts, render_financial_flags


def synthetic_facts():
    facts = {"company": {"ticker": "SYN", "name": "SYNTHETIC ONLY"}, "as_of": "2026-02-01",
             "fiscal_year_end": "2025-12-31", "prior_fiscal_year_end": "2024-12-31", "concepts": {}}
    for name, tag in TAGS.items():
        item = {"tag": tag, "unit": "USD"}
        for slot, year in (("current", 2025), ("prior", 2024)):
            item[slot] = {"val": 10, "end": f"{year}-12-31", "filed": "2026-01-31", "accn": "SYNTHETIC-ANNUAL"}
            if name in ("cash_from_operations", "additions_to_property_and_equipment"):
                item[slot]["start"] = f"{year}-01-01"
        facts["concepts"][name] = item
    return facts


def rows(facts):
    return {row["key"]: row for row in calculate_flags(facts)["flags"]}


class FinancialFlagsTest(unittest.TestCase):
    def test_triggered_flags_keep_dated_inputs_and_no_invented_cause(self):
        facts = synthetic_facts()
        c = facts["concepts"]
        c["cash_from_operations"]["current"]["val"] = 5
        c["cash_and_cash_equivalents"]["current"]["val"] = 9
        c["long_term_debt_noncurrent"]["current"]["val"] = 11
        result = rows(facts)
        self.assertEqual([r["status"] for r in result.values()], ["triggered"] * 3)
        self.assertEqual(result["negative_fcf"]["value"], "-5")
        self.assertEqual(result["declining_cash"]["value"], "-1")
        self.assertEqual(result["rising_debt"]["value"], "1")
        debt = result["rising_debt"]
        self.assertEqual(len(debt["inputs"]), 4)
        self.assertEqual({e["end"] for e in debt["inputs"]}, {"2024-12-31", "2025-12-31"})
        self.assertIn("working capital", result["negative_fcf"]["note"])
        self.assertIn("no cause has been established", result["negative_fcf"]["note"])

    def test_untriggered_and_valid_zeros_are_not_missing(self):
        facts = synthetic_facts()
        for item in facts["concepts"].values():
            for slot in ("current", "prior"):
                item[slot]["val"] = 0
        for row in rows(facts).values():
            self.assertEqual(row["status"], "no_flag")
            self.assertEqual(row["value"], "0")
        facts["concepts"]["cash_from_operations"]["current"]["val"] = 20
        facts["concepts"]["cash_and_cash_equivalents"]["current"]["val"] = 15
        facts["concepts"]["long_term_debt_noncurrent"]["prior"]["val"] = 10
        self.assertEqual([r["status"] for r in rows(facts).values()], ["no_flag"] * 3)

    def test_missing_inputs_do_not_become_zero_and_other_flags_survive(self):
        for name, flag in (("cash_from_operations", "negative_fcf"), ("additions_to_property_and_equipment", "negative_fcf"),
                           ("cash_and_cash_equivalents", "declining_cash"), ("long_term_debt_current", "rising_debt")):
            for missing in (None, "absent"):
                with self.subTest(name=name, missing=missing):
                    facts = synthetic_facts()
                    if missing == "absent":
                        del facts["concepts"][name]
                    else:
                        facts["concepts"][name]["current"]["val"] = None
                    result = rows(facts)
                    self.assertEqual(result[flag]["status"], "insufficient_evidence")
                    self.assertIsNone(result[flag]["value"])
                    self.assertEqual(sum(r["status"] == "no_flag" for r in result.values()), 2)

    def test_positive_and_declared_negative_capex_conventions_agree(self):
        positive = synthetic_facts()
        positive["concepts"]["cash_from_operations"]["current"]["val"] = 3
        negative = copy.deepcopy(positive)
        capex = negative["concepts"]["additions_to_property_and_equipment"]
        capex["current"]["val"] = -10
        capex["sign_convention"] = "negative_outflow"
        self.assertEqual(rows(positive)["negative_fcf"]["value"], "-7")
        self.assertEqual(rows(negative)["negative_fcf"]["value"], "-7")
        self.assertEqual(rows(negative)["negative_fcf"]["inputs"][1]["normalized_outflow"], "10")

    def test_ambiguous_or_conflicting_capex_sign_is_unavailable(self):
        for value, convention in ((-10, None), (-10, "positive_outflow"), (10, "negative_outflow"), (10, "unknown")):
            with self.subTest(value=value, convention=convention):
                facts = synthetic_facts()
                capex = facts["concepts"]["additions_to_property_and_equipment"]
                capex["current"]["val"] = value
                if convention:
                    capex["sign_convention"] = convention
                self.assertEqual(rows(facts)["negative_fcf"]["status"], "insufficient_evidence")

    def test_mismatched_cash_flow_periods_units_and_scope_are_unavailable(self):
        for field, value in (("start", "2025-04-01"), ("end", "2025-09-30"), ("unit", "EUR"), ("coverage", "continuing operations")):
            with self.subTest(field=field):
                facts = synthetic_facts()
                facts["concepts"]["additions_to_property_and_equipment"]["current"][field] = value
                self.assertEqual(rows(facts)["negative_fcf"]["status"], "insufficient_evidence")
        facts = synthetic_facts()
        facts["concepts"]["cash_from_operations"]["tag"] += "ContinuingOperations"
        self.assertEqual(rows(facts)["negative_fcf"]["status"], "insufficient_evidence")

    def test_scaled_unknown_coverage_and_noncanonical_dates_are_unavailable(self):
        for field, value in (("scale", 6), ("currency", "EUR"), ("coverage", None),
                             ("definition", "unknown"), ("end", "20251231")):
            with self.subTest(field=field):
                facts = synthetic_facts()
                facts["concepts"]["cash_and_cash_equivalents"]["current"][field] = value
                self.assertEqual(rows(facts)["declining_cash"]["status"], "insufficient_evidence")

    def test_negative_operating_cash_flow_with_zero_capex_triggers(self):
        facts = synthetic_facts()
        facts["concepts"]["cash_from_operations"]["current"]["val"] = -1
        facts["concepts"]["additions_to_property_and_equipment"]["current"]["val"] = 0
        result = rows(facts)["negative_fcf"]
        self.assertEqual(result["status"], "triggered")
        self.assertEqual(result["value"], "-1")

    def test_cash_definition_currency_scope_and_date_changes_are_unavailable(self):
        for field, value in (("definition", "cash including restricted cash"), ("unit", "USD millions"),
                             ("tag", "us-gaap:CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"),
                             ("coverage", "segment"), ("dimensions", {"segment": "synthetic"}),
                             ("start", "2024-01-01"), ("end", "2025-12-31")):
            with self.subTest(field=field):
                facts = synthetic_facts()
                facts["concepts"]["cash_and_cash_equivalents"]["prior"][field] = value
                self.assertEqual(rows(facts)["declining_cash"]["status"], "insufficient_evidence")

    def test_debt_requires_both_components_same_date_and_same_coverage(self):
        for change in ("missing", "date", "fallback", "definition", "coverage", "currency"):
            with self.subTest(change=change):
                facts = synthetic_facts()
                c = facts["concepts"]
                if change == "missing": c["long_term_debt_current"]["prior"] = None
                if change == "date": c["long_term_debt_current"]["current"]["end"] = "2025-09-30"
                if change == "fallback": c["long_term_debt_noncurrent"]["tag"] = "us-gaap:LongTermDebt"
                if change == "definition": c["long_term_debt_noncurrent"]["prior"]["definition"] = "different debt"
                if change == "coverage": c["long_term_debt_current"]["current"]["coverage"] = "includes leases"
                if change == "currency": c["long_term_debt_current"]["prior"]["unit"] = "EUR"
                self.assertEqual(rows(facts)["rising_debt"]["status"], "insufficient_evidence")

    def test_unknown_nonnumeric_nonfinite_and_bool_are_not_zero(self):
        for value in ("unknown", "NaN", "Infinity", True):
            with self.subTest(value=value):
                facts = synthetic_facts()
                facts["concepts"]["cash_from_operations"]["current"]["val"] = value
                self.assertEqual(rows(facts)["negative_fcf"]["status"], "insufficient_evidence")

    def test_source_dates_and_accession_are_required(self):
        for field, value in (("filed", None), ("filed", "2027-01-01"), ("accn", None), ("end", "bad-date")):
            with self.subTest(field=field, value=value):
                facts = synthetic_facts()
                facts["concepts"]["cash_from_operations"]["current"][field] = value
                self.assertEqual(rows(facts)["negative_fcf"]["status"], "insufficient_evidence")

    def test_missing_or_malformed_saved_facts_render_explicit_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic-facts.json"
            for content in (None, "not json", "[]", '{"concepts": null}'):
                if content is not None:
                    path.write_text(content, encoding="utf-8")
                result = from_saved_facts(path)
                self.assertEqual([r["status"] for r in result["flags"]], ["insufficient_evidence"] * 3)
                self.assertEqual(render_financial_flags(result).count("Unavailable: insufficient evidence"), 3)

    def test_renderer_discloses_inputs_formula_sources_and_distinct_scope(self):
        facts = synthetic_facts()
        original = copy.deepcopy(facts)
        result = calculate_flags(facts, source_file="team/synthetic-facts.json")
        text = render_financial_flags(result)
        for expected in ("## Financial flags", "10 - 10 = 0 USD", "2025-01-01 to 2025-12-31",
                         "as of 2024-12-31", "SYNTHETIC-ANNUAL", "filed 2026-01-31", "USD",
                         "[Saved structured facts](<team/synthetic-facts.json>)", "excludes other short-term borrowings",
                         "original Verifier marks do not cover this section", "do not prove financial distress"):
            self.assertIn(expected, text)
        self.assertEqual(facts, original)
        json.dumps(result)  # Persistable without custom Decimal encoders.

    def test_existing_collector_adds_cash_from_same_mocked_companyfacts_response(self):
        from equity_research_data_desk import Desk
        desk = Desk.__new__(Desk)
        current = {"val": 10, "start": "2025-01-01", "end": "2025-12-31", "accn": "SYNTHETIC", "filed": "2026-01-31", "form": "10-K"}
        prior = dict(current, start="2024-01-01", end="2024-12-31")
        cash_current = {k: v for k, v in current.items() if k != "start"}
        cash_prior = {k: v for k, v in prior.items() if k != "start"}
        raw = {"facts": {"us-gaap": {
            "Revenues": {"units": {"USD": [current, prior]}},
            "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": [cash_current, cash_prior]}},
        }}}
        desk.client = Mock()
        desk.client.json.return_value = raw
        desk.submissions = Mock(return_value={"rows": [{"form": "10-K", "reportDate": "2025-12-31"}]})
        facts = desk.collect_facts({"ticker": "SYN", "cik": 1})
        self.assertEqual(facts["concepts"]["cash_and_cash_equivalents"]["current"], cash_current)
        self.assertEqual(facts["concepts"]["cash_and_cash_equivalents"]["prior"], cash_prior)
        self.assertEqual(desk.client.json.call_count, 1)


if __name__ == "__main__":
    unittest.main()
