import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

from tools.audit import audit, prepare

ROOT = Path(__file__).resolve().parent


class FullReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.target = self.home/'target'
        self.target.mkdir()

    def test_isolated_blind_replay(self):
        replay = runpy.run_path(str(ROOT/'experiments/005/replay.py'))
        dest = replay['prepare'](self.home/'blind')
        self.assertEqual({p.name for p in dest.iterdir()}, {'target','audit.md','output'})
        self.assertFalse(list((dest/'output').iterdir()))
        report = audit(dest/'target')
        self.assertEqual(report['counts']['item'], 9)
        self.assertEqual({r['target'] for r in report['references']},
                         {'eng/Silver.Notebook','sales/Revenue.SemanticModel'})
        self.assertEqual(report['gaps'], [])
        self.assertNotIn('11111111', json.dumps(report))
        with self.assertRaises(FileExistsError):
            replay['prepare'](dest)

    def test_ambiguous_references_omit_ids(self):
        for name in ['A.Notebook','B.Notebook']:
            folder = self.target/name
            folder.mkdir()
            (folder/'.platform').write_text('{"config":{"logicalId":"hidden"}}')
        (self.target/'pipeline-content.json').write_text(json.dumps({'activities':[
            {'type':'TridentNotebook','typeProperties':{'notebookId':'HIDDEN'}}]}))
        (self.target/'definition.pbir').write_text('{"datasetReference":{"byPath":{"path":"../outside"}}}')
        report = audit(self.target)
        self.assertEqual(report['references'], [])
        self.assertEqual(len(report['gaps']), 2)
        self.assertNotIn('hidden', json.dumps(report).lower())

    def test_prepare_is_read_only_and_rejects_overwrite(self):
        (self.target/'unknown.py').write_text('raise RuntimeError("never execute me")')
        out = self.home/'private review'
        command = [sys.executable,'-I','-B',str(ROOT/'tools/audit.py'),str(self.target),'--prepare',str(out)]
        prompt = subprocess.check_output(command, text=True)
        self.assertIn('backlog.md', prompt)
        self.assertIn('report.md', prompt)
        self.assertEqual({p.name for p in out.iterdir()}, {'inventory.json','instructions.md'})
        self.assertEqual(len(list(self.target.iterdir())), 1)
        with self.assertRaises(FileExistsError):
            prepare(self.target, out)
        for bad in [self.target/'bad', ROOT/'bad']:
            with self.assertRaises(ValueError):
                prepare(self.target, bad)
