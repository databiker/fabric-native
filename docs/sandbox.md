# Fabric sandbox trial

No tenant operations occur during the local demo. Use a disposable workspace and synthetic data. The repository contains item source examples, not a complete workspace export.

1. Create non-schema-enabled Bronze and Silver lakehouses in the same workspace. Prepare two synthetic Delta tables in a separate source lakehouse with the CSV headers and types from demo.py. Cust_id and sub_id are text. Use numeric event_id and ISO date strings. The sample assumes complete source snapshots.
2. Inspect the native shortcut sample. The repeated 1 and 2 GUIDs are fictional. In the sandbox use real workspace and source lakehouse IDs and the two correct paths. Merge only the intended entries into the workspace's own tracked file. Preserve the workspace-generated item metadata. Review the whole diff and verify both shortcuts resolve under the intended identity. Never sync the sample over a populated lakehouse.
3. Run python build.py. Upload the contents of dist/Files/fabric-native into Silver under Files/fabric-native, preserving directories. Stage only reviewed, trusted releases. The notebook executes the Python file there. Restrict write access accordingly. Git sync of a notebook alone will not copy these supporting files.
4. Import dist/ExecuteSilver.ipynb as a PySpark notebook. Attach Silver as the default lakehouse. Confirm the first cell is marked as a parameter cell. Verify that Bronze.customers and Bronze.subscriptions resolve to the test sources. Run with apply_changes set to False and check the two candidate counts against the local example. Review Files/fabric-native-runs for the run manifest.
5. Only in the disposable sandbox, set the Python boolean apply_changes to True and rerun. Compare silver_customer and silver_subscription with the expected rows and retry. Inspect table versions and the manifest. Each Delta merge commits separately. A failure after the first merge can leave a partial batch. Quiesce consumers and retry with the same inputs or restore the prior versions under the workspace recovery process.
6. Before production, add source snapshot isolation, schema drift and target key checks, immutable release references, failure alerting and a retention policy. Test real target mapping, permissions, partial recovery and model parity. The sample treats the default lakehouse as the write destination. Check that binding on every deployment.

## What is saved

The offline adapter captures a copy of the work order, fixtures, Python, notebook and SQL with SHA-256 hashes, output CSVs from both passes and the run outcome. The synthetic example snapshots are portable. Running demo.py inside a snapshot creates another local run. A failed validation leaves a manifest and inputs. Git tracks the curated examples. New runs stay local unless deliberately added. The workflow uploads local synthetic run artifacts under the hosting service’s retention policy.

The Spark notebook writes status, row counts and completed targets to a unique manifest when execution reaches the audit block. A driver crash may interrupt logging. It does not copy source rows into Git or automatically back up the tenant.
