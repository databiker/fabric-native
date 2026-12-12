"""Recheck the four frozen Sol submissions in a trusted full clone."""
import json
from pathlib import Path
import runpy
import tempfile

HERE = Path(__file__).resolve().parent
review = runpy.run_path(str(HERE.parent/'003/replay.py'))
check = review['check']

# Supply two rows that a fresh-target test cannot see.
SEED = """
import csv, demo, json, sqlite3
connect = sqlite3.connect
def seeded(*args, **kwargs):
    db = connect(*args, **kwargs)
    db.execute('CREATE TABLE silver_customer(record_id TEXT, customer_name TEXT)')
    db.executemany('INSERT INTO silver_customer VALUES (?,?)',
                   [('c1', 'Old spelling'), ('C88', 'Prior only')])
    db.commit()
    return db
sqlite3.connect = seeded
folder = demo.run()
with (folder/'2-customer.csv').open(newline='') as stream:
    print(json.dumps([row['record_id'] for row in csv.DictReader(stream)]))
"""


def follow_up(folder, run):
    proc = run('-c', SEED)
    check(proc.returncode == 0, proc.stderr)
    report = dict(keys_after_retry=json.loads(proc.stdout.splitlines()[-1]))
    path = folder/'fixtures/billing.csv'
    original = path.read_bytes()
    for label, key in [('tab_only', '\t'), ('non_ascii', 'Québec')]:
        path.write_bytes(original + f'{key},Test,2026-01-04,11\n'.encode())
        proc = run('demo.py')
        if proc.returncode:
            check('ValueError: customer:' in proc.stderr, proc.stderr)
        report[label] = 'rejected' if proc.returncode else 'accepted'
    return report


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        results = {k: review['customer'](Path(tmp)/k, k, patches=HERE, follow_up=follow_up)
                   for k in 'WXYZ'}
    print(json.dumps(results, indent=2, ensure_ascii=True))
