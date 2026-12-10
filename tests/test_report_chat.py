import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from equity_desk.report_chat import answer_report, resolve_report


class ReportChatTests(unittest.TestCase):
    def test_answer_uses_selected_report_and_keeps_only_real_citations(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            runs = root / 'runs'
            run = runs / 'run1'
            run.mkdir(parents=True)
            (run / 'final_report.md').write_text('# Example\n## Investment Recommendation\nHold because sales fell.', encoding='utf-8')
            (root / '.env').write_text('PURDUE_API_KEY=example\nPURDUE_MODEL=test\n', encoding='utf-8')
            class Response:
                def raise_for_status(self): pass
                def json(self): return {'choices': [{'message': {'content': 'The report says Hold [S1]. Other claim [S999].'}}]}
            calls = []
            def post(url, **kwargs):
                calls.append(kwargs['json'])
                return Response()
            result = answer_report(runs, root, 'run1/final_report.md', 'Why hold?', post=post)
            self.assertIn('Hold because sales fell', json.dumps(calls))
            self.assertIn('[source unavailable]', result['answer'])
            self.assertEqual(result['sources'][0]['heading'], 'Investment Recommendation')

    def test_blocks_paths_outside_run_and_other_file_types(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'run').mkdir()
            (root / 'secret.txt').write_text('secret', encoding='utf-8')
            for path in ('../secret.txt', 'run/../../secret.txt', 'run/secret.txt', 'C:\\secret.txt'):
                with self.assertRaises(ValueError):
                    resolve_report(root, path)


if __name__ == '__main__':
    unittest.main()
