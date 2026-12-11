import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import requests

from equity_desk.five_year import build
from equity_desk.five_year_note import missing_line, render_markdown, unmatched_numbers, write_note
from equity_research_data_desk import CONCEPTS
from investor_briefs import generate_investor_brief, with_equity_opening
from tests.test_at_a_glance import REPORT
from tests.test_five_year import facts

SETTINGS = {'PURDUE_API_KEY': 'test-key'}
GOOD = ('Revenue rose from 1,000.0 million in FY ended 2022-01-29 to 1,200.0 million in FY ended 2026-01-31. '
        'Operating margin fell to 4.96% in 2023 and recovered to 10.00%. Free cash flow was 115.0 million in the latest year.')


class FakeModel:
    """Returns the given answers in order; an Exception item is raised instead."""

    def __init__(self, *answers):
        self.answers, self.calls = list(answers), []

    def __call__(self, url, headers, json, timeout):
        self.calls.append(json['messages'])
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer

        class Response:
            def raise_for_status(self):
                return None

            def json(self):
                return {'choices': [{'message': {'content': answer}}]}
        return Response()


class FiveYearNoteTest(unittest.TestCase):
    def setUp(self):
        self.data = build(facts(), '2026-01-31', CONCEPTS, '2026-12-08')

    def test_number_check(self):
        self.assertEqual(unmatched_numbers(GOOD, self.data), [])
        self.assertEqual(unmatched_numbers('Revenue was about 1.2 billion over five years, or 5 years.', self.data), [])
        self.assertEqual(unmatched_numbers('Revenue fell 4.96% after a 10% gain.', self.data), [])
        self.assertEqual(unmatched_numbers('Revenue was 1,234.5 million.', self.data), ['1,234.5 million'])
        self.assertEqual(unmatched_numbers('Growth was 24.8% from FY2019.', self.data), ['FY2019', '24.8%'])
        self.assertEqual(unmatched_numbers('In FY ended 2020-01-31 it grew.', self.data), ['2020-01-31'])

    def test_missing_data_line_is_written_by_code(self):
        line = missing_line(self.data)
        self.assertTrue(line.startswith('Missing data: capital spending for FY ended 2022-01-29; free cash flow for FY ended 2022-01-29'))

    def test_good_note_is_kept_with_label_and_missing_line(self):
        model = FakeModel(GOOD)
        with TemporaryDirectory() as tmp:
            result = write_note(self.data, SETTINGS, Path(tmp), post=model)
            log = json.loads((Path(tmp) / 'five_year_note.json').read_text(encoding='utf-8'))
        self.assertEqual((result['status'], result['removed'], len(model.calls)), ('checked', 0, 1))
        self.assertEqual(len(log['attempts']), 1)
        text = render_markdown(result)
        self.assertIn(GOOD, text)
        self.assertIn('Code checked every number', text)
        self.assertTrue(text.rstrip().endswith('(not reported in the SEC data, so not used).'))
        self.assertTrue(text.endswith('\n\n'))  # the next paragraph (the table text) stays separate

    def test_wrong_number_gets_one_retry(self):
        model = FakeModel(GOOD.replace('115.0', '999.9'), GOOD)
        result = write_note(self.data, SETTINGS, post=model)
        self.assertEqual((result['status'], result['removed'], len(model.calls)), ('checked', 0, 2))
        self.assertIn('999.9 million', model.calls[1][-1]['content'])

    def test_after_retry_only_wrong_sentences_are_removed(self):
        bad = GOOD.replace('115.0', '999.9') + ' Investors should Buy the shares.'
        result = write_note(self.data, SETTINGS, post=FakeModel(bad, bad))
        self.assertEqual((result['status'], result['removed']), ('checked', 2))
        self.assertNotIn('999.9', result['text'])
        self.assertNotIn('Buy', result['text'])
        self.assertIn('Operating margin fell to 4.96%', result['text'])
        self.assertIn('2 sentences were removed', render_markdown(result))

    def test_model_failure_still_shows_the_missing_line(self):
        result = write_note(self.data, SETTINGS, post=FakeModel(requests.Timeout(), requests.Timeout()))
        self.assertEqual(result['status'], 'unavailable')
        text = render_markdown(result)
        self.assertIn('Unavailable: the AI service did not answer in time', text)
        self.assertIn('Missing data:', text)
        self.assertEqual(write_note(self.data, {}, post=FakeModel())['reason'], 'PURDUE_API_KEY is missing in .env')

    def test_brief_shows_the_note_before_the_table(self):
        report = with_equity_opening('Filings read: saved\n\n# Verified agent-team report\n\n' + REPORT)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'final_report.md').write_text(report, encoding='utf-8')
            (folder / 'five_year.json').write_text(json.dumps(self.data), encoding='utf-8')
            write_note(self.data, SETTINGS, folder, post=FakeModel(GOOD))
            brief = generate_investor_brief(folder / 'final_report.md', kind='one-desk', data_dirs=[folder]).read_text(encoding='utf-8')
        self.assertLess(brief.index('What the five years show'), brief.index('FY ended 2026-01-31</th>'))
        self.assertIn('Free cash flow was 115.0 million in the latest year.', brief)


if __name__ == '__main__':
    unittest.main()
