import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'tools/inventory.py'
REPLAY = ROOT / 'evaluations/northwind-harbor/replay.py'


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.target = self.work / 'target'
        self.target.mkdir()

    def cli(self, *args, error=False):
        result = subprocess.run([sys.executable, '-I', '-B', CLI, self.target, *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2 if error else 0, result.stderr)
        return result.stdout

    def test_replay(self):
        trial = self.work / 'trial'
        subprocess.run([sys.executable, REPLAY, trial], check=True, capture_output=True)
        self.assertEqual({p.name for p in trial.iterdir()}, {'target', 'output', 'review-fabric'})
        skill = trial / 'review-fabric'
        self.assertTrue((skill / 'references/ado-work-orders.md').is_file())
        self.assertTrue((skill / 'SKILL.md').is_file())
        self.target = trial / 'target'
        data = json.loads(self.cli('--links'))
        self.assertEqual(sum(data['counts'].values()), 34)
        self.assertEqual(data['counts']['item'], 9)
        self.assertEqual([r[2] for r in data['rows']],
                         ['eng/Silver.Notebook', 'sales/Revenue.SemanticModel'])

    def test_private_output(self):
        out = self.work / 'review'
        prompt = self.cli('--prepare', out)
        for text in ('SKILL.md', 'current branch', 'report.md'):
            self.assertIn(text, prompt)
        self.assertNotIn('backlog', prompt)
        self.assertEqual(json.loads((out / 'summary.json').read_text()), json.loads(self.cli()))
        self.cli('--prepare', out, error=True)
        self.cli('--prepare', self.target / 'inside', error=True)
        self.assertFalse(list(self.target.iterdir()))

    def test_summary_and_pages(self):
        for n in range(12):
            folder = self.target / str(n)
            folder.mkdir()
            for i in range(60):
                (folder / f'{i:02}.tmdl').touch()
        summary = json.loads(self.cli())
        self.assertEqual(summary['counts'], {'TMDL': 720})
        self.assertEqual(len(summary['largest']), 8)
        args = ['--list', '--scope', '1', '--kind', 'tmdl']
        first = json.loads(self.cli(*args))
        self.assertEqual(first['next'], 20)
        last = json.loads(self.cli(*args, '--offset', '20', '--limit', '50'))
        self.assertEqual(len(last['rows']), 40)
        self.assertEqual(last['rows'][0][1], '1/20.tmdl')
        self.assertIsNone(last['next'])
        self.cli('--list', '--limit', '51', error=True)
        self.cli('--scope', '..', error=True)

    def test_untrusted_files(self):
        (self.target / 'sitecustomize.py').write_text('raise SystemExit(1)')
        (self.target / '.platform').write_text('private-invalid')
        (self.target / 'definition.pbir').write_text(
            '{"datasetReference":{"byPath":{"path":"../private"}}}')
        (self.target / '.env.json').touch()
        raw = self.cli('--links')
        self.assertNotIn('private', raw)
        data = json.loads(raw)
        self.assertNotIn('JSON', data['counts'])
        self.assertIsNone(data['rows'][0][2])
        self.assertEqual(data['gaps']['unreadable or unsupported definitions'], 1)

    def test_linked_folder(self):
        outside = self.work / 'other'
        outside.mkdir()
        (outside / 'outside.sql').touch()
        try:
            (self.target / 'redirect').symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest('Cannot create symlinks')
        self.assertEqual(json.loads(self.cli('--list'))['total'], 0)
        self.cli('--scope', 'redirect', error=True)
