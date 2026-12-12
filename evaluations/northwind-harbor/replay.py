"""Materialize the frozen synthetic checkout and instructions for a clean review."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import shutil

HERE = Path(__file__).resolve().parent
COMMIT = '53b58bb40e5dd24bfa6bcd033ef6ed2f75e4db07'
TREE = '65d812789341d80662f30688e951d466e460c964'


def prepare(dest):
    dest = Path(dest).resolve()
    if dest.is_relative_to(HERE.parents[1]):
        raise ValueError('Choose a new directory outside The Way We Improve')
    for row in (HERE/'sealed.sha256').read_text().splitlines():
        expected, name = row.split()
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest() != expected:
            raise ValueError('Input drift in ' + name)
    dest.mkdir(mode=0o700, exist_ok=False)
    target = dest/'target'
    target.mkdir()
    def git(*args):
        return subprocess.check_output(['git', '-c', 'core.autocrlf=false', *args], cwd=target)
    git('init', '-q', '-b', 'main')
    git('apply', '--index', str(HERE/'target.patch'))
    if git('write-tree').decode().strip() != TREE:
        raise ValueError('Synthetic tree failed verification')
    # Preserve the snapshot ID cited by the reviewer without local Git credentials.
    identity = 'Fabric Native <example@example.invalid> 1797054071 -0800'
    body = f'tree {TREE}\nauthor {identity}\ncommitter {identity}\n\nHarbor source snapshot\n'
    sha = subprocess.check_output(['git','hash-object','-t','commit','-w','--stdin'],
                                  cwd=target, input=body.encode()).decode().strip()
    if sha != COMMIT:
        raise ValueError('Unexpected snapshot identifier')
    git('update-ref', 'HEAD', COMMIT)
    for folder in ('skills', 'agents', 'ISSUE_TEMPLATE'):
        shutil.copytree(HERE.parents[1]/'.github'/folder, dest/'.github'/folder)
    (dest/'output').mkdir()
    return dest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    root = prepare(args.destination)
    print(f'Open only {root} in a fresh agent session.')
    print('Perform the full audit in .github/skills/review-factory/SKILL.md on target branch main. Use only .github and target. '
          'Write the requested deliverables into output. Do not inspect any other '
          'directories, use network, run target code, delegate or publish.')
