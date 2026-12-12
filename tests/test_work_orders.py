"""Check the documented format and optionally a fresh Harbor review."""
import json
from pathlib import Path
import re
import unittest

SKILL = Path(__file__).resolve().parents[1] / '.github/skills/review-fabric'
GUIDE = (SKILL / 'references/ado-work-orders.md').read_text(encoding='utf8')
EXAMPLE = json.loads(GUIDE.split('```json')[1].split('```')[0])


def check_plan(plan):
    """Check the plan without requiring the reviewer to run any code."""
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    require(plan.keys() == EXAMPLE.keys() and plan['version'] == 1, 'format')
    require(plan['repository'] and plan['branch'] and
            re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}', plan['commit']), 'revision')
    require(isinstance(plan['items'], list), 'items')
    levels = ['Epic', 'Feature', 'User Story', 'Task']
    seen = {}
    for item in plan['items']:
        require(item.keys() == EXAMPLE['items'][0].keys(), 'fields')
        key = item['id']
        require(key and key not in seen, 'duplicate or missing ID')
        for field, value in item.items():
            if field == 'parent':
                continue
            if isinstance(EXAMPLE['items'][0][field], list):
                require(isinstance(value, list) and all(isinstance(s, str) and s.strip()
                                                        for s in value), field)
                require(value or field in ('dependsOn', 'humanDecisions'), field)
            else:
                require(isinstance(value, str) and value.strip(), field)
        parent = item['parent']
        kind = item['type']
        require(kind in levels, 'type')
        if parent is not None:
            require(parent in seen and levels.index(seen[parent]) + 1 == levels.index(kind),
                    'parent')
        require(item['priority'] in ('P0', 'P1', 'P2'), 'priority')
        require(item['effort'] in ('S', 'M', 'L', 'Unknown'), 'effort')
        require(all(dep in seen for dep in item['dependsOn']), 'dependency order')
        state = item['readiness']
        waiting = bool(item['dependsOn'] or item['humanDecisions'])
        if kind == 'Task':
            require(state in ('Ready', 'Blocked', 'Investigate'), 'readiness')
            require((state == 'Blocked') == waiting, 'blockers')
        else:
            require(state == 'Summary', 'group')
        seen[key] = kind


class WorkOrders(unittest.TestCase):
    def test_example_and_no_findings(self):
        check_plan(EXAMPLE)
        check_plan(dict(EXAMPLE, items=[]))

    def test_dependency_order_and_decisions(self):
        task = EXAMPLE['items'][0]
        next_task = dict(task, id='W2', dependsOn=['W1'], readiness='Blocked')
        check_plan(dict(EXAMPLE, items=[task, next_task]))
        for items in ([task, task], [next_task, task], [dict(task, dependsOn=['W1'])],
                      [task, dict(next_task, readiness='Ready')],
                      [dict(task, humanDecisions=['Owner must approve retention'])]):
            with self.assertRaises(ValueError):
                check_plan(dict(EXAMPLE, items=items))

    def test_grouping_and_investigation(self):
        story = dict(EXAMPLE['items'][0], type='User Story', readiness='Summary')
        task = dict(EXAMPLE['items'][0], id='W2', parent='W1', readiness='Investigate')
        check_plan(dict(EXAMPLE, items=[story, task]))
        for group in (dict(story, readiness='Ready'), dict(story, type='Epic')):
            with self.assertRaises(ValueError):
                check_plan(dict(EXAMPLE, items=[group, task]))

    def test_portable_references(self):
        entry = (SKILL / 'SKILL.md').read_text(encoding='utf8')
        links = re.findall(r'\((references/[^)]+)\)', entry)
        self.assertEqual({SKILL / link for link in links}, set(SKILL.glob('references/*.md')))
