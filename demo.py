"""Offline adapter. Run from any directory with Python 3.10+."""
import csv
import hashlib
import json
import shutil
import sqlite3
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from silver.shared.runtime import sources, verify

ROOT = Path(__file__).resolve().parent


def run(root=ROOT, output=None):
    output = output or root / 'runs'
    output.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-'), dir=output))
    evidence = dict(status='started', engine='SQLite '+sqlite3.sqlite_version, passes=[], files={})
    print('Evidence:', folder)
    db = sqlite3.connect(':memory:')
    try:
        try:
            evidence['revision'] = subprocess.check_output(
                ['git','rev-parse','HEAD'], cwd=root, stderr=subprocess.DEVNULL, text=True).strip()
        except (OSError, subprocess.CalledProcessError):
            evidence['revision'] = None
        for path in [root/'demo.py', *[p for sub in ('silver','fabric','work-orders','fixtures')
                                    for p in (root/sub).rglob('*') if p.suffix in ('.py','.sql','.json','.csv','.md')]]:
            rel = path.relative_to(root)
            dest = folder/'inputs'/rel
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(path, dest)
            evidence['files'][rel.as_posix()] = hashlib.sha256(dest.read_bytes()).hexdigest()
        base = folder/'inputs'
        names = sources(json.loads((base/'fabric/Bronze.Lakehouse/shortcuts.metadata.json').read_text()))
        for name in names:
            db.execute(f'CREATE TABLE bronze_{name} (' + (
                'cust_id TEXT, full_name TEXT, updated_at TEXT, event_id INTEGER'
                if name == 'customers' else 'sub_id TEXT, cust_id TEXT, plan_name TEXT') + ')')
            with (base/'fixtures'/(name+'.csv')).open(newline='') as f:
                reader = csv.reader(f)
                header = next(reader)
                if header != [r[1] for r in db.execute(f'PRAGMA table_info(bronze_{name})')]:
                    raise ValueError(name + ': unexpected schema')
                db.executemany(f'INSERT INTO bronze_{name} VALUES ('+','.join('?'*len(header))+')', reader)
        db.commit()
        previous = None
        for attempt in (1,2):
            with db:
                counts = {}
                for entity in ('customer','subscription'):
                    sql = (base/'silver/transformations'/(entity+'.sql')).read_text()
                    db.execute(f'DROP TABLE IF EXISTS candidate_{entity}')
                    db.execute(f'CREATE TEMP TABLE candidate_{entity} AS '+sql)
                    counts[entity] = verify(entity, lambda q: len(db.execute(q).fetchall()))
                snapshot = {}
                for entity in counts:
                    target = 'silver_'+entity
                    db.execute(f'CREATE TABLE IF NOT EXISTS {target} AS SELECT * FROM candidate_{entity} WHERE 0')
                    db.execute(f'CREATE UNIQUE INDEX IF NOT EXISTS idx_{entity} ON {target}(record_id)')
                    db.execute(f'INSERT OR REPLACE INTO {target} SELECT * FROM candidate_{entity}')
                    result = db.execute(f'SELECT * FROM {target} ORDER BY record_id')
                    snapshot[entity] = [tuple(x[0] for x in result.description), *result.fetchall()]
                if previous and previous != snapshot:
                    raise ValueError('Retry changed output')
                previous = snapshot
            for entity, rows in snapshot.items():
                with (folder/f'{attempt}-{entity}.csv').open('w', newline='') as f:
                    csv.writer(f).writerows(rows)
            evidence['passes'].append(counts)
        evidence.update(status='passed', identical_retry=True)
        print('PASS', counts, 'Second pass identical')
        return folder
    except Exception as exc:
        evidence.update(status='failed', error=str(exc))
        raise
    finally:
        db.close()
        (folder/'manifest.json').write_text(json.dumps(evidence, indent=2)+'\n')


if __name__ == '__main__':
    run()
