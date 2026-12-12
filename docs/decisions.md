# Architecture decisions and open questions

This is a record of the design discussion and the choices in this example. It does not describe an existing tenant or imply organizational approval.

## Decision register

Use this register when tracing a change. The owners below are suggested roles. Record the actual owner, decision, scope, evidence and reversal condition in the local work order or PR. If a consequential choice is missing, surface it and keep the current behavior until the responsible owner decides.

| Decision | Who decides | Evidence to request before changing behavior |
| --- | --- | --- |
| Deletion, overwrite and retention | Data owner with platform owner | Does absence mean deletion, filtering or an incomplete batch? Demonstrate completeness, affected keys, recovery and a test with an existing row missing from the input. Preserve unmatched rows by default in this example. |
| Key migration and conformance | Domain owner with downstream consumers | Define grain, accepted characters, canonical keys, aliases, tie order, late events and historical duplicates. Check relationships before and after migrating a legacy key. |
| Identity and stage binding | Platform owner with source owner | Identify the actual reader and writer under each trigger. Verify the expected source, write destination and denied access in each environment. Stop if switching a schedule changes authority without approval. |
| Validation and parity | Data product owner with business reviewer | Agree on representative rows, totals, tolerances, rejected inputs, freshness and access behavior. Specify whether a failed check blocks publication, quarantines a row or only alerts. |
| Recovery after partial writes | Service owner | Rehearse a failure between writes. Show what consumers can see and how to replay or restore a consistent version. |

In [experiment 004](../experiments/004/README.md), correcting the spelling of `c1` and deleting the unrelated customer `C88` happened together in two patches. Review these as separate decisions. An agent can propose the SQL after the business rule is settled.

## 1 · Bronze owns the connection to the source

**Decision.** Start with the [native Lakehouse shortcut definition](../fabric/Bronze.Lakehouse/shortcuts.metadata.json). The agent discovers dependencies, looks for a reusable shortcut and checks whether a work order already covers it. If source access is missing, link the access request to the implementation task. Prefer workspace identity when supported by the source and organization. Evaluate a service principal only where necessary. Test with the identity that will actually read the data.

**Why.** A second registry that repeats locations, names and IDs creates two places that can disagree. Git provides history and the pull request shows the proposed change. Fabric applies the definitions on synchronization. A missing entry can remove an existing shortcut. Compare the entire previous and proposed sets, including renames and target changes. Never replace a real lakehouse file with the small sample.

**Reconsider when** a single declaration must generate many physical targets, or a separate catalog holds business ownership and policy that cannot live in native definitions. Keep one authoritative owner per property. If a generator owns the output, enforce a clean regeneration diff and stop hand editing that output.

**Validation boundary.** Offline tests cover the two example names, ID shape, uniqueness and expected paths. They cannot establish that GUIDs resolve to the intended source, data is current, the identity can read it, or that unrelated shortcuts have survived. Check those from a feature workspace before promotion and compare the deployed references afterward.

## 2 · Silver owns shared definitions and grain

**Decision.** Use one reusable notebook to run independently reviewable SQL transformations. Keep custom PySpark available for logic that SQL expresses poorly. Put row selection, mappings, joins, casts and business rules in the entity code. The customer example resolves ties using an event identifier. The engine can provide a reusable deduplication function, but only the source contract can decide which row wins.

**Why.** The alternatives were a notebook per table with duplicated plumbing, and a configuration interpreter implementing expressions, joins and ordering. The former spreads fixes across dozens of notebooks. The latter introduces another transformation language to learn, test and debug. A skill can help author native code. Deterministic checks still decide whether it meets the contract.

**Runtime.** Share merge, key checks, logging and failure handling. Pass runtime choices like run date and write mode as parameters. Persist watermarks and retry state in an operational store with atomic updates. Keep this state outside source control. The sample reads full snapshots and upserts without deletes. It does not implement watermarks, slowly changing dimensions or incremental reconciliation. A late older row in a partial batch would require a version-aware merge against the target.

**Reconsider when** all sources follow the same stable pattern and only names and keys vary. A small parameter table can then drive execution. Split the shared notebook when independent scaling, ownership, permissions, failure isolation or incompatible runtimes justify the split. Compare these choices on representative workloads before migrating an entire estate.

## 3 · Keep configuration where it changes execution

| Concern | Preferred home | Reason |
| --- | --- | --- |
| Authoring conventions | [Existing code and checks](../test_demo.py) | Discover the contract from examples and verify changes with executable checks |
| Deployed item definition | Native Fabric artifact in Git | Review the actual artifact being changed |
| Shared behavior | Reusable libraries | Fix and test a behavior once |
| Entity-specific semantics | SQL or PySpark | Review the logic next to its tests |
| Environment targets | Fabric Variable Library where supported | Keep stage differences explicit and connections out of source |
| Batch selection and scheduling | Pipeline parameters or an operational table | The same artifact can run with different inputs |
| Progress, audit and replay | Durable runtime tables or files | A retry needs prior state even when the code is unchanged |
| Credentials | Managed connections and approved secret stores | Keep credentials out of Git, logs, prompts and evidence |

Ask whether a configuration field still earns its keep if an agent can reliably author the underlying artifact. Keep it if operations needs to change that value independently, or if it encodes a real contract consumed by multiple systems.

## 4 · Extend the pattern beyond Silver

These are proposals. The runnable example ends at Silver.

