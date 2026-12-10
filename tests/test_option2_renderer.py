"""Focused offline checks for the additive renderer; no desk or network imports."""
import hashlib
import json
import re
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

import option2_renderer as renderer


ROOT = Path(__file__).resolve().parents[1]
WMT = ROOT / "runs/live/Week 11-16to11-22/Sam_WMT/WMT_2026-11-19_21-11-20_008030_-0500"


class Option2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in WMT.rglob("*") if p.is_file()}
        cls.reference_hash = hashlib.sha256((renderer.REFERENCE / "index.html").read_bytes()).hexdigest()
        cls.saved_run = renderer.SavedRun(WMT)
        cls.page, cls.provenance = renderer.build_html(cls.saved_run)
        data = re.search(r'<script id="option2-data" type="application/json">(.*?)</script>', cls.page, re.S)[1]
        cls.data = json.loads(data)

    def fixture(self, directory, report=None):
        root = Path(directory)/"run"
        (root/"team").mkdir(parents=True)
        metadata = {"ticker": "EXM", "started_at": "2026-11-19T21:00:00-05:00", "report": "old-workstation/final_report.md", "parts": [{"part": "hook", "seconds": 1}]}
        facts = {"company": {"ticker": "EXM", "name": 'Example </script><script>alert(1)</script>'}, "as_of": "2026-11-19", "concepts": {}}
        for filename, data in [("run.json", metadata), ("team/facts.json", facts), ("team/verifier_output.json", [])]:
            (root/filename).write_text(json.dumps(data), encoding="utf-8")
        (root/"final_report.md").write_text(report or "## Investment Recommendation\n\n**Hold** — Saved judgment.\n", encoding="utf-8")
        return root

    def evidence(self, root, **extra):
        data = {"schema_version": 1, "ticker": "EXM", "analysis_date": "2026-11-19", **extra}
        (root/"option2_evidence.json").write_text(json.dumps(data), encoding="utf-8")

    def test_saved_wmt_identity_figures_periods_records_and_no_source_mutation(self):
        self.assertEqual(self.data["company"]["ticker"], "WMT")
        self.assertEqual(self.data["company"]["name"], "Walmart Inc.")
        self.assertEqual(self.data["analysis_date"], "2026-11-19")
        self.assertEqual(self.data["rating"], "HOLD")
        q = self.data["quarter"]
        self.assertEqual((q["start"], q["end"], q["prior_end"]), ("2026-08-01", "2026-10-31", "2025-10-31"))
        self.assertEqual(q["release_date"], "2026-11-19")
        self.assertEqual(q["revenue"], "188835000000")
        self.assertEqual((q["eps"], q["eps_prior"]), ("0.62", "0.77"))
        self.assertEqual(self.data["revenue_ttm_usd"], "745179000000")
        self.assertIn("$745,179.0", self.page)
        self.assertIn("$713,163.0", self.page)
        self.assertIn("5.2%", self.page)
        ledger = json.loads((WMT/"team/verifier_output.json").read_text(encoding="utf-8"))
        self.assertEqual(self.data["verifier_records"], ledger)
        self.assertEqual(len(ledger), 50)
        self.assertEqual(self.data["report_text"], (WMT/"final_report.md").read_bytes().decode("utf-8-sig"))
        self.assertNotRegex(self.page, r"SNOW|Snowflake|282\.53|106\.2B|CoWork")
        urls = json.loads((WMT/"team/filings.json").read_text(encoding="utf-8"))["document_urls"]
        for url in urls.values():
            self.assertIn('href="'+url+'"', self.page)
        self.assertTrue(all(hashlib.sha256(p.read_bytes()).hexdigest() == digest for p, digest in self.source_hashes.items()))
        self.assertEqual(hashlib.sha256((renderer.REFERENCE/"index.html").read_bytes()).hexdigest(), self.reference_hash)

    def test_missing_values_do_not_borrow_reference_data_or_infer_nonpayer(self):
        self.assertIsNone(self.data["market"]["close"])
        self.assertIsNone(self.data["market"]["market_cap"])
        self.assertIsNone(self.data["market"]["pe"])
        self.assertIsNone(self.data["market"]["dividend"])
        self.assertEqual(self.data["market"]["prices"], [])
        self.assertIn("Price Series Unavailable", self.page)
        self.assertNotIn(">No Dividend<", self.page)

    def test_escaping_links_images_and_script_data(self):
        report = '## Test\n<script>alert(1)</script>\n\n[Unsafe](javascript:alert(1)) [Local](file:///private) [Source](https://example.com/a?q=1&b=2)\n\n![Remote](https://example.com/image.png)\n\nhttps://example.com/plain\n'
        with tempfile.TemporaryDirectory() as temp:
            root = self.fixture(temp, report)
            page, _ = renderer.build_html(renderer.SavedRun(root))
            self.assertNotIn("<script>alert(1)</script>", page)
            self.assertNotIn('href="javascript:', page)
            self.assertNotIn('href="file:', page)
            self.assertNotIn("<img", page)
            self.assertIn('href="https://example.com/a?q=1&amp;b=2"', page)
            self.assertIn('href="https://example.com/plain"', page)
            data = json.loads(re.search(r'<script id="option2-data" type="application/json">(.*?)</script>', page, re.S)[1])
            self.assertEqual(data["report_text"], (root/"final_report.md").read_bytes().decode("utf-8-sig"))

    def test_foreign_evidence_and_conflicting_run_identity_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = self.fixture(temp)
            self.evidence(root)
            path = root/"option2_evidence.json"
            evidence = json.loads(path.read_text()); evidence["ticker"] = "OTHER"
            path.write_text(json.dumps(evidence))
            with self.assertRaisesRegex(ValueError, "match this run"):
                renderer.build_html(renderer.SavedRun(root))
            facts = json.loads((root/"team/facts.json").read_text()); facts["company"]["ticker"] = "OTHER"
            (root/"team/facts.json").write_text(json.dumps(facts))
            with self.assertRaisesRegex(ValueError, "different tickers"):
                renderer.SavedRun(root)

    def test_cutoff_filters_prices_and_news_and_keeps_calendar_spacing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = self.fixture(temp)
            self.evidence(root, prices={"currency": "USD", "source_url": "https://example.com/prices", "price_basis": "split-adjusted close", "observations": [{"date": "2026-11-12", "close_usd": 100}, {"date": "2026-11-18", "close_usd": 110}, {"date": "2026-11-19", "close_usd": 120}, {"date": "2026-11-20", "close_usd": 130}]}, news=[{"ticker": "EXM", "title": "Eligible", "date": "2026-11-18", "source_url": "https://example.com/news"}, {"ticker": "EXM", "title": "Future news", "date": "2026-11-20", "source_url": "https://example.com/future"}, {"ticker": "OTHER", "title": "Foreign news", "date": "2026-11-18", "source_url": "https://example.com/foreign"}])
            run = renderer.SavedRun(root)
            ev = renderer.optional_evidence(run)
            market = renderer.saved_market(run, ev)
            self.assertEqual([r["date"] for r in market["prices"]], ["2026-11-12", "2026-11-18"])
            self.assertEqual(market["close"]["date"], "2026-11-18")
            self.assertEqual([n["title"] for n in renderer.saved_news(run, ev)], ["Eligible"])
            self.assertIn('viewBox="0 0 984 352"', renderer.plot_chart(market))

    def test_negative_trailing_pe_requires_dated_gaap_eps_not_forward(self):
        with tempfile.TemporaryDirectory() as temp:
            root = self.fixture(temp)
            prices = {"currency": "USD", "price_basis": "split-adjusted close", "source_url": "https://example.com/prices", "observations": [{"date": "2026-11-18", "close_usd": 100}]}
            eps = {"basis": "GAAP diluted", "price_basis": "split-adjusted close", "unit": "USD/share", "value": -2, "start": "2025-11-01", "end": "2026-10-31", "filed": "2026-11-15", "source_url": "https://example.com/earnings"}
            self.evidence(root, prices=prices, trailing_eps=eps)
            page, provenance = renderer.build_html(renderer.SavedRun(root))
            self.assertIn("(50.00x)", page)
            self.assertIn("GAAP Loss", page)
            self.assertEqual(provenance["market_selection"]["pe"]["value"], "-50")
            eps["basis"] = "adjusted forward"
            self.evidence(root, prices=prices, trailing_eps=eps)
            run = renderer.SavedRun(root)
            self.assertIsNone(renderer.saved_market(run, renderer.optional_evidence(run))["pe"])

    def test_parser_excludes_percent_columns_and_accounting_signs(self):
        self.assertEqual(renderer.statement_numbers("Revenue | 100 | 80 | 25 | % | 300 | 250 | 20 | %"), [Decimal(100), Decimal(80), Decimal(300), Decimal(250)])
        self.assertEqual(renderer.statement_numbers("Loss | (10) | (20) | (50 | %) | (30) | (40) | (25 | %)"), [Decimal(-10), Decimal(-20), Decimal(-30), Decimal(-40)])
        self.assertEqual(renderer.fmt(-12.9, suffix="%"), "(12.9%)")
        self.assertEqual(renderer.money(-.65, eps=True), "($0.65)")

    def test_incomplete_run_and_writes_into_originals_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = self.fixture(temp)
            with self.assertRaisesRegex(ValueError, "outside the input"):
                renderer.render(root, root/"preview.html")
            with self.assertRaisesRegex(ValueError, "outside the input"):
                renderer.render(root, renderer.REFERENCE/"index.html")
            output = Path(temp)/"preview.html"
            renderer.render(root, output)
            self.assertTrue(output.with_suffix(".provenance.json").is_file())
            with self.assertRaisesRegex(ValueError, "already exists"):
                renderer.render(root, output)
            meta = json.loads((root/"run.json").read_text()); meta["error"] = "failed"
            (root/"run.json").write_text(json.dumps(meta))
            with self.assertRaisesRegex(ValueError, "failed"):
                renderer.SavedRun(root)


if __name__ == "__main__":
    unittest.main()
