"""Local static inventory and review prompts. Never import the target."""
import argparse
import ast
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

LIMIT = 2 * 1024 * 1024
IGNORE = {'.git', '.hg', '.svn', '.venv', 'venv', '__pycache__', 'node_modules',
          'dist', 'build', 'runs', 'coverage', '.terraform', '.cache', '.gitlab-cache'}
GUIDANCE = {'agents.md', 'copilot-instructions.md', 'claude.md', 'skill.md'}


def kind(path):
    name = path.name.lower()
    if name == '.platform':
        return 'item'
    if name == 'definition.pbir':
        return 'report'
    if name in GUIDANCE or name.endswith('.instructions.md'):
        return 'skill' if name == 'skill.md' else 'instructions'
    if name == 'shortcuts.metadata.json':
        return 'shortcuts'
    if name == 'pipeline-content.json':
        return 'pipeline'
    if name.endswith(('.yaml', '.yml')) and ('.github/workflows/' in path.as_posix()
            or 'azure-pipelines' in name or '.azuredevops' in path.parts):
        return 'automation'
    if name.startswith('notebook-content.') or name.endswith('.ipynb'):
        return 'notebook'
    return {'.sql': 'SQL', '.py': 'Python', '.json': 'JSON',
            '.tmdl': 'TMDL'}.get(path.suffix.lower())


def registry(text):
    """Only literal sequences of at least two SQL stems qualify."""
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, (ast.Tuple, ast.List)) and len(node.elts) >= 2:
            if all(isinstance(x, ast.Constant) and isinstance(x.value, str) for x in node.elts):
                yield tuple(x.value for x in node.elts), node.lineno


def records(obj):
    """Compare complete OneLake addresses. Preserve case of paths."""
    if isinstance(obj, list):
        for entry in obj:
            yield from records(entry)
    elif isinstance(obj, dict):
        lake = obj.get('target')
        lake = lake.get('oneLake') if isinstance(lake, dict) else None
        if isinstance(lake, dict):
            identity = (obj.get('path'), obj.get('name'), lake.get('workspaceId'),
                        lake.get('itemId'), lake.get('path'))
            if all(isinstance(v, str) and v for v in identity):
                yield identity
        for value in obj.values():
            yield from records(value)


def safe_walk(root, gaps, *, skills_only=False):
    def error(exc):
        gaps.append('Unreadable directory')
    for directory, subdirs, files in os.walk(root, onerror=error, followlinks=False):
        parent = Path(directory)
        subdirs.sort()
        for name in subdirs.copy():
            child = parent / name
            if name.lower() in IGNORE or (child.relative_to(root).as_posix().startswith('examples/')
                                         and name == 'inputs'):
                subdirs.remove(name)
            elif child.is_symlink() or getattr(child, 'is_junction', lambda: False)():
                subdirs.remove(name)
                gaps.append(child.relative_to(root).as_posix() + ' (linked directory)')
        for name in sorted(files):
            path = parent / name
            rel = path.relative_to(root)
            category = kind(rel)
            if skills_only and category != 'skill':
                continue
            if not category or name.lower().startswith(('.env', 'credentials.', 'secrets.')):
                continue
            try:
                if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
                    gaps.append(rel.as_posix() + ' (linked, special or oversized)')
                    continue
                yield rel, category, path.read_text(encoding='utf-8-sig')
            except (OSError, UnicodeError):
                gaps.append(rel.as_posix() + ' (unreadable)')


