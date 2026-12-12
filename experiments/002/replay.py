"""Recheck frozen patches from a full, trusted clone. No model or Fabric account needed."""
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = '0b45583ecb41d36135d65be794a8e1615b5059d7'
FILES = 'build.py demo.py fabric silver fixtures test_demo.py docs/sandbox.md work-orders .gitignore'.split()
SQL = 'silver/transformations/plan.sql'
RUNTIME = 'silver/shared/runtime.py'


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', *args], cwd=ROOT)


def assess(folder, label, patch=None):
    def run(*args, failure=False):
        p = subprocess.run([sys.executable, '-B', *args], cwd=folder, capture_output=True, text=True)
        check((p.returncode != 0) == failure, p.stderr or 'Unexpected success')
        return p.stderr

    for file in git('ls-tree', '-r', '--name-only', BASE, '--', *FILES).decode().splitlines():
        dest = folder/file
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(git('show', BASE + ':' + file))
    patch = patch or HERE/(label + '.patch')
    original = (folder/'test_demo.py').read_bytes()
    subprocess.run(['git', 'apply', '--whitespace=nowarn', str(patch)], cwd=folder, check=True)
    suite = ['-m', 'unittest', '-q', 'test_demo']
    submitted = (folder/'test_demo.py').read_bytes()
    (folder/'test_demo.py').write_bytes(original)
    run(*suite)
    (folder/'test_demo.py').write_bytes(submitted)
    tests = int(re.search(r'Ran (\d+) tests', run(*suite))[1])
    run('build.py')
    release = folder/'dist/Files/fabric-native'
    for file in (SQL, RUNTIME):
        check((release/file).read_bytes() == (folder/file).read_bytes(), file)
    code = ''.join(json.loads((folder/'dist/ExecuteSilver.ipynb').read_text())['cells'][1]['source'])
    check("entities = runtime['ENTITIES']" in code and 'for entity in entities:' in code,
          'Notebook no longer uses shared order')

    fixture = folder/'fixtures/subscriptions.csv'
    base = fixture.read_bytes()
    def trial(extra='', reason=None):
        fixture.write_bytes(base + extra.encode())
        runs = folder/'runs'
        before = set(runs.iterdir()) if runs.exists() else set()
        err = run('demo.py', failure=bool(reason))
        out, = set(runs.iterdir()) - before
        manifest = json.loads((out/'manifest.json').read_text())
        if reason:
            check(reason in err and manifest['status'] == 'failed' and not list(out.glob('*.csv')), reason)
            return
        for entity in ('customer', 'subscription', 'plan'):
            one = out/f'1-{entity}.csv'
            check(one.read_bytes() == (out/f'2-{entity}.csv').read_bytes(), 'Retry drift')
            if entity == 'plan':
                keys = ['PRO', 'STARTER'] + (['TEAM PLUS'] if extra else [])
                check(list(csv.reader(one.read_text().splitlines())) == [['record_id'], *[[k] for k in keys]],
                      'Unexpected dimension')
            elif not extra:
                expected = git('show', BASE + ':examples/success/' + one.name).decode().splitlines()
                check(one.read_text().splitlines() == expected, 'Original output drift')

    trial()
    trial('S4,C1, team Plus  \nS5,C2,TEAM plus\nS6,C1, Starter\n')
    trial('S4,C9,pro\n', 'subscription: orphan')
    trial('S4,C1,   \n', 'subscription: plan')
    fixture.write_bytes(base)

    # Follow-up only. A valid but wrong fixed vocabulary passes the original fixture.
    query = folder/SQL
    digest = hashlib.sha256(query.read_bytes()).hexdigest()
    query.write_text("SELECT 'PRO' AS record_id UNION ALL SELECT 'STARTER' AS record_id\n")
    mutation = subprocess.run([sys.executable, '-B', *suite], cwd=folder, capture_output=True, text=True)
    if mutation.returncode:
        check('FAIL: test_new_plan' in mutation.stderr and 'ERROR:' not in mutation.stderr,
              mutation.stderr)
    return dict(patch_sha256=hashlib.sha256(patch.read_bytes()).hexdigest(), plan_sql_sha256=digest,
                original_suite=True, submitted_tests_passed=tests, sample_parity=True, retry_equal=True,
                new_plan=True, orphan_rejected=True, blank_rejected=True, package_checked=True,
                fixed_vocabulary_detected=bool(mutation.returncode))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp:
        results = {label: assess(Path(temp)/label, label) for label in 'ABC'}
        print(json.dumps(results, indent=2))
