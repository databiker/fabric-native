"""Reproduce the onboarding comparison only on the two pinned synthetic revisions."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
COMMITS = {'before': 'd403ce9e2658dbd34b8b128ef382e20f9469975f',
           'after': 'd3230106839d52d925664d00b17fce6b04aef2b3'}
NOTEBOOK = 'fabric/ExecuteSilver.Notebook/notebook-content.py'
RUNTIME = 'silver/shared/runtime.py'
QUERY = 'silver/transformations/plan.sql'


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def checkout(rev, dest):
    def git(*args):
        return subprocess.check_output(['git','--no-replace-objects',*args], cwd=ROOT)
    for name in git('ls-tree','-r','--name-only',rev).decode().splitlines():
        file = dest/name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(git('show',rev+':'+name))


def compare(stage, rev, dest):
    checkout(rev, dest)

    def run(*args):
        return subprocess.run([sys.executable, '-B', *args], cwd=dest,
                              check=True, capture_output=True, text=True).stdout

    report = run('-I', 'tools/audit.py', '.')
    require(report == (HERE/(stage+'.md')).read_text(), 'Report drift')
    run('-m','unittest','-q')
    (dest/QUERY).write_text('SELECT DISTINCT UPPER(TRIM(plan_name)) AS record_id FROM bronze_subscriptions\n')
    edits = ['demo.py', NOTEBOOK] if stage == 'before' else [RUNTIME]
    for name in edits:
        path = dest/name
        body = path.read_text()
        require(body.count("'subscription')") == 1, 'Unexpected list form')
        path.write_text(body.replace("'subscription')", "'subscription', 'plan')"))
    run('demo.py')
    out, = list((dest/'runs').iterdir())
    run('build.py')
    package = dest/'dist/Files/fabric-native'
    require((package/QUERY).read_bytes() == (dest/QUERY).read_bytes(), 'Missing new SQL')
    require((package/RUNTIME).read_bytes() == (dest/RUNTIME).read_bytes(), 'Runtime drift')
    notebook = json.loads((dest/'dist/ExecuteSilver.ipynb').read_text())
    code = ''.join(notebook['cells'][1]['source'])
    require(("'plan'" in code if stage == 'before' else "runtime['ENTITIES']" in code),
            'Notebook registration missing')
    digests = {}
    for entity in ('customer','subscription','plan'):
        first = out/f'1-{entity}.csv'
        second = out/f'2-{entity}.csv'
        require(first.read_bytes() == second.read_bytes(), 'Replay drift')
        if entity != 'plan':
            require(first.read_text() == (dest/'examples/success'/first.name).read_text(), 'Original rows changed')
        else:
            require(list(csv.reader(first.read_text().splitlines())) ==
                    [['record_id'], ['PRO'], ['STARTER']], 'Unexpected plans')
        digests[entity] = hashlib.sha256(first.read_bytes()).hexdigest()
    with (dest/'fixtures/subscriptions.csv').open('a') as f:
        f.write('S4,C9,pro\n')
    try:
        run('demo.py')
    except subprocess.CalledProcessError as exc:
        require('subscription: orphan' in exc.stderr, 'Unexpected failure')
    else:
        raise RuntimeError('Accepted an orphan')
    rejected, = [p for p in (dest/'runs').iterdir() if p != out]
    require(not list(rejected.glob('*.csv')), 'Orphan batch wrote outputs')
    return dict(revision=rev, edited_files=[QUERY,*edits], outputs=digests,
                replay_equal=True, orphan_rejected=True, notebook_packaged=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        results = {stage: compare(stage, rev, Path(tmp)/stage) for stage, rev in COMMITS.items()}
        require(results['before']['outputs'] == results['after']['outputs'], 'Output drift')
        print(json.dumps(results, indent=2))
