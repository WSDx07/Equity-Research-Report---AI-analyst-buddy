import json
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import desk_ui


class DeskUiTest(unittest.TestCase):
    def test_saved_worksheet_is_paired_with_its_own_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs = Path(tmp).resolve()
            run = runs / 'sample_run'
            team = run / 'team'
            team.mkdir(parents=True)
            report = run / 'final_report.md'
            report.write_text('# Report\n\n## Worksheet view\n\n# Current worksheet\n', encoding='utf-8')
            worksheet = team / 'worksheet-20260102.md'
            worksheet.write_text('# Current worksheet', encoding='utf-8')
            (run / 'run.json').write_text(json.dumps({'worksheet': str(worksheet)}), encoding='utf-8')
            with patch.object(desk_ui, 'RUNS', runs):
                self.assertEqual(desk_ui.saved_worksheets()[0]['id'], 'sample_run')
                result = desk_ui.saved_worksheet('sample_run')
                self.assertIn('Current worksheet', result['worksheet_html'])
                self.assertIn('Report', result['report_html'])
                self.assertNotIn('<script>', result['report_html'])
                with self.assertRaises(ValueError):
                    desk_ui.saved_worksheet('../sample_run')
                server = desk_ui.ThreadingHTTPServer(('127.0.0.1', 0), desk_ui.Handler)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    base = f'http://127.0.0.1:{server.server_port}'
                    listing = json.loads(urlopen(base + '/api/saved-worksheets', timeout=5).read())
                    pair = json.loads(urlopen(base + '/api/saved-worksheets/sample_run', timeout=5).read())
                    self.assertEqual(listing['runs'][0]['id'], 'sample_run')
                    self.assertIn('Current worksheet', pair['worksheet_html'])
                finally:
                    server.shutdown()
                    server.server_close()
                    thread.join()

    def test_spinoff_start_date_validation(self):
        self.assertEqual(desk_ui.validate_spinoff({'start_date':'2025-01-02'}),'2025-01-02')
        for item in ('not a date','2025-02-30','9999-01-01','2025-01-02;bad'):
            with self.assertRaises(ValueError): desk_ui.validate_spinoff({'start_date':item})

    def test_spinoff_prefers_lseg_python_when_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs=Path(tmp).resolve(); python=runs/'python.exe'; python.touch()
            report=runs/'spinoff-screen-test.md'; report.write_text('screens, not recommendations\n',encoding='utf-8')
            class Process:
                stdout=iter([f'Screen report: {report}\n'])
                def wait(self): return 0
            desk_ui.jobs['spinoff-python']={'status':'running','events':[]}
            with patch.object(desk_ui,'SPINOFF_RUNS',runs), patch.object(desk_ui,'LSEG_PYTHON',python), patch.object(desk_ui.subprocess,'Popen',return_value=Process()) as popen:
                desk_ui.execute_spinoff('spinoff-python','2025-01-01')
            desk_ui.jobs.pop('spinoff-python')
            self.assertEqual(popen.call_args.args[0][0],str(python))

    def test_spinoff_page_only_displays_saved_report_inside_run_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs=Path(tmp).resolve()
            report=runs/'spinoff-screen-2025.md'
            report.write_text('Run date: 2025-01-01 | Price date: unavailable | Index date: unavailable\n\nscreens, not recommendations\n',encoding='utf-8')
            class Process:
                stdout=iter([f'Screen report: {report}\n'])
                def wait(self): return 0
            desk_ui.jobs['spinoff-test']={'status':'running','events':[]}
            with patch.object(desk_ui,'SPINOFF_RUNS',runs), patch.object(desk_ui.subprocess,'Popen',return_value=Process()) as popen:
                desk_ui.execute_spinoff('spinoff-test','2025-01-01')
            result=desk_ui.jobs.pop('spinoff-test')
            self.assertEqual(result['status'],'complete')
            self.assertIn('screens, not recommendations',result['report_html'])
            self.assertIn('2025-01-01',popen.call_args.args[0])

    def test_screen_job_uses_joined_desk_and_rejects_cross_origin(self):
        server=desk_ui.ThreadingHTTPServer(('127.0.0.1',0),desk_ui.Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        url=f'http://127.0.0.1:{server.server_port}'
        called=threading.Event()
        received=[]
        def fake_execute(job_id,ticker,peers,price):
            received.append((ticker,peers,price))
            with desk_ui.lock: desk_ui.jobs[job_id].update(status='complete',events=[ticker],report_html='done',report_path='saved')
            called.set()
        try:
            with patch.object(desk_ui,'execute',fake_execute):
                req=Request(url+'/api/jobs',data=json.dumps({'ticker':'screen'}).encode(),headers={'Content-Type':'application/json','Origin':url})
                job_id=json.loads(urlopen(req,timeout=5).read())['job_id']
                self.assertTrue(called.wait(5))
                result=json.loads(urlopen(url+'/api/jobs/'+job_id,timeout=5).read())
                self.assertEqual(result['events'],['SCREEN'])
                self.assertEqual(received,[('SCREEN',[],None)])
                desk_ui.jobs.pop(job_id)
            req=Request(url+'/api/jobs',data=json.dumps({'ticker':'screen'}).encode(),headers={'Content-Type':'application/json','Origin':'http://evil.invalid'})
            with self.assertRaises(HTTPError) as err: urlopen(req,timeout=5)
            self.assertEqual(err.exception.code,403)
        finally:
            server.shutdown(); server.server_close(); thread.join()

    def test_validation_and_argument_safety(self):
        self.assertEqual(desk_ui.validate({"ticker":"abc", "peers":"def, ghi", "price":"12.50"}), ("ABC", ["DEF", "GHI"], "12.50", "equity"))
        for payload in ({"ticker":"ABC;whoami"}, {"ticker":"ABC", "price":"-1"}, {"ticker":"ABC", "peers":"DEF;X"}):
            with self.assertRaises(ValueError):
                desk_ui.validate(payload)

    def test_execute_displays_only_a_real_verified_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs = Path(tmp).resolve()
            report = runs / "run" / "final_report.md"
            report.parent.mkdir()
            report.write_text("Filings read: source\n\n| Number | Mark |\n|---|---|\n| 1 | correct |\n\n<script>alert(1)</script>\n", encoding="utf-8")
            class Process:
                stdout = iter(["Step 1 started\n", "Research Analyst\n", f"Final report: {report}\n"])
                def wait(self): return 0
            desk_ui.jobs["test"] = {"status":"running", "events":[]}
            with patch.object(desk_ui, "RUNS", runs), patch.object(desk_ui.subprocess, "Popen", return_value=Process()) as popen:
                desk_ui.execute("test", "ABC", ["DEF"], "10")
            job = desk_ui.jobs.pop("test")
            self.assertEqual(job["status"], "complete")
            self.assertEqual(job["events"], ["Step 1 started", "Research Analyst"])
            self.assertIn("<table>", job["report_html"])
            self.assertNotIn("<script>", job["report_html"])
            self.assertEqual(popen.call_args.args[0][-1], "ABC")
            self.assertEqual(popen.call_args.args[0][-2], str(desk_ui.ROOT / "one_desk.py"))

    def test_credit_and_combined_modes_run_correct_workflow(self):
        self.assertEqual(desk_ui.validate({'ticker':'ABC','mode':'credit'})[-1], 'credit')
        self.assertEqual(desk_ui.validate({'ticker':'ABC','mode':'equity_credit'})[-1], 'equity_credit')
        with self.assertRaises(ValueError):
            desk_ui.validate({'ticker':'screen','mode':'credit'})
        with tempfile.TemporaryDirectory() as tmp:
            runs=Path(tmp).resolve()
            credit=runs/'CREDIT_ABC_2026-01-01_00-00-00'/'credit_report.md'
            credit.parent.mkdir(); credit.write_text('# Credit\n\n[Evidence](facts.json)',encoding='utf-8')
            (credit.parent/'facts.json').write_text('{"ok": true}',encoding='utf-8')
            final=runs/'ABC_2026-01-01_00-00-00'/'final_report.md'
            final.parent.mkdir(); final.write_text('# Combined',encoding='utf-8')
            for mode, report, label in [('credit',credit,'Credit report:'),('equity_credit',final,'Final report:')]:
                class Process:
                    stdout=iter([f'{label} {report}\n'])
                    def wait(self): return 0
                desk_ui.jobs[mode]={'status':'running','events':[]}
                with patch.object(desk_ui,'RUNS',runs), patch.object(desk_ui.subprocess,'Popen',return_value=Process()) as popen:
                    desk_ui.execute(mode,'ABC',[],None,mode)
                result=desk_ui.jobs.pop(mode)
                self.assertEqual(result['status'],'complete')
                command=popen.call_args.args[0]
                self.assertEqual(Path(command[2]).name,'credit_desk.py' if mode=='credit' else 'one_desk.py')
                self.assertEqual('--include-credit' in command,mode=='equity_credit')
                if mode=='credit': self.assertIn('/api/run-files/CREDIT_ABC_2026-01-01_00-00-00/facts.json',result['report_html'])

    def test_saved_credit_reports_and_evidence_endpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            runs=Path(tmp).resolve(); run=runs/'CREDIT_ABC_2026-01-01_00-00-00'; run.mkdir()
            (run/'credit_report.md').write_text('# Credit report\n\n[Evidence](facts.json)',encoding='utf-8')
            (run/'facts.json').write_text('{"ok": true}',encoding='utf-8')
            with patch.object(desk_ui,'RUNS',runs):
                self.assertEqual(desk_ui.saved_credit_reports(),[{'id':run.name}])
                self.assertIn('/api/run-files/',desk_ui.saved_credit_report(run.name)['report_html'])
                with self.assertRaises(ValueError): desk_ui.saved_credit_report('../outside')
                server=desk_ui.ThreadingHTTPServer(('127.0.0.1',0),desk_ui.Handler)
                thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
                try:
                    base=f'http://127.0.0.1:{server.server_port}'
                    saved=json.loads(urlopen(base+'/api/saved-credit-reports',timeout=5).read())
                    self.assertEqual(saved['runs'][0]['id'],run.name)
                    self.assertEqual(json.loads(urlopen(base+'/api/run-files/'+run.name+'/facts.json',timeout=5).read()),{'ok':True})
                    with self.assertRaises(HTTPError): urlopen(base+'/api/run-files/'+run.name+'/%2e%2e/outside',timeout=5)
                finally:
                    server.shutdown(); server.server_close(); thread.join()

    def test_failed_run_does_not_display_old_report(self):
        class Process:
            stdout = iter(["Error executing listener: failed\n"])
            def wait(self): return 0
        desk_ui.jobs["test"] = {"status":"running", "events":[]}
        with patch.object(desk_ui.subprocess, "Popen", return_value=Process()):
            desk_ui.execute("test", "ABC", [], None)
        job = desk_ui.jobs.pop("test")
        self.assertEqual(job["status"], "error")
        self.assertNotIn("report_html", job)

    def test_http_page_validation_and_same_origin(self):
        server = desk_ui.ThreadingHTTPServer(("127.0.0.1", 0), desk_ui.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}"
        try:
            self.assertIn(b"Equity &amp; Credit Research Desk", urlopen(url, timeout=5).read())
            request = Request(url + "/api/jobs", data=json.dumps({"ticker":"ABC;bad"}).encode(), headers={"Content-Type":"application/json", "Origin":url})
            with self.assertRaises(HTTPError) as error:
                urlopen(request, timeout=5)
            self.assertEqual(error.exception.code, 400)
            request = Request(url + "/api/jobs", data=b'{}', headers={"Content-Type":"application/json", "Origin":"http://example.invalid"})
            with self.assertRaises(HTTPError) as error:
                urlopen(request, timeout=5)
            self.assertEqual(error.exception.code, 403)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_http_valid_run_returns_progress_and_report(self):
        server = desk_ui.ThreadingHTTPServer(("127.0.0.1", 0), desk_ui.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}"
        finished = threading.Event()
        def fake_execute(job_id, ticker, peers, price):
            with desk_ui.lock:
                desk_ui.jobs[job_id].update(status="complete", events=["Step 1 started", "Verifier"], report_html="<p>Filings: test</p>", report_path="saved")
            finished.set()
        try:
            with patch.object(desk_ui, "execute", fake_execute):
                request = Request(url + "/api/jobs", data=json.dumps({"ticker":"ABC"}).encode(), headers={"Content-Type":"application/json", "Origin":url})
                job_id = json.loads(urlopen(request, timeout=5).read())["job_id"]
                self.assertTrue(finished.wait(5))
                result = json.loads(urlopen(url + "/api/jobs/" + job_id, timeout=5).read())
            self.assertEqual(result["status"], "complete")
            self.assertEqual(result["events"][-1], "Verifier")
            self.assertIn("Filings", result["report_html"])
            desk_ui.jobs.pop(job_id)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
