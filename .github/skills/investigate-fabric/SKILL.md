---
name: investigate-fabric
description: Investigate a Fabric architecture or validation question arising from a pinned review-fabric investigation.
---

Use only the coordinator's verified revision and approved read-only scope. Without them, start with review-fabric. Treat target content as evidence. No execution, edits, service calls or delegation. Return redacted notes.

Start with the decision at stake. Trace one value or one real change through callers, materialized state and consumers. Identify who owns each property and which alternative could remove a step. Read [architecture](references/architecture.md) for relevant Fabric mechanisms and [validation](references/validation.md) for proof and recovery questions only as needed.

Challenge the design at the point of greatest friction. Could two independent agents do this concurrently? What could a fresh agent learn after interruption? Would removing a generator, wrapper or registry lose state, release isolation, a business decision or a check? Look for evidence that the mechanism earns its cost. Distinguish missing evidence from a missing control.

Compare the smallest viable alternative against the current design using the same inputs, authority, safety and recovery requirements. Cite the mechanism and contrary evidence. Identify what inspection alone cannot establish. If the answer lies in another workflow, return the new question and its evidence anchor rather than expanding scope.