| Area | First implementation to try | What must be proven |
| --- | --- | --- |
| Gold data products | Reviewable SQL views, tables or procedures for a consumption grain | Reconcile totals, security, freshness and downstream performance |
| Materialized Lake Views | Pilot a supported SQL transformation with managed dependencies | Verify refresh mode for the actual SQL, workspace support, cost and lifecycle. Do not assume window functions qualify for incremental refresh |
| Semantic models | Edit native TMDL measures, tables and relationships in Git | Load and validate the definition, test DAX parity and RLS under the intended identities |
| Orchestration | Edit pipeline-content.json and use notebook parameters | Verify item references, retries, permissions and environment binding after deployment |
| Environment promotion | Variable Library value sets and supported native remapping | Test target resolution in each stage. External shortcuts may retain their original targets. Same-workspace automatic remapping does not create missing target tables |
| Data quality | Versioned executable assertions near the transformations | Demonstrate rejection, diagnostic evidence and recovery |
| Documentation | Generate descriptions and lineage from actual artifacts | Verify against the deployed result. Keep human rationale and ownership explicit |

## 5 · Delivery and evidence

A work order supplies the source, question and reason. Discovery traces dependencies and checks for existing shared assets. Planning links existing work and separates access blockers from engineering. Execution proposes a small diff with tests. Review checks contracts and the deployment plan. Optimization removes steps only after equivalent results have been demonstrated.

For a migration, start from the report and semantic model, identify the dependency gap, reuse or extend the platform, reconnect the model, compare representative outputs and write a recovery procedure. A successful build proves little about analytical parity. Save the baseline, observations, discrepancies and owner decision. Keep real operational evidence in an approved restricted store. Git should contain reproducible synthetic examples and links to authorized evidence.

## 6 · What could change the recommendation?

Reviewed against [Fabric release notes](https://learn.microsoft.com/en-us/fabric/fundamentals/whats-new) and feature documentation on December 11, 2026. Confirm availability and settings in the target environment.

### Bronze · Can the agent safely edit the native definition?

[Git sync applies the incoming set](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-git-deployment-pipelines). Run the [shortcut comparison](review.md#compare-two-shortcut-files) before sync. Check for workspace-only changes. During deployment, same-workspace OneLake references can remap, while external shortcuts can keep the same target across stages. Verify the resolved source with the actual reader. Shortcut transformation definitions are outside this Git coverage.

The [definition example](https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/lakehouse-definition) includes a OneLake type label and supports a zero workspace GUID for the current workspace. The synthetic runner accepts the label and deliberately requires explicit external IDs and simple table paths. Those restrictions belong to this example.

### Silver · Could a materialized lake view replace the notebook?

Try a deterministic projection first. Preserve the dimension grain, winning event and handling of ambiguous ties. The [customer query](../silver/transformations/customer.sql) uses a window function. Under the documented [refresh rules](https://learn.microsoft.com/en-us/fabric/data-engineering/materialized-lake-views/refresh-materialized-lake-view), that calls for full refresh. Compare actual refresh history, capacity and latency on representative updates before choosing it.

Use [view constraints](https://learn.microsoft.com/en-us/fabric/data-engineering/materialized-lake-views/data-quality) for row conditions where supported. A dropped row changes the business result. Prove that ambiguous winners and unmatched subscriptions still block publication. Replay a late event and an orphan, then compare keys, counts and consumer-visible results.

### Pipeline · What would disappear with one activity?

Check the [notebook connection](https://learn.microsoft.com/en-us/fabric/data-factory/notebook-activity) for workspace identity. Check the [schedule owner and editor](https://learn.microsoft.com/en-us/fabric/data-engineering/how-to-use-notebook) before switching triggers. Verify effective read and write access. Inspect [native retries](https://learn.microsoft.com/en-us/fabric/data-factory/activity-retries) before adding a custom retry loop. After a partial write, test that restarting cannot duplicate results. A transient timeout and a rejected business key need different responses.

### Notebook · Can the supporting files move with it?

Inspect [auto-binding and built-in Resources settings](https://learn.microsoft.com/en-us/fabric/data-engineering/notebook-source-control-deployment). In a disposable workspace verify the actual write destination and the version of the SQL and Python loaded. Built-in resources can be tracked through Git when enabled. Verify the promotion path separately. Our example reads lakehouse Files, so it still requires the [staging step](sandbox.md).

### Workshop · Does a custom skill earn its place?

Compare the task with the approved version of [Microsoft’s Fabric skills](https://learn.microsoft.com/en-us/fabric/fundamentals/skills-for-fabric-discover). Read the relevant instructions first. Keep local rules for grain, access boundaries, evidence and recovery. If two skills cover the same authoring steps, run the [same task and exception](review.md#4--test-a-proposed-simplification) with each before removing either. Record the version tested. No installation is needed for this review.

## References

- [Lakehouse Git and deployment behavior](https://learn.microsoft.com/fabric/data-engineering/lakehouse-git-deployment-pipelines) and [shortcut definition schema](https://learn.microsoft.com/rest/api/fabric/articles/item-management/definitions/lakehouse-definition)
- [Notebook definitions](https://learn.microsoft.com/rest/api/fabric/articles/item-management/definitions/notebook-definition) and [parameters](https://learn.microsoft.com/fabric/data-engineering/author-execute-notebook)
- [Pipeline definitions](https://learn.microsoft.com/rest/api/fabric/articles/item-management/definitions/datapipeline-definition) and [Variable Library lifecycle](https://learn.microsoft.com/fabric/cicd/variable-library/variable-library-cicd)
- [Materialized Lake View refresh](https://learn.microsoft.com/fabric/data-engineering/materialized-lake-views/refresh-materialized-lake-view) and [TMDL](https://learn.microsoft.com/power-bi/transform-model/desktop-tmdl-view)
