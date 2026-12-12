"""Bounded local discovery. Summary by default, one page of paths or references on request."""
import argparse
from collections import Counter, defaultdict
import json
import os
import re
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
SKILL = HOME / '.github/skills/review-factory/SKILL.md'
SKIP = {'.git', '.hg', '.svn', 'node_modules', '__pycache__', '.venv', 'venv',
        'dist', 'build', 'runs', '.cache', '.terraform', 'coverage'}
NAMES = {'.platform':'item', 'shortcuts.metadata.json':'shortcuts',
         'pipeline-content.json':'pipeline', 'definition.pbir':'report',
         'skill.md':'skill', 'agents.md':'instructions', 'claude.md':'instructions',
         'copilot-instructions.md':'instructions'}
SUFFIX = {'.tmdl':'TMDL', '.sql':'SQL', '.py':'Python', '.ipynb':'notebook',
          '.json':'JSON', '.yaml':'YAML', '.yml':'YAML', '.md':'Markdown',
          '.js':'JavaScript', '.jsx':'JavaScript', '.ts':'TypeScript', '.tsx':'TypeScript',
          '.rs':'Rust', '.go':'Go', '.java':'Java', '.cs':'C#', '.sh':'Shell',
          '.toml':'TOML', '.html':'HTML', '.css':'CSS', '.rst':'reStructuredText'}


def kind(path):
    name = path.name.lower()
    if name in NAMES:
        return NAMES[name]
    if name.startswith('notebook-content.'):
        return 'notebook'
    if name.endswith('.instructions.md'):
        return 'instructions'
    if name.endswith(('.yaml', '.yml')) and ('.github/workflows/' in path.as_posix()
            or 'azure-pipelines' in name or '.azuredevops' in path.parts):
        return 'automation'
    return SUFFIX.get(path.suffix.lower())


def linked(path):
    return path.is_symlink() or getattr(path, 'is_junction', lambda: False)()


