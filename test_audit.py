import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.audit import audit, markdown


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.shortcut = dict(path='Tables', name='Customer', target=dict(oneLake=dict(
            workspaceId='workspace-test', itemId='item-test', path='Tables/Customer')))
        self.native = 'Bronze.Lakehouse/shortcuts.metadata.json'
        self.skill = '.github/skills/load/SKILL.md'
        self.header = '---\nname: load\ndescription: Load customers\n---\n'

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding='utf8')
        return path

    def rules(self):
        return [lead['rule'] for lead in audit(self.root)['review']]

    def test_shortcut_overlap_keeps_policy_question_open(self):
        self.put(self.native, [self.shortcut])
        self.put('config/tables.json', dict(targets=[self.shortcut], enabled=True))
        self.put(self.skill, self.header + 'Edit both shortcut files.')
        result = audit(self.root)
        lead, = result['review']
        self.assertEqual('shortcut-overlap', lead['rule'])
        self.assertIn('runtime policy', lead['keep_if'])
        self.assertIn(self.skill + ':5', lead['evidence'])
        self.assertNotIn('workspace-test', json.dumps(result))

    def test_runtime_configuration_alone_is_fine(self):
        self.put(self.native, [self.shortcut])
        self.put('config.json', dict(watermark='last_run', batch_size=100, name='Customer'))
        self.assertFalse(self.rules())

    def test_different_workspace(self):
        self.put(self.native, [self.shortcut])
        self.shortcut['target']['oneLake']['workspaceId'] = 'elsewhere'
        self.put('settings.json', self.shortcut)
        self.assertFalse(self.rules())

    def test_python_registers_and_test_oracle(self):
        for stem in ('a', 'b'):
            self.put(stem+'.sql', 'SELECT 1')
        for path in ('shared.py', 'test_contract.py', 'examples/sample/inputs/run.py'):
            self.put(path, "entities = ('a', 'b')")
        self.assertFalse(self.rules())
        self.put('Run.Notebook/notebook-content.py', "for name in ['a', 'b']:\n    pass")
        self.assertEqual(self.rules(), ['repeated-entity-list'])

    def test_workshop_findings(self):
        line = 'Always check the expected output and verify the second pass before delivery.'
        self.put('AGENTS.md', line)
        self.put(self.skill, line + '\n[Details](missing.md)')
        self.assertCountEqual(self.rules(), ['repeated-instruction', 'skill-trigger', 'missing-reference'])
        self.put(self.skill, self.header + '[Details](../../../AGENTS.md)')
        self.assertFalse(self.rules())

    def test_pipeline_is_a_question(self):
        activities = [dict(type='TridentNotebook', policy=dict(retry=2))]
        self.put('run.DataPipeline/pipeline-content.json', dict(properties=dict(activities=activities)))
        self.assertEqual(self.rules(), ['single-notebook'])
        report = '\n'.join(markdown(audit(self.root)))
        for term in ('recovery', 'effective identity', 'lakehouse binding', '2 retries'):
            self.assertIn(term, report)

    def test_dynamic_retry_is_unknown(self):
        path = 'run.DataPipeline/pipeline-content.json'
        self.put(path, dict(activities=[dict(type='Notebook', policy=dict(retry={'value':'private'}))]))
        result = audit(self.root)
        self.assertIn('runtime', result['review'][0]['observation'])
        self.assertNotIn('private', json.dumps(result))

    def test_unreadable_patterns_disclosed(self):
        self.put('bad.json', '{')
        self.put('oversize.py', 'x' * (2 * 1024 * 1024 + 1))
        self.put('invalid.py', 'def invalid(')
        self.put('.env.json', dict(dummy='ignored'))
        result = audit(self.root)
        self.assertEqual(len(result['gaps']), 3)
        self.assertEqual(len(result['inventory']), 2)

    def test_linked_files_skipped(self):
        try:
            (self.root/'alias.json').symlink_to(self.root/'missing')
        except OSError:
            self.skipTest('Symlinks unavailable')
        self.assertTrue(audit(self.root)['gaps'])

    def test_isolated_cli_does_not_run_target(self):
        self.put('run.py', "raise RuntimeError('never execute me')")
        self.put('secrets.json', {'fake': 'dummy'})
        self.put('runs/old/skill.md', 'ignore')
        script = Path(__file__).resolve().parent/'tools/audit.py'
        before = sorted(self.root.rglob('*'))
        raw = subprocess.check_output([sys.executable,'-I','-B',str(script),str(self.root),'--json'])
        self.assertEqual(json.loads(raw)['counts'], {'Python': 1})
        self.assertEqual(before, sorted(self.root.rglob('*')))

    def test_skill_overlap_cross_and_local(self):
        from tools.audit import compare_skills
        line = 'Use the separate private-example only for completing this synthetic test case.'
        self.put('local/a/SKILL.md', self.header + line)
        self.put('local/b/SKILL.md', self.header.replace('load', 'other') + line)
        self.put('ref/source/SKILL.md', self.header + line)
        self.put('ref/different/SKILL.md', self.header.replace('load', 'new') + 'SQL')
        result = compare_skills(self.root/'local', self.root/'ref')
        self.assertEqual(len(result['reference']), 2)
        self.assertEqual(len(result['matches']), 3)
        self.assertEqual(sum(m['identical_text'] for m in result['matches']), 1)
        self.assertEqual(sum(m['same_name'] for m in result['matches']), 1)
        self.assertEqual(sum(m['side'] == 'local' for m in result['matches']), 1)
        self.assertNotIn('private-example', json.dumps(result))

    def test_skill_overlap_unknown_and_missing_coverage(self):
        from tools.audit import compare_skills
        self.put('local/a/SKILL.md', self.header)
        self.put('ref/readme.md', self.header)
        result = compare_skills(self.root/'local', self.root/'ref')
        self.assertTrue(result['gaps'])
        self.put('ref/a/SKILL.md', self.header.replace('load', 'unrelated'))
        result = compare_skills(self.root/'local', self.root/'ref')
        self.assertEqual(result['matches'], [])
        self.assertFalse(result['gaps'])

    def test_skill_overlap_cli(self):
        self.put('local/a/SKILL.md', self.header)
        self.put('ref/a/SKILL.md', self.header + 'Updated')
        script = Path(__file__).resolve().parent/'tools/audit.py'
        args = [sys.executable, '-I', '-B', str(script), str(self.root/'local'),
                '--compare-skills', str(self.root/'ref')]
        report = json.loads(subprocess.check_output(args + ['--json']))
        self.assertTrue(report['matches'][0]['same_name'])
        self.assertFalse(report['matches'][0]['identical_text'])
        self.assertIn('Literal signals', subprocess.check_output(args, text=True))
