"""Check which deliberate faults the synthetic Silver suite catches in disposable copies."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = 'silver/shared/runtime.py'
FAULTS = {
    'oldest_event_wins': ('silver/transformations/customer.sql', 'updated_at DESC',
                          'updated_at ASC', 'test_replay_and_values'),
    'skip_orphan_check': (RUNTIME, 'WHERE c.record_id IS NULL',
                          'WHERE 1=0', 'test_orphan'),
    'skip_blank_name_check': (RUNTIME, "WHERE customer_name IS NULL OR customer_name = ''",
                              'WHERE 1=0', 'test_missing_name'),
    'drop_prior_customers': ('demo.py', "result = db.execute(f'SELECT * FROM {target} ORDER BY record_id')",
                             "db.execute(f'DELETE FROM {target} WHERE record_id NOT IN (SELECT record_id FROM candidate_{entity})')\n"
                             "                    result = db.execute(f'SELECT * FROM {target} ORDER BY record_id')", 'test_prior_customer_survives'),
    'delete_unmatched_in_merge': (RUNTIME, 'WHEN NOT MATCHED THEN INSERT *',
                                  'WHEN NOT MATCHED THEN INSERT * WHEN NOT MATCHED BY SOURCE THEN DELETE',
                                  'test_merge_preserves_unmatched'),
}


def run_suite(folder, test='test_demo'):
    return subprocess.run([sys.executable, '-B', '-m', 'unittest', '-q', test],
                          cwd=folder, capture_output=True, text=True, timeout=60)


def audit():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ('demo.py', 'test_demo.py'):
            shutil.copyfile(ROOT/name, folder/name)
        for name in ('silver', 'work-orders', 'fabric', 'fixtures'):
            shutil.copytree(ROOT/name, folder/name, ignore=shutil.ignore_patterns('__pycache__'))
        baseline = run_suite(folder)
        if baseline.returncode or 'Ran 0 tests' in baseline.stderr:
            raise RuntimeError('Unmodified suite failed or empty. ' + baseline.stderr)
        result = {}
        for name, (file, old, new, test) in FAULTS.items():
            path = folder/file
            original = path.read_text()
            if original.count(old) != 1 or old == new:
                result[name] = 'inconclusive'
                continue
            try:
                path.write_text(original.replace(old, new))
                probe = run_suite(folder, 'test_demo.TestSilver.' + test)
                if (probe.returncode == 1 and 'FAIL: ' + test + ' ' in probe.stderr
                        and 'AssertionError' in probe.stderr and 'ERROR:' not in probe.stderr):
                    result[name] = 'caught'
                elif probe.returncode == 0 and 'Ran 1 test' in probe.stderr and 'skipped=' not in probe.stderr:
                    result[name] = 'missed'
                else:
                    result[name] = 'inconclusive'
            finally:
                path.write_text(original)
        return result


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    report = audit()
    print(json.dumps(report, indent=2))
    sys.exit(int(any(status != 'caught' for status in report.values())))
