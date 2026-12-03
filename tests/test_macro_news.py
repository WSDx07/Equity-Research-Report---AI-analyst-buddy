import json
import tempfile
import unittest
from unittest import mock
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from equity_desk import macro_news

class MacroNewsTests(unittest.TestCase):
    def test_historical_run_rejects_later_filings_and_revised_macro(self):
        class SEC:
            def json(self, url):
                return {'filings':{'recent':{'form':['8-K','8-K'], 'filingDate':['2020-01-01','2020-03-01'], 'accessionNumber':['0000000001-20-000001','0000000001-20-000002'], 'primaryDocument':['a.htm','b.htm']},'files':[]}}
            def get(self, url): return b'<p>Company reported a development.</p>'
        def no_web(*args,**kwargs): raise AssertionError('Historical search must not fetch revised macro or current news')
        data=macro_news.collect({'name':'Fictional Inc','cik':1},'2020-02-01',client=SEC(),get=no_web)
        sources=list(data['evidence'].values())
        self.assertEqual(len(sources),1)
        self.assertEqual(sources[0]['date'],'2020-01-01')
        self.assertTrue(any('Historical macro' in x for x in data['gaps']))

    def test_invalid_model_evidence_cannot_change_decision(self):
        fake=SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw:SimpleNamespace(parsed={
            'macro':[{'text':'invented','evidence_ids':['fake']}],
            'developments':[{'text':'invented','evidence_ids':['fake']}],
            'industry':[{'text':'x','evidence_ids':['fake']}], 'cases':[{'text':'x','evidence_ids':['fake']}], 'catalysts':[{'text':'x','evidence_ids':['fake']}], 'decision_effect':[{'text':'Sell','evidence_ids':['fake']}], 'limitations':[]})))
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(macro_news,'collect',return_value={'company':{},'analysis_date':'2020-01-01','evidence':{},'gaps':[]}):
            text=macro_news.build(tmp,{},'2020-01-01','Hold','equity',model_client=fake)
            self.assertIn('existing decision is unchanged',text)
            self.assertNotIn('Sell',text)
            self.assertIn('ValueError',Path(tmp,'macro_news_evidence.json').read_text(encoding='utf-8'))

    def test_valid_model_references_are_linked_and_saved(self):
        data={'company':{},'analysis_date':'2020-01-01','evidence':{'macro_DGS10':{'kind':'macro','title':'Yield','date':'2019-12-31','value':2.0,'unit':'percent per year','url':'https://example.org/yield'}},'gaps':[]}
        finding={'text':'A possible financing pressure. Judgment.','evidence_ids':['macro_DGS10']}
        fake=SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw:SimpleNamespace(parsed={'macro':[finding],'developments':[finding],'industry':[finding],'cases':[finding],'catalysts':[finding],'decision_effect':[finding],'limitations':[]})))
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(macro_news,'collect',return_value=data):
            text=macro_news.build(tmp,{},'2020-01-01','Hold','equity',model_client=fake)
            self.assertIn('[macro_DGS10](https://example.org/yield)',text)
            self.assertIn('not independently verified',text)
            self.assertIn('model_assessment',json.loads(Path(tmp,'macro_news_evidence.json').read_text(encoding='utf-8')))

class NewsSearchTests(unittest.TestCase):
    def test_date_windows_and_categories_are_audited_and_undated_pages_rejected(self):
        from equity_desk import news_research
        today=date.today()
        class Response:
            url='https://example.org/article'
            content=(f'<meta property="article:published_time" content="{today}"><title>Example</title><p>' + ('Fictional company news about results and demand. ' * 10) + '</p>').encode()
            def raise_for_status(self): pass
        def rpc(session,headers,method,params,ident):
            return {} if method=='initialize' else {'content':[{'type':'text','text':f'URL: https://example.org/{ident}'}]}
        with mock.patch.object(news_research,'_rpc',side_effect=rpc):
            evidence,audit,gaps=news_research.search({'name':'Fictional Inc'},'Manufacturing',today,get=lambda *a,**k:Response())
        self.assertEqual(len(audit),6)
        self.assertEqual({x['category'] for x in audit},{'company','industry','macro'})
        self.assertEqual({x['window'] for x in evidence.values()},{'recent'})
        self.assertTrue(any('older' in x for x in gaps))
        self.assertTrue(all(x['date']==str(today) for x in evidence.values()))

    def test_historical_search_never_uses_current_article_versions(self):
        from equity_desk import news_research
        evidence,audit,gaps=news_research.search({'name':'Fictional Inc'},'Manufacturing','2020-01-01')
        self.assertEqual(evidence,{})
        self.assertEqual(audit,[])
        self.assertIn('Historical independent news unavailable',gaps[0])