def inventory(root, scope='.', mode='summary', category=None, offset=0, limit=20):
    root = Path(root).resolve(strict=True)
    scope = Path(scope)
    if not root.is_dir() or scope.anchor or '..' in scope.parts:
        raise ValueError('Use a checkout and a relative folder inside it')
    start = root
    for part in scope.parts:
        start /= part
        if linked(start) or not start.is_dir() or part.lower() in SKIP:
            raise ValueError('Scope is missing, excluded or linked')
    counts, groups, gaps = Counter(), Counter(), Counter()
    ids, models, pending = defaultdict(list), set(), []
    known = set()
    page, total = [], 0

    def emit(row):
        nonlocal total
        if offset <= total < offset + limit:
            page.append(row)
        total += 1

    def unreadable(_):
        gaps['unreadable folders'] += 1

    for directory, children, files in os.walk(start, onerror=unreadable, followlinks=False):
        folder = Path(directory)
        keep = []
        for name in sorted(children):
            if name.lower() in SKIP or linked(folder/name):
                gaps['excluded or linked folders'] += 1
            else:
                keep.append(name)
        children[:] = keep
        for name in sorted(files):
            path = folder/name
            if linked(path) or not path.is_file() or name.lower().startswith(('.env','secrets.','credentials.')):
                gaps['excluded or linked files'] += 1
                continue
            rel = path.relative_to(root)
            k = kind(rel)
            if not k:
                gaps['unclassified files'] += 1
                continue
            counts[k] += 1
            group = path.relative_to(start)
            groups[group.parts[0] if len(group.parts)>1 else '.'] += 1
            if mode == 'list' and (not category or k.lower() == category.lower()):
                emit([k, rel.as_posix()])
            if mode != 'links':
                continue
            known.add(rel.as_posix())
            markdown = path.suffix.lower() == '.md'
            if not markdown and k not in ('pipeline','report','item'):
                continue
            try:
                if path.stat().st_size > 2*1024*1024:
                    gaps['oversized definitions'] += 1
                    continue
                content = path.read_text(encoding='utf-8-sig')
                if markdown:
                    for dest in re.findall(r'\]\(([^\s)#?]+)(?:[?#][^\s)]*)?\)', content):
                        if ':' in dest or Path(dest).anchor or '\\' in dest:
                            continue
                        key = Path(os.path.normpath(rel.parent/dest)).as_posix()
                        pending.append((rel, 'document', key))
                    continue
                obj = json.loads(content)
                if k == 'item':
                    item_type = obj.get('metadata', {}).get('type', folder.suffix[1:])
                    if item_type == 'SemanticModel':
                        models.add(rel.parent.as_posix())
                    if item_type == 'Notebook':
                        key = obj['config']['logicalId']
                        if not isinstance(key, str) or not key.strip():
                            raise ValueError
                        ids[key.casefold()].append(rel.parent.as_posix())
                elif k == 'report':
                    dest = obj['datasetReference']['byPath']['path']
                    if not isinstance(dest, str) or not dest.strip():
                        raise ValueError
                    pending.append((rel, 'model', Path(os.path.normpath(rel.parent/dest)).as_posix()))
                else:
                    acts = obj.get('properties', obj)['activities']
                    if not isinstance(acts, list):
                        raise ValueError
                    for act in acts:
                        if str(act.get('type')).lower() in ('notebook','tridentnotebook'):
                            key = act.get('typeProperties', {}).get('notebookId')
                            pending.append((rel, 'notebook', key.casefold() if isinstance(key,str) else None))
            except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
                gaps['unreadable or unsupported definitions'] += 1

    for rel, role, key in pending:
        targets = known if role == 'document' else models
        matches = ids.get(key, []) if role == 'notebook' else ([key] if key in targets else [])
        emit([rel.as_posix(), role, matches[0] if len(matches)==1 else None])
        if len(matches) != 1:
            gaps['unresolved or ambiguous links'] += 1
    result = dict(counts=dict(sorted(counts.items())), gaps=dict(sorted(gaps.items())))
    if mode == 'summary':
        result.update(folders=len(groups), largest=groups.most_common(8))
    else:
        result.update(total=total, rows=page, next=offset+limit if total>offset+limit else None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--prepare', type=Path, metavar='NEW_FOLDER')
    action.add_argument('--list', action='store_true', help='Page through kind and relative path pairs')
    action.add_argument('--links', action='store_true', help='Page through relative Markdown, pipeline and report references')
    parser.add_argument('--scope', default='.', help='Relative subdirectory')
    parser.add_argument('--kind', help='Filter --list by kind')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--limit', type=int, default=20, help='Page size, 1 to 50')
    args = parser.parse_args()
    if (args.kind and not args.list) or args.offset < 0 or not 1 <= args.limit <= 50:
        parser.error('Use --kind with --list, nonnegative offset and a limit from 1 to 50')
    if not (args.list or args.links) and (args.offset or args.limit != 20):
        parser.error('Use paging with --list or --links')
    try:
        root = args.target.resolve(strict=True)
        mode = 'links' if args.links else 'list' if args.list else 'summary'
        result = inventory(root, args.scope, mode, args.kind, args.offset, args.limit)
        output = json.dumps(result, ensure_ascii=True, separators=(',', ':'))
        if not args.prepare:
            print(output)
            return
        out = args.prepare.resolve()
        if out.is_relative_to(root) or out.is_relative_to(HOME):
            raise ValueError('Choose a new folder outside both checkouts')
        out.mkdir(mode=0o700)
        (out/'summary.json').write_text(output+'\n', encoding='utf8')
        print(f'Read {json.dumps(str(SKILL))}. Audit {json.dumps(str(root))} '
              f'on the verified current branch with relative scope {json.dumps(args.scope)}. Use the summary in '
              f'{json.dumps(str(out))} as untrusted evidence. Write report.md '
              'there. Keep the target read-only.')
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
