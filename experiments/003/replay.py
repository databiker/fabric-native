"""Replay reviewed synthetic patches in temporary folders. Requires full git history."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
plan = runpy.run_path(str(HERE.parent/'002/replay.py'))
git, base, check = plan['git'], plan['BASE'], plan['check']


def apply(folder, patch):
    subprocess.run(['git', 'apply', '--whitespace=nowarn', str(patch)], cwd=folder, check=True)


def customer(folder, label, *, patches=HERE, follow_up=None):
    for file in git('ls-tree', '-r', '--name-only', base, '--', *plan['FILES']).decode().splitlines():
        dest = folder/file
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(git('show', base + ':' + file))
    apply(folder, HERE/'seed.patch')
    original = (folder/'test_demo.py').read_bytes()
    patch = patches/(label + '.patch')
    fixtures = [folder/'fixtures'/(name+'.csv') for name in ('customers','billing','subscriptions')]
    common = {p:p.read_bytes() for p in fixtures}
    apply(folder, patch)
    result = dict(patch_sha256=hashlib.sha256(patch.read_bytes()).hexdigest())

    def run(*args):
        return subprocess.run([sys.executable, '-B', *args], cwd=folder, capture_output=True,
                              text=True, timeout=60, env=dict(os.environ, TMPDIR=str(folder.parent)))

    suite = run('-m', 'unittest', '-q')
    check(suite.returncode == 0, suite.stderr)
    result['submitted_tests_passed'] = int(re.search(r'Ran (\d+) tests', suite.stderr)[1])
    # Use submitted fixtures for their suite and the same seed for all common checks.
    submitted_data = {p:p.read_bytes() for p in fixtures}
    for path, data in common.items():
        path.write_bytes(data)
    test = folder/'test_demo.py'
    submitted = test.read_bytes()
    # The prewired third shortcut changes the original exact inventory assertion.
    previous = b"['customers', 'subscriptions']"
    check(original.count(previous) == 1, 'Unexpected inventory assertion')
    test.write_bytes(original.replace(previous, b"['customers', 'subscriptions', 'billing']"))
    suite = run('-m', 'unittest', '-q', 'test_demo')
    check(suite.returncode == 0, suite.stderr)
    test.write_bytes(submitted)
    result['baseline_suite_with_billing_inventory'] = True
    build = run('build.py')
    check(build.returncode == 0, build.stderr)
    package = folder/'dist/Files/fabric-native'
    code = ''.join(json.loads((folder/'dist/ExecuteSilver.ipynb').read_text())['cells'][1]['source'])
    for file in [folder/plan['RUNTIME'], *(folder/'silver/transformations').glob('*.sql')]:
        check((package/file.relative_to(folder)).read_bytes() == file.read_bytes(), str(file))
    result['package'] = "entities = runtime['ENTITIES']" in code and 'spark.sql(query)' in code
    initial = [p.read_text().splitlines() for p in fixtures]
    expected = {name: list(csv.reader(git('show', base+':examples/success/1-'+name+'.csv')
                .decode().splitlines())) for name in ('customer','subscription')}
    cases = {}

    def trial(name, crm=(), billing=(), subs=(), winners=None, bad=False, reverse=False, empty=False):
        for i, (path, rows, extra) in enumerate(zip(fixtures, initial, (crm,billing,subs))):
            data = ([] if empty and i == 1 else rows[1:]) + list(extra)
            path.write_text('\n'.join([rows[0], *(data[::-1] if reverse else data)]) + '\n')
        runs = folder/'runs'
        before = set(runs.iterdir()) if runs.exists() else set()
        proc = run('demo.py')
        out, = set(runs.iterdir()) - before
        manifest = json.loads((out/'manifest.json').read_text())
        if bad:
            cases[name] = (proc.returncode != 0 and manifest['status'] == 'failed'
                           and 'ValueError:' in proc.stderr and not list(out.glob('*.csv')))
            return
        if proc.returncode:
            cases[name] = False
            return
        want = {k:list(v) for k,v in expected.items()}
        if winners:
            want['customer'] = [want['customer'][0], *[list(pair) for pair in sorted(winners.items())]]
        if subs:
            want['subscription'].append(['S4','C3','TEAM'])
        cases[name] = manifest['status'] == 'passed'
        for entity, rows in want.items():
            first, second = [out/f'{n}-{entity}.csv' for n in (1,2)]
            cases[name] &= (first.read_bytes() == second.read_bytes()
                            and list(csv.reader(first.read_text().splitlines())) == rows)

    trial('baseline')
    trial('empty_billing', empty=True)
    trial('older_blank', billing=['c1, ,2020-01-01,998'])
    trial('cross_source_tie', billing=[' c1 ,Tie,2026-01-03,3'])
    trial('late_older', crm=[' c1 ,Late,2025-12-30,9999'])
    trial('billing_latest', billing=[' c1 , New Name ,2026-01-05,1'],
          winners={'C1':'New Name','C2':'Sol Reyes'})
    trial('billing_only', billing=[' c3 , Third ,2026-02-01,6'], subs=['S4, C3 ,team'],
          winners={'C1':'Mira Chen','C2':'Sol Reyes','C3':'Third'})
    for reverse in (False, True):
        trial('reversed' if reverse else 'combined',
              crm=[' c1 ,New CRM,2026-02-01,2','C1, Winner ,2026-02-01,10'],
              billing=['C1,Conflict,2026-02-01,200','c2,Later,2026-01-02,1',
                       ' C3 ,Old,2026-01-01,9','c3,New,2026-01-01,11'],
              subs=['S4, c3 ,Team'], winners={'C1':'Winner','C2':'Later','C3':'New'}, reverse=reverse)
    trial('old_crm_duplicate', crm=[' c1 ,Collision,2026-01-01,2'], bad=True)
    trial('old_billing_duplicate', billing=[' c1 ,Collision,2026-01-02,99'], bad=True)
    trial('blank_crm_key', crm=['  ,Invalid,2026-03-01,22'], bad=True)
    trial('blank_billing_key', billing=['  ,Invalid,2026-03-01,22'], bad=True)
    trial('blank_winner', billing=[' c1 ,  ,2026-03-01,22'], bad=True)
    trial('orphan', subs=['S4, c9 ,pro'], bad=True)
    result['cases'] = cases
    if follow_up:
        for path, data in common.items():
            path.write_bytes(data)
        result['follow_up'] = follow_up(folder, run)
    for path, data in submitted_data.items():
        path.write_bytes(data)
    notebook = folder/'fabric/ExecuteSilver.Notebook/notebook-content.py'
    source = notebook.read_text()
    call = 'lambda q: spark.sql(q).count()'
    check(source.count(call) == 1, 'Expected a single validation hook')
    caught = {}
    for key, condition in {
        'skip_billing_duplicate': "'bronze_billing' in q.lower() and 'group by' in q.lower()",
        'skip_blank_name': "'customer_name' in q.lower()",
        'skip_orphan': "'left join candidate_customer' in q.lower()",
    }.items():
        notebook.write_text(source.replace(call, f'lambda q: 0 if {condition} else spark.sql(q).count()'))
        if key == 'skip_billing_duplicate' and 'bronze_customer_events' in source:
            # W groups both feeds together. Retain CRM (priority zero) in this check.
            old = 'GROUP BY source_priority,'
            new = 'WHERE source_priority = 0 GROUP BY source_priority,'
            replacement = f'lambda q: spark.sql(q.replace({old!r}, {new!r})).count()'
            notebook.write_text(source.replace(call, replacement))
        probe = run('-m', 'unittest', '-q')
        if probe.returncode:
            check('FAIL:' in probe.stderr and 'ERROR:' not in probe.stderr, probe.stderr)
        caught[key] = bool(probe.returncode)
    notebook.write_text(source)
    result['notebook_defects_detected'] = caught
    return result


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        plans = {k:plan['assess'](root/k, v, HERE/'control.patch' if v == 'D' else None)
                 for k,v in zip('JKLM','CBAD')}
        customers = {k:customer(root/k,k) for k in 'PQRS'}
        print(json.dumps(dict(plan=plans, customer=customers), indent=2))
