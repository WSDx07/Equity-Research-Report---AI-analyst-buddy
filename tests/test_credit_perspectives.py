import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import credit_perspectives as cp

class Client:
    def json(self, url):
        if 'company_tickers' in url:
            return {'0': {'ticker': 'RIV', 'title': 'RIVAL CORP', 'cik_str': 2}}
        return {'filings': {'recent': {'form': ['10-K'], 'filingDate': ['2025-01-01'], 'reportDate': ['2024-12-31'], 'accessionNumber': ['0000000002-25-000001'], 'primaryDocument': ['r.htm']}}}
    def get(self, url):
        return b'<p>Rival evidence.</p>'

class Model:
    def __init__(self, invalid=False):
        self.models = self
        self.calls = []
        self.invalid = invalid
    def generate_content(self, **kw):
        self.calls.append(json.loads(kw['contents']))
        claim = {'kind': 'fact', 'text': 'Cash is 5 USD.', 'source_file': 'facts.json', 'quote': 'wrong' if self.invalid else 'cash 5', 'evidence_id': ''}
        return SimpleNamespace(parsed={'findings': [claim], 'challenge': [{'kind': 'judgment', 'text': 'The gap needs review.', 'source_file': 'facts.json', 'quote': 'cash 5', 'evidence_id': ''}], 'future_pressure': [{'kind': 'scenario', 'text': 'Refinancing may increase pressure.', 'evidence_id': ''}], 'unresolved_questions': ['What are maturities?']})

class ReviewTests(unittest.TestCase):
    def test_numeric_and_period_claims_are_checked_against_passage(self):
        def issues(text, quote, source='facts.json'):
            claim = cp.Claim(kind='fact', text=text, evidence_id='', source_file=source, quote=quote)
            return cp.claim_source_issues(claim, {}, {source: quote})
        self.assertEqual(issues('Cash was $36.31 billion.', '"value": "36305000000"'), [])
        self.assertTrue(issues('Cash was $36.31 billion and debt was $78 billion.', '"value": "36305000000"'))
        catalog = {'E002': {'source_file': 'debt.json', 'quote': '"value": "78000000000"'}}
        claim = cp.Claim(kind='fact', text='Cash was $36.31 billion and debt was $78 billion.', evidence_id='', evidence_ids=['E002'], source_file='cash.json', quote='"value": "36305000000"')
        self.assertEqual(cp.claim_source_issues(claim, catalog, {'cash.json': claim.quote, 'debt.json': catalog['E002']['quote']}), [])
        claim.evidence_ids = ['missing']
        self.assertTrue(cp.claim_source_issues(claim, catalog, {'cash.json': claim.quote}))
        self.assertTrue(issues('The cash buffer is low.', '"calculation": "36305000000 - 35934000000 = 371000000 USD"; cash', 'financial_flags.json'))
        self.assertTrue(issues('The FY-end to Q3 cash rise was 25% YoY.', 'cash value'))
        self.assertTrue(issues('Growth slowed from $79.975 billion to $28.076 billion over a nine-month span.', '"value": "79975000000", "start": "2025-01-01", "end": "2025-12-31"'))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)
        (self.folder / 'credit_report.md').write_text('Original report', encoding='utf-8')
        (self.folder / 'facts.json').write_text('cash 5', encoding='utf-8')
        self.company = {'ticker': 'ISS', 'name': 'ISSUER', 'cik': 1}
        self.filing = {'file': 'issuer.txt', 'filed': '2025-01-01', 'url': 'https://sec.gov/x', 'text': 'We compete with RIVAL CORP in cloud.'}
    def tearDown(self): self.temp.cleanup()
    def test_roles_and_sources(self):
        model = Model()
        status = cp.build_review(self.folder, self.company, '2025-12-31', [self.filing], Client(), model_client=model)
        self.assertEqual(status, 'complete')
        self.assertEqual(len(model.calls), 3)
        self.assertEqual(len({x['role'] for x in model.calls}), 3)
        self.assertNotIn('cfo_perspectives', model.calls[0])
        self.assertNotIn('cfo_perspectives', model.calls[1])
        self.assertEqual(set(model.calls[2]['cfo_perspectives']), {'company_cfo', 'rival_cfo'})
        self.assertEqual(model.calls[2]['cfo_perspectives']['company_cfo']['output']['findings'][0]['text'], 'Cash is 5 USD.')
        self.assertIn('Credit Review Judge', model.calls[2]['role'])
        self.assertEqual(json.loads((self.folder / 'competitor_selection.json').read_text())['ticker'], 'RIV')
        self.assertIn('team verifier did not verify', (self.folder / 'credit_perspectives.md').read_text(encoding='utf-8'))
        self.assertIn('### In plain English', (self.folder / 'credit_perspectives.md').read_text(encoding='utf-8'))
        self.assertIn('What could change', (self.folder / 'credit_perspectives.md').read_text(encoding='utf-8'))

    def test_takeaway_is_checked_like_other_claims(self):
        class TakeawayModel(Model):
            def generate_content(self, **kw):
                response = super().generate_content(**kw)
                response.parsed['takeaway'] = {'kind': 'fact', 'text': 'Cash is $9.', 'source_file': 'facts.json', 'quote': 'cash 5', 'evidence_id': ''}
                return response
        self.assertEqual(cp.build_review(self.folder, self.company, '2025-12-31', [self.filing], Client(), model_client=TakeawayModel()), 'incomplete')
        review = (self.folder / 'credit_perspectives.md').read_text(encoding='utf-8')
        self.assertIn('Cash is $9. **Source check failed; unverified.**', review)
    def test_bad_quote_and_incomplete_response(self):
        status = cp.build_review(self.folder, self.company, '2025-12-31', [self.filing], Client(), model_client=Model(True))
        self.assertEqual(status, 'incomplete')
        review = (self.folder / 'credit_perspectives.md').read_text(encoding='utf-8')
        self.assertIn('Cash is 5 USD.', review)
        self.assertIn('Source check failed; unverified.', review)
        self.assertIn('## Credit Review Judge', review)
        judge_input = json.loads((self.folder / 'credit_review_judge_input.json').read_text(encoding='utf-8'))
        self.assertEqual(judge_input['cfo_perspectives']['company_cfo']['source_check'], 'failed')
        self.assertTrue((self.folder / 'company_cfo_output.json').exists())
        class Bad(Model):
            def generate_content(self, **kw): return SimpleNamespace(parsed={'findings': []})
        self.assertEqual(cp.build_review(self.folder, self.company, '2025-12-31', [self.filing], Client(), model_client=Bad()), 'incomplete')
    def test_supplied_and_generic(self):
        selected = cp.select_competitor(Client(), self.company, '2025-12-31', [self.filing], 'RIV', self.folder)
        self.assertEqual(selected['method'], 'supplied')
        self.assertTrue((self.folder / selected['filing']['file']).exists())
        generic = cp.select_competitor(Client(), self.company, '2025-12-31', [dict(self.filing, text='No competitor named.')], None, self.folder)
        self.assertEqual(generic['method'], 'generic')

    def test_evidence_identifiers_are_resolved_and_invalid_ids_flagged(self):
        (self.folder / 'facts.json').write_text('{\n  "cash": {\n    "value": "5",\n    "unit": "USD"\n  }\n}', encoding='utf-8')
        class IdentifierModel(Model):
            def generate_content(self, **kw):
                payload = json.loads(kw['contents'])
                ident = next(iter(payload['evidence_catalog']))
                claim = {'kind': 'fact', 'text': 'Cash is 5 USD.', 'evidence_id': ident}
                return SimpleNamespace(parsed={'findings': [claim], 'challenge': [claim],
                    'future_pressure': [{'kind': 'scenario', 'text': 'Refinancing may increase pressure.', 'evidence_id': ''}],
                    'unresolved_questions': ['What are maturities?']})
        self.assertEqual(cp.build_review(self.folder, self.company, '2025-12-31', [self.filing], Client(), model_client=IdentifierModel()), 'complete')
        output = json.loads((self.folder / 'company_cfo_output.json').read_text(encoding='utf-8'))
        self.assertEqual(output['findings'][0]['source_file'], 'facts.json')
        self.assertIn('"value": "5"', output['findings'][0]['quote'])
        class BadId(IdentifierModel):
            def generate_content(self, **kw):
                result = super().generate_content(**kw)
                result.parsed['findings'][0]['evidence_id'] = 'E99999'
                return result
        self.assertEqual(cp.build_review(self.folder, self.company, '2025-12-31', [self.filing], Client(), model_client=BadId()), 'incomplete')
        self.assertIn('Source check failed; unverified.', (self.folder / 'credit_perspectives.md').read_text(encoding='utf-8'))

    def test_failed_source_reference_is_retried_and_both_versions_saved(self):
        class RepairModel(Model):
            def generate_content(self, **kw):
                payload = json.loads(kw['contents'])
                self.invalid = 'source_check_errors' not in payload
                return super().generate_content(**kw)
        model = RepairModel()
        status = cp.build_review(self.folder, self.company, '2025-12-31', [self.filing], Client(), model_client=model)
        self.assertEqual(status, 'complete')
        self.assertEqual(len(model.calls), 6)
        self.assertTrue((self.folder / 'company_cfo_first_output.json').exists())
        self.assertTrue((self.folder / 'company_cfo_retry_output.json').exists())


