import unittest
from datetime import date
from equity_desk.agency_evidence import discover, discover_exa, validate


class Response:
    url = 'https://www.spglobal.com/ratings/action'
    content = b'<html>02-Jul-2025 Oracle affirmed BBB long-term issuer credit rating with a negative outlook.</html>'
    def raise_for_status(self):
        pass


class AgencyEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.company = {'name': 'ORACLE CORP', 'cik': 1341439}
        self.record = {'agency': 'S&P Global Ratings', 'issuer': 'Oracle', 'cik': '1341439',
                       'rating': 'BBB', 'rating_date': '2025-07-02', 'scope': 'issuer',
                       'outlook': 'negative', 'source': Response.url,
                       'quote': 'Oracle affirmed BBB long-term issuer credit rating with a negative outlook.'}
        self.fetch = lambda *args, **kwargs: Response()

    def test_dated_rating_stale_and_future(self):
        self.assertIn('stale', validate(self.record, self.company, date(2026, 12, 2), self.fetch)['status'])
        self.assertEqual(validate(self.record, self.company, date(2025, 1, 1), self.fetch)['status'], 'unavailable')

    def test_bond_rating_and_wrong_issuer_rejected(self):
        for changes in ({'scope': 'bond'}, {'cik': '1'}, {'issuer': 'Microsoft'}, {'rating': 'AAA'}, {'outlook': 'stable'}):
            self.assertEqual(validate(self.record | changes, self.company, date(2026, 1, 1), self.fetch)['status'], 'unavailable')

    def test_bad_domains_and_unsupported_quote_rejected(self):
        for changes in ({'source': 'https://evilspglobal.com/foo'}, {'quote': 'Oracle has an issuer credit rating of BBB.'}, {'rating_date': '2025-07-03'}):
            self.assertEqual(validate(self.record | changes, self.company, date(2026, 1, 1), self.fetch)['status'], 'unavailable')

    def test_discovery_checks_agency_page_and_source_date(self):
        import json
        today = date.today()
        published = today.strftime('%d-%b-%Y')
        quote = "Oracle's BBB issuer credit rating was affirmed."
        class Page(Response):
            content = ('<script id="__NEXT_DATA__" type="application/json">' + json.dumps({'type':'date','text':published,'article':quote}) + '</script>').encode()
        class Search(Response):
            def json(self):
                return {'articles': [{'url': Response.url, 'title': 'Oracle action'}]}
        def fetch(url, **kwargs):
            return Search() if 'gdeltproject.org' in url else Page()
        rating, audit = discover(self.company, today, fetch)
        self.assertEqual(rating['rating'], 'BBB')
        self.assertEqual(audit['candidates'][0]['result'], 'dated issuer rating evidence verified')

    def test_discovery_does_not_use_search_snippet_as_rating(self):
        class Search(Response):
            def json(self):
                return {'articles': [{'url': 'https://example.com/article', 'title': 'Oracle AAA issuer rating'}]}
        rating, audit = discover(self.company, date.today(), lambda *a, **kw: Search())
        self.assertIsNone(rating)
        self.assertNotEqual(audit['candidates'][0]['result'], 'dated issuer rating evidence verified')

    def test_discovery_reports_search_failure(self):
        import requests
        def fail(*args, **kwargs):
            raise requests.Timeout()
        rating, audit = discover(self.company, date.today(), fail)
        self.assertIsNone(rating)
        self.assertEqual(audit['status'], 'unavailable')

    def test_keyless_web_search_verifies_found_agency_page(self):
        import json
        from unittest.mock import patch
        class RpcResponse:
            headers = {'Content-Type': 'application/json'}
            def __init__(self, payload):
                self.payload = payload
                self.text = json.dumps(payload)
            def json(self): return self.payload
            def raise_for_status(self): pass
        class Session:
            def post(self, endpoint, headers, json, timeout):
                if json['method'] == 'initialize':
                    return RpcResponse({'result': {}})
                return RpcResponse({'result': {'content': [{'type': 'text', 'text': 'Title: Action\nURL: https://spglobal.com/ratings/action\n'}]}})
        verified = {'rating': 'BBB-', 'rating_date': '2026-07-09', 'status': 'dated action'}
        audit = {'status': 'searched', 'candidates': [{'result': 'dated issuer rating evidence verified'}]}
        with patch('equity_desk.agency_evidence.discover', return_value=(verified, audit)) as check:
            found, result = discover_exa(self.company, '2026-12-02', session=Session())
        self.assertEqual(found['rating'], 'BBB-')
        self.assertEqual(result['provider'], 'Exa keyless MCP')
        self.assertEqual(check.call_args.kwargs['articles_override'][0]['url'], 'https://spglobal.com/ratings/action')

    def test_keyless_web_search_failure_is_visible(self):
        import requests
        class Session:
            def post(self, *args, **kwargs): raise requests.Timeout()
        found, audit = discover_exa(self.company, '2026-12-02', session=Session())
        self.assertIsNone(found)
        self.assertEqual(audit['status'], 'unavailable')
