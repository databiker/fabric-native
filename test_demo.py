import json
import shutil
import tempfile
import unittest
from pathlib import Path

from demo import ROOT, run
from silver.shared.runtime import sources


class TestSilver(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for sub in ('fixtures','fabric','silver','work-orders'):
            shutil.copytree(ROOT/sub, self.root/sub)
        shutil.copy(ROOT/'demo.py', self.root)
        self.entries = json.loads((self.root/'fabric/Bronze.Lakehouse/shortcuts.metadata.json').read_text())

    def test_replay_and_values(self):
        a, b = run(self.root), run(self.root)
        self.assertNotEqual(a, b)
        self.assertEqual((a/'1-customer.csv').read_text().splitlines()[1:], ['C1,Mira Chen','C2,Sol Reyes'])
        self.assertEqual((a/'1-subscription.csv').read_text().splitlines()[1:],
                         ['S1,C1,PRO','S2,C1,STARTER','S3,C2,PRO'])
        for name in ('customer','subscription'):
            self.assertEqual((a/f'1-{name}.csv').read_bytes(), (a/f'2-{name}.csv').read_bytes())

    def reject(self, file, row, reason):
        with (self.root/'fixtures'/file).open('a') as f:
            f.write(row+'\n')
        with self.assertRaisesRegex(ValueError, reason):
            run(self.root)
        folder = next((self.root/'runs').iterdir())
        self.assertEqual(json.loads((folder/'manifest.json').read_text())['status'], 'failed')
        self.assertFalse(list(folder.glob('*.csv')))

    def test_orphan(self):
        self.reject('subscriptions.csv','S4,C9,pro','orphan')

    def test_duplicate(self):
        self.reject('subscriptions.csv','S1,C2,starter','keys')

    def test_tied_version(self):
        self.reject('customers.csv','C1,Ambiguous,2026-01-03,3','ambiguous')

    def test_missing_name(self):
        self.reject('customers.csv','C3, ,2026-01-03,5','name')

    def test_exported_target_type(self):
        self.entries[0]['target']['type'] = 'OneLake'
        self.assertEqual(sources(self.entries), ['customers', 'subscriptions'])
        self.entries[0]['target']['type'] = 'AmazonS3'
        with self.assertRaises(ValueError):
            sources(self.entries)

    def test_shortcut_removal(self):
        with self.assertRaises(ValueError):
            sources(self.entries[:1])

    def test_duplicate_shortcut(self):
        with self.assertRaises(ValueError):
            sources(self.entries + self.entries)

    def test_path(self):
        self.entries[0]['target']['oneLake']['path'] = 'Tables/other'
        with self.assertRaises(ValueError):
            sources(self.entries)
