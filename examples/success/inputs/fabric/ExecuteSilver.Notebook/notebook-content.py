# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   }
# META }

# PARAMETERS CELL ********************

apply_changes = False

# CELL ********************

from pathlib import Path
import json
import runpy
from uuid import uuid4

# Attach an isolated, non-schema-enabled Silver lakehouse as default.
release = Path('/lakehouse/default/Files/fabric-native')
runtime = runpy.run_path(str(release / 'silver/shared/runtime.py'))
metadata = json.loads((release / 'fabric/Bronze.Lakehouse/shortcuts.metadata.json').read_text())
entities = ('customer', 'subscription')
run_id = uuid4().hex
audit = release.parent / 'fabric-native-runs' / run_id
audit.mkdir(parents=True)
report = dict(run_id=run_id, counts={}, written=[], status='started')
cached = []
try:
    for source in runtime['sources'](metadata):
        spark.table('Bronze.' + source).createOrReplaceTempView('bronze_' + source)
    for entity in entities:
        query = (release / 'silver/transformations' / (entity + '.sql')).read_text()
        frame = spark.sql(query).cache()
        cached.append(frame)
        frame.createOrReplaceTempView('candidate_' + entity)
        report['counts'][entity] = runtime['verify'](entity, lambda q: spark.sql(q).count())
    if apply_changes is True:
        for entity in entities:
            spark.sql(f'CREATE TABLE IF NOT EXISTS silver_{entity} USING DELTA AS SELECT * FROM candidate_{entity} WHERE 1=0')
            spark.sql(runtime['merge_sql'](entity))
            report['written'].append(entity)
        report['status'] = 'applied'
    else:
        report['status'] = 'validated'
except Exception as exc:
    report.update(status='failed', error_type=type(exc).__name__)
    raise
finally:
    (audit / 'manifest.json').write_text(json.dumps(report, indent=2))
    for frame in cached:
        frame.unpersist()
    print(report)