class ReadableQuestionsTest(unittest.TestCase):
    def test_json_object_question_is_readable_and_syntax_fragments_are_dropped(self):
        raw = ['{"kind":"unresolved_question","text":"When does debt mature?"}', '{', '},', '[]']
        self.assertEqual(cp.readable_questions(raw), ['When does debt mature?'])

    def test_json_pieces_and_repeats_are_dropped(self):
        raw = ['What is the interest expense?', 'kind": "unresolved_question"', 'evidence_id": ""',
               'text": "What is the interest expense?"', 'What is the interest expense?', '  ']
        self.assertEqual(cp.readable_questions(raw), ['What is the interest expense?'])

    def test_saved_cadre_questions(self):
        path = Path('one_desk_runs/CREDIT_CDRE_2026-12-03_09-21-41_543941_-0500/rival_cfo_output.json')
        if not path.is_file():
            self.skipTest('saved run is not in this checkout')
        questions = cp.readable_questions(json.loads(path.read_text(encoding='utf-8'))['unresolved_questions'])
        self.assertEqual(len(questions), 3)
        self.assertFalse(any('":' in q for q in questions))


class EvidenceCatalogLimitTest(unittest.TestCase):
    def test_late_json_values_are_not_cut_by_overlapping_passages(self):
        from credit_perspectives import evidence_catalog
        rows = [{"concept": "cash", "value": str(index), "unit": "USD", "start": None, "end": "2026-09-30", "filed": "2026-11-04"} for index in range(40)]
        catalog = evidence_catalog({"financial_flags.json": json.dumps({"inputs": rows}, indent=2)})
        quotes = " ".join(item["quote"] for item in catalog.values())
        self.assertIn('"value": "39"', quotes)
        self.assertEqual(len(catalog), 40)


if __name__ == '__main__': unittest.main()
