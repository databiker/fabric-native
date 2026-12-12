import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.shortcut_diff import compare


class ShortcutDiffTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.base = Path(__file__).parent / 'fabric/Bronze.Lakehouse/shortcuts.metadata.json'
        self.entries = json.loads(self.base.read_text())
        self.new = self.root / 'proposed.json'

    def run_diff(self, entries, status):
        self.new.write_text(json.dumps(entries))
        script = Path(__file__).parent / 'tools/shortcut_diff.py'
        result = subprocess.run([sys.executable, '-I', '-B', str(script), str(self.base),
                                 str(self.new)], capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertNotIn('11111111', result.stdout)
        self.assertNotIn('private-source', result.stdout)
        return [row['change'] for row in json.loads(result.stdout)['changes']]

    def test_order_and_addition(self):
        self.assertEqual(self.run_diff(self.entries[::-1], 0), [])
        self.assertEqual(self.run_diff(self.entries + [dict(self.entries[0], path='Tables/dbo')], 0), ['added'])

    def test_same_count_can_hide_removal(self):
        self.entries[0]['name'] = 'new_customers'
        self.assertCountEqual(self.run_diff(self.entries, 1), ['removed', 'added'])

    def test_retarget_and_deletion(self):
        self.entries[0]['target'] = {'adlsGen2': {'location': 'private-source'}}
        self.assertCountEqual(self.run_diff(self.entries[:1], 1), ['target definition changed', 'removed'])
        self.assertEqual(self.run_diff([], 1), ['removed', 'removed'])

    def test_changed_metadata(self):
        self.entries[1]['description'] = 'new'
        self.assertEqual(self.run_diff(self.entries, 1), ['metadata changed'])

    def test_ambiguous_input(self):
        for data in ('{', '{}', '[{"a":1,"a":2}]', json.dumps(self.entries * 2),
                     '[{"name":"x","path":"Files","target":{}}]'):
            self.new.write_text(data)
            with self.assertRaises(ValueError):
                compare(self.base, self.new)
