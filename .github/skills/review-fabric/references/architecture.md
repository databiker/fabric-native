# Architecture

Follow one business value from source through scheduling, reads, writes and consumers. Match IDs and paths. Mark inferred bindings and missing exports. Compare the result with the documented contract. Trace a retry and an interruption between writes.

| Area | Evidence to check | Owner decision |
| --- | --- | --- |
| Bronze | Compare the full shortcut set, including removals, target changes and stage mapping. Find the authoring source and generated copies. | Source owner confirms access and intended targets. |
| Silver | Check grain, key normalization, event order, ties, late updates, joins and conflicting definitions. Distinguish snapshots from deltas. | Domain owner defines winners, rejects and key migrations. |
| Gold and BI | Reconcile signs, grain, relationships, measures and refresh boundaries across workspaces. | Business owner accepts parity, tolerances and affected history. |
| Delivery | Trace parameters to actual reads and writes. Check trigger identity, stage bindings, retries, checkpoints and consumer visibility. | Platform owner confirms authority and recovery. |

Keep one authoritative owner per property. Prefer editing a native item when a second file only repeats it. Preserve runtime configuration that controls execution, release mapping, selection or durable state. Verify generator ownership before recommending direct edits.

A single notebook pipeline can own identity, scheduling or recovery. Check these before removing it. For utility notebooks distinguish reusable behavior from hidden execution order. Compare native SQL, shared code and managed views against real refresh and failure requirements.

Never infer permission to delete from absence. Test a prior row missing from the batch and an old spelling of a current key separately. Identify who authorizes retention, destructive writes and restoration. Flag gaps in observed runtime evidence.