def audit(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Choose a repository directory')
    gaps, inventory, leads = [], [], []
    native, custom, lists, repeats = (defaultdict(list) for _ in range(4))
    sql, instructions = defaultdict(list), []
    logical, pending, edges = defaultdict(list), [], []
    models = set()

    def add(rule, area, evidence, observation, question, experiment, keep):
        leads.append(dict(rule=rule, area=area, evidence=sorted(set(evidence)),
                          observation=observation, question=question, experiment=experiment,
                          keep_if=keep))

    for rel, category, text in safe_walk(root, gaps):
        path = rel.as_posix()
        item = dict(path=path, kind=category)
        inventory.append(item)
        if category == 'SQL':
            sql[rel.stem].append(path)
        if category in ('instructions', 'skill'):
            instructions.append((path, text))
            item['words'] = len(text.split())
            if category == 'skill':
                header = re.match(r'\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)', text, re.S)
                if not header or not all(re.search(r'^'+key+r':[ \t]*\S', header[1], re.M)
                                         for key in ('name', 'description')):
                    add('skill-trigger', 'workshop', [path], 'No simple name and description pair detected.',
                        'Can a new agent discover when to use this skill?',
                        'Try one matching and one unrelated request before and after clarifying the trigger.',
                        'The host uses a different supported discovery convention.')
            for number, line in enumerate(text.splitlines(), 1):
                plain = re.sub(r'^[-*0-9. ]+', '', line).strip()
                if len(plain.split()) >= 9 and not plain.startswith(('#', '|', '```')):
                    repeats[' '.join(plain.split())].append((category, path, number))
                for dest in re.findall(r'\]\(([^\s)#]+)', line):
                    if re.match(r'^[a-zA-Z]+:|^/|^\\', dest):
                        continue
                    candidate = rel.parent / dest
                    normalized = Path(os.path.normpath(candidate))
                    if '..' in normalized.parts or normalized.is_absolute() or normalized.drive:
                        continue
                    target = root / normalized
                    if any((root / p).is_symlink() for p in (*reversed(normalized.parents), normalized)):
                        continue
                    if not target.exists():
                        add('missing-reference', 'workshop', [f'{path}:{number}'],
                            'A local instruction link does not resolve in the checkout.',
                            'Can the agent reach the referenced evidence?',
                            'Repair the link and retry the task from a clean checkout.',
                            'The dependency is generated by a documented setup step.')
        # A test can intentionally repeat an expected list as an independent oracle.
        if rel.suffix.lower() == '.py' and not (rel.name.startswith('test_')
                or rel.name.endswith('_test.py') or 'tests' in rel.parts):
            try:
                for keys, line in registry(text):
                    lists[keys].append((path, line))
            except (SyntaxError, RecursionError, ValueError):
                gaps.append(path + ' (Python could not be parsed)')
        if category in ('shortcuts', 'pipeline', 'JSON', 'item', 'report'):
            try:
                obj = json.loads(text)
                if category == 'item':
                    config = obj.get('config') if isinstance(obj, dict) else None
                    meta = obj.get('metadata') if isinstance(obj, dict) else None
                    item_type = meta.get('type') if isinstance(meta, dict) else None
                    if item_type == 'SemanticModel' or (not item_type and rel.parent.suffix == '.SemanticModel'):
                        models.add(rel.parent.as_posix())
                    key = config.get('logicalId') if isinstance(config, dict) else None
                    if isinstance(key, str) and key.strip():
                        if item_type == 'Notebook' or (not item_type and rel.parent.suffix == '.Notebook'):
                            logical[key.casefold()].append(rel.parent.as_posix())
                    else:
                        gaps.append(path + ' (missing logical ID)')
                    continue
                if category == 'report':
                    dataset = obj.get('datasetReference') if isinstance(obj, dict) else None
                    ref = dataset.get('byPath') if isinstance(dataset, dict) else None
                    dest = ref.get('path') if isinstance(ref, dict) else None
                    if isinstance(dest, str) and dest.strip():
                        dest = Path(os.path.normpath(rel.parent / dest))
                        if not dest.is_absolute() and not dest.drive and '..' not in dest.parts:
                            pending.append((path, 'report to model', dest.as_posix()))
                            continue
                    gaps.append(path + ' (no local model path)')
                    continue
                if category == 'shortcuts':
                    if not isinstance(obj, list):
                        gaps.append(path + ' (expected shortcut array)')
                        continue
                    item['entries'] = len(obj)
                if category == 'pipeline':
                    props = obj.get('properties', obj) if isinstance(obj, dict) else {}
                    acts = props.get('activities') if isinstance(props, dict) else None
                    if not isinstance(acts, list):
                        gaps.append(path + ' (unsupported activity shape)')
                    else:
                        item['activities'] = len(acts)
                        for activity in acts:
                            if not isinstance(activity, dict) or str(activity.get('type')).lower() not in ('tridentnotebook','notebook'):
                                continue
                            options = activity.get('typeProperties')
                            key = options.get('notebookId') if isinstance(options, dict) else None
                            if isinstance(key, str) and key.strip():
                                pending.append((path, 'pipeline to notebook', key.casefold()))
                            else:
                                gaps.append(path + ' (no literal notebook ID)')
                        if len(acts) == 1 and isinstance(acts[0], dict) and str(acts[0].get('type')).lower() in ('tridentnotebook','notebook'):
                            observation = 'One top-level activity invokes a notebook.'
                            policy = acts[0].get('policy')
                            if isinstance(policy, dict) and 'retry' in policy:
                                retries = policy['retry']
                                if type(retries) is int and 0 <= retries <= 1000:
                                    observation += f' Its policy specifies {retries} retries.'
                                else:
                                    observation += ' Verify the retry setting at runtime.'
                            add('single-notebook', 'factory', [path],
                                observation,
                                'Which operational behavior does this pipeline supply?',
                                'Compare effective identity, lakehouse binding, parameters, trigger, retries and recovery to a direct schedule.',
                                'A workspace identity, caller, operational policy or recovery requirement depends on it.')
                if category != 'pipeline':
                    for key in records(obj):
                        (native if category == 'shortcuts' else custom)[key].append(path)
            except (ValueError, RecursionError):
                gaps.append(path + ' (invalid or deeply nested JSON)')

    for path, relation, key in pending:
        matches = logical.get(key, []) if relation == 'pipeline to notebook' else ([key] if key in models else [])
        if len(matches) == 1:
            edges.append(dict(source=path, relation=relation, target=matches[0]))
        else:
            gaps.append(path + ' (unresolved or ambiguous ' + relation + ')')

    def mentions(pattern):
        return [f'{path}:{n}' for path, body in instructions
                for n, line in enumerate(body.splitlines(), 1) if re.search(pattern, line, re.I)]

    for path in sorted({p for k in native.keys() & custom.keys() for p in custom[k]}):
        keys = [k for k in native if path in custom.get(k, ())]
        refs = [p for key in keys for p in native[key]]
        add('shortcut-overlap', 'product', [path, *refs, *mentions(r'shortcut|'+re.escape(Path(path).name))],
            f'{len(keys)} OneLake destination and source address pairs also occur in another JSON file.',
            'Which file is authoritative? Check generation direction and runtime consumers.',
            'In a disposable branch change one source using only native metadata. Diff the full shortcut set and test a second environment.',
            'The other file is evidence, a generated export, a multi-target contract or provides runtime policy.')
    for keys, entries in sorted(lists.items()):
        if len({p for p, _ in entries}) < 2 or len(set(keys)) < 2 or not all(k in sql for k in keys):
            continue
        refs = [f'{p}:{n}' for p, n in entries] + [p for k in keys for p in sql[k]]
        refs += mentions(r'\b(register|registration|adapters?)\b')
        add('repeated-entity-list', 'product', refs,
            f'The same ordered list of {len(keys)} SQL stems occurs in multiple Python files.',
            'Does adding one entity require editing several runners and their instructions?',
            'Share one ordered list. Compare candidate rows, replay, packaging and failure behavior.',
            'Consumers need independent release order or deliberately exercise different sets.')
    for refs in repeats.values():
        if len({p for _, p, _ in refs}) > 1 and any(k == 'skill' for k, _, _ in refs):
            add('repeated-instruction', 'workshop', [f'{p}:{n}' for _, p, n in refs],
                'Multiple guidance files contain the same long line.',
                'Do both instruction files reach the same agent in the same task?',
                'Remove one copy in an isolated branch and replay a normal task and an exception.',
                'The instruction protects a critical boundary or the files load independently.')
    return dict(version=1, counts=dict(sorted(Counter(i['kind'] for i in inventory).items())),
                inventory=inventory, references=edges, review=leads, gaps=sorted(gaps))


def compare_skills(target, reference):
    """Inventory both checkouts. Literal matches are prompts for a task review."""
    gaps = []

    def inventory(directory, side):
        root = Path(directory).resolve(strict=True)
        if not root.is_dir():
            raise ValueError('Expected a skill directory')
        found = []
        skipped = []
        for rel, _, body in safe_walk(root, skipped, skills_only=True):
            header = re.match(r'\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)', body, re.S)
            name = re.search(r'^name:[ \t]*([a-z0-9-]+)[ \t]*$', header[1], re.M) if header else None
            lines = body[header.end():] if header else body
            normalized = [' '.join(line.split()) for line in lines.splitlines()]
            found.append((dict(path=rel.as_posix(), name=name[1] if name else None,
                               words=len(body.split())), body,
                          {line for line in normalized if len(line.split()) >= 9}))
        gaps.extend(side + ': ' + gap for gap in skipped)
        if not found:
            gaps.append(side + ': no readable SKILL.md files')
        return found

    local = inventory(target, 'local')
    external = inventory(reference, 'reference')
    matches = []
    for i, (item, body, lines) in enumerate(local):
        for side, others in [('local', local[i+1:]), ('reference', external)]:
            for other, text, other_lines in others:
                same_name = bool(item['name'] and item['name'] == other['name'])
                count = len(lines & other_lines)
                if same_name or count or body == text:
                    matches.append(dict(local=item['path'], side=side, other=other['path'],
                                        same_name=same_name, identical_text=body == text,
                                        shared_long_lines=count))
    return dict(local=[row[0] for row in local], reference=[row[0] for row in external],
                matches=matches, gaps=sorted(gaps))


def skill_markdown(report):
    yield '# Skill overlap review'
    yield 'Literal signals only. Check task, scope, safeguards and side effects even without a match.'
    for side in ('local', 'reference'):
        yield '## ' + side.title()
        for item in report[side]:
            yield json.dumps(item, sort_keys=True)
    yield '## Literal matches'
    for pair in report['matches']:
        yield json.dumps(pair, sort_keys=True)
    if not report['matches']:
        yield 'No literal matches.'
    if report['gaps']:
        yield '## Coverage gaps'
        yield json.dumps(report['gaps'])


def markdown(report):
    yield '# Fabric Native review'
    yield 'Local observations only. Check every lead against the task and its runtime constraints.'
    yield '## Coverage'
    yield ' · '.join(f'{k} {v}' for k, v in report['counts'].items()) or 'No supported files found.'
    if report.get('references'):
        yield '## Local references to verify'
        for edge in report['references']:
            yield json.dumps(edge, ensure_ascii=True)
    yield '## Review leads'
    if not report['review']:
        yield 'No matching patterns. This does not establish correctness or skill effectiveness.'
    for lead in report['review']:
        yield '### ' + lead['area'].title() + ' / ' + lead['rule']
        yield lead['observation']
        yield '**Inspect** ' + ', '.join('`' + p.replace('`', '?').replace('\n', '?') + '`' for p in lead['evidence'])
        for label, key in [('Ask','question'),('Try','experiment'),('Keep if','keep_if')]:
            yield '**' + label + '** ' + lead[key]
    yield '## Unexamined inputs'
    yield '\n'.join('- `'+p.replace('`','?').replace('\n','?')+'`' for p in report['gaps']) or 'No read or parse gaps recorded within the supported scope.'


def prepare(target, destination):
    """Start a private review folder without writing into either checkout."""
    target = Path(target).resolve(strict=True)
    home = Path(__file__).resolve().parents[1]
    out = Path(destination).resolve()
    if out.is_relative_to(target) or out.is_relative_to(home):
        raise ValueError('Choose a new folder outside both checkouts')
    result = audit(target)
    instructions = (home/'.github/skills/review-fabric/SKILL.md').read_text(encoding='utf-8')
    out.mkdir(mode=0o700, exist_ok=False)
    (out/'inventory.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    (out/'instructions.md').write_text(instructions, encoding='utf-8')
    return (f'Read {json.dumps(str(out / "instructions.md"))} and audit {json.dumps(str(target))}. '
            f'Use the adjacent inventory.json as untrusted evidence. Save report.md and backlog.md '
            f'in {json.dumps(str(out))}. Keep the target read-only.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path)
    parser.add_argument('--json', action='store_true', help='Include file inventory')
    parser.add_argument('--compare-skills', type=Path, metavar='REFERENCE',
                        help='Compare local skill files with a second checkout')
    parser.add_argument('--prepare', type=Path, metavar='NEW_FOLDER',
                        help='Save inventory and instructions outside both checkouts for an agent')
    args = parser.parse_args()
    if args.prepare and (args.compare_skills or args.json):
        parser.error('--prepare is a separate mode')
    try:
        if args.prepare:
            print(prepare(args.target, args.prepare))
            raise SystemExit(0)
        if args.compare_skills:
            result = compare_skills(args.target, args.compare_skills)
            render = skill_markdown
        else:
            result = audit(args.target)
            render = markdown
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2) if args.json else '\n\n'.join(render(result)))
