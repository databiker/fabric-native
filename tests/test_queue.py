from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = runpy.run_path(str(ROOT / 'tools/queue_preview.py'))['preview']
TEMPLATE = (ROOT / '.github/ISSUE_TEMPLATE/investigation.md').read_text(encoding='utf8')


def issue(number, stage='Later', after='none', **extra):
    body = TEMPLATE.replace('Stage: Later', 'Stage: ' + stage).replace('After: none', 'After: ' + after)
    return dict({'number': number, 'title': '[Investigation] Check', 'state': 'open',
                 'body': body, 'assignees': [], 'comments': []}, **extra)


class QueueTests(unittest.TestCase):
    def test_parked_and_assigned(self):
        rows = [issue(1), issue(2, 'Ready', assignees=['a']), issue(3, 'Active'),
                issue(4, 'Ready'), issue(5, 'Ready'), issue(6, 'Ready', pull_request={})]
        result = PREVIEW(rows)
        self.assertEqual(result['candidates'], [4])
        self.assertEqual(result['more'], 1)
        self.assertEqual(set(result['held']), {'1', '2', '3'})

    def test_closed_alone_is_insufficient(self):
        rows = [issue(1, 'Ready', state='closed'), issue(2, 'Ready', '#1')]
        self.assertFalse(PREVIEW(rows)['candidates'])
        rows[0] = issue(1, 'Answered', state='closed')
        self.assertEqual(PREVIEW(rows)['candidates'], [2])

    def test_ambiguous_missing_and_cyclic(self):
        rows = [issue(1, 'Ready', '#2'), issue(2, 'Ready', '#1'),
                issue(3, 'Ready', '#99'), issue(4, 'Ready', '??'),
                issue(5, body=TEMPLATE + '\nStage: Ready')]
        self.assertFalse(PREVIEW(rows)['candidates'])

    def test_answer_pauses_without_closing_or_unlocking(self):
        rows = [issue(1, 'Ready', comments=[{'body': '**Answer** — evidence'}]),
                issue(2, 'Ready', '#1'),
                issue(3, 'Ready', comments=[{'body': '**Observation** — open question'}])]
        result = PREVIEW(rows)
        self.assertEqual(result['candidates'], [3])
        self.assertEqual(result['held']['1'], 'reconcile possible answer')
        self.assertIn('2', result['held'])

    def test_missing_history_stays_unknown(self):
        item = issue(1, 'Ready')
        del item['comments']
        self.assertFalse(PREVIEW([item])['candidates'])
        self.assertFalse(PREVIEW([issue(1, 'Ready', comments=1)])['candidates'])
        self.assertEqual(PREVIEW([issue(1, 'Ready', comments=0)])['candidates'], [1])

    def test_request_for_an_answer_is_not_a_result(self):
        question = {'body': 'Answer this question before proceeding.'}
        self.assertEqual(PREVIEW([issue(1, 'Ready', comments=[question])])['candidates'], [1])
        for text in ('## Answer', 'Answer: supported', '**Answer** — needs more evidence'):
            self.assertFalse(PREVIEW([issue(1, 'Ready', comments=[{'body': text}])])['candidates'])
