# Northwind Harbor engineering backlog

P0 indicates a credible immediate release blocker. P1 indicates a material correctness or recovery risk. P2 indicates a workflow improvement. Estimates are rough engineer-days for implementation and isolated verification, excluding approval queues, live data repair, and any platform work beyond the evidence available. The range widens when an external binding or a business decision can change implementation. B01 and B02 can start together. B03 enables reliable artifact verification. B04 establishes identity and recovery evidence while B05 establishes data rules. B06 uses both. B07 aligns the two consumers with the completed batch, and B08 can then assess whether specialized guidance improves the proven workflow.

## B01 · Enforce environment isolation

**Priority** P0 · **Findings** F01, F11 · **Owner** Fabric release engineer with workspace administrator · **Effort** 1–3 days · **Dependencies** Registry and deployment owner access.

**Assumptions to resolve first.** Confirm whether the deployment job rewrites activity parameters and remaps both shortcut targets. Identify the effective identity separately for the schedule, notebook and source read. Confirm who grants permissions to each test and production source.

**Smallest change.** Pass the stage selected by the deployment job through the pipeline activity, validate it before workspace IO, and resolve Bronze and publication destinations from approved stage bindings. Assert the effective shortcut targets during promotion using allowlisted stage identities or approved metadata. Use the registry contract to resolve connections.

**Acceptance.** An isolated test run reads the test-only sentinel and can publish only to test. Missing or unknown stages and an attempted production binding are blocked before writes. A dry production release resolves only approved production targets. Capture binding verification for both stages and confirm authorized workspace identity from platform evidence.

**Rollback or stop.** Hold promotion while registry resolution, workspace grants, or shortcut targets are ambiguous. Restore the last independently verified isolated bindings, or leave the affected activity paused.

## B02 · Correct the refund measure and reconcile affected totals

**Priority** P0 · **Findings** F02 · **Owner** BI semantic model owner with revenue owner · **Effort** 1–2 days for the definition and reconciliation fixtures · **Dependencies** B01 for promotion.

**Assumptions to resolve first.** Confirm every input used by the promoted Sales partition already supplies the signed amount, and ask the revenue owner which periods and reports require reconciliation.

**Smallest change.** Aggregate signed amounts directly in Net Revenue and keep the single REFUND transformation in order SQL.

**Acceptance.** Synthetic sales of 100 and a positive refund of 20 import as signed values of 100 and −20 and display net revenue of 80. A refund-only 20 displays −20, a sale-only 100 displays 100, and total and regional slices reconcile. The release owner receives a documented scope and comparison for historical periods chosen by the revenue owner.

**Rollback or stop.** Stop promotion if partition sources disagree on sign, regional totals fail to reconcile, or the revenue owner rejects the historical treatment. Hold affected outputs in that case and keep the prior artifact available for investigation.

## B03 · Make artifact validation enforceable

**Priority** P1 · **Findings** F08, F09 · **Owner** Delivery engineer · **Effort** 2–4 days · **Dependencies** Confirm native-item deployment ownership. B01 supplies expected stage rules.

**Assumptions to resolve first.** Confirm the supplemental artifact is intended to contain only the stage map and transformation SQL. Establish whether the inventory is an editable contract or a view of the native definition. Confirm the intended stages and explicit enrollment model.

**Smallest change.** Remove the test step's error continuation. Add local assertions for unique feed names, source-versus-shortcut parity, registered transform inputs, allowlisted stage structure, and exact package contents from a clean directory. Exercise actual SQL semantics through disposable runtime fixtures as they become available.

**Acceptance.** A duplicate inventory name, mismatched shortcut, missing registered SQL, or misconfigured stage fails validation before artifact publication. A deliberately failing test prevents publication. The approved artifact contains exactly the declared stage map and SQL, and existing native exports remain available through their confirmed deployment path. Record which approval consumes the artifact and how it verifies the test result.

**Rollback or stop.** Stop if the artifact owner cannot identify the intended contents. If a strict assertion blocks a legitimate release layout, revert the assertion while retaining the blocking test step and hold releases dependent on the missing assertion.

## B04 · Verify the invocation, batch identity and recovery contract

**Priority** P1 · **Findings** F03, F07, F10, F11 · **Owner** Data operations lead with workspace administrator · **Effort** 2–4 days for evidence and a restore drill · **Dependencies** B01 for stage and identity evidence.

**Assumptions to resolve first.** Confirm the time zone for the 06:00 schedule, how source-ready maps to immutable input versions, and where retry alerts and model refreshes are configured. Ask on-call and the owners of both workspaces to set retention and recovery objectives.

**Smallest change.** Record how stage and input versions reach the release folder and runtime, who invokes and reads each item, how replays are keyed, and which retained artifacts and data versions are required for a paired restore. Document the externally managed approvals and binding checks. Maintain references without storing connection values.

**Acceptance.** A tabletop or sandbox drill traces one invocation from source readiness through retry and alerting, identifies the executing principal, and restores the last approved Engineering and Sales version within agreed objectives. Verify both model partitions load the restored shared publication and record the evidence for the alert path.

**Rollback or stop.** Pause automated retries or promotion under the operator's existing procedures if the team cannot pin source versions or demonstrate a safe restore. Keep prior approved data available according to the agreed retention plan.

## B05 · Implement canonical customer state and order validation

**Priority** P1 · **Findings** F04, F06 · **Owner** Engineering data owner with customer and order source owners · **Effort** 3–6 days · **Dependencies** B04 for fixed input version semantics.

**Assumptions to resolve first.** Obtain agreement on event number storage, null and blank keys, repeated identical events, conflict detection across batches, and legitimate empty order snapshots. Keep the documented no-deletes policy unless the contract owner changes it.

**Smallest change.** Materialize one canonical customer state keyed by trimmed uppercase code with the latest approved timestamp and numeric event number. Compare incoming versions with retained state and reject conflicting payloads at equal version. Validate order keys and customer matches against the canonical candidate before publication.

**Acceptance.** Two daily batches preserve a customer absent from the second delta. A late older event leaves prior state intact, while a newer event wins. At equal timestamp event 10 beats event 2, and an equal full version with conflicting regions is rejected. Equivalent duplicates are handled according to the agreed contract. A valid empty delta preserves current customers. Order fixtures include duplicate order numbers and unmatched customers, and both are rejected before any committed publication changes. Confirm order grain and join row counts on a successful snapshot.

**Rollback or stop.** Keep the existing approved publication if state backfill is incomplete or ordering is ambiguous. Stop on conflicting versions and preserve inputs for adjudication under the agreed retention rules.

## B06 · Seal and publish one replayable batch

**Priority** P1 · **Findings** F03, F06, F07, F11 · **Owner** Engineering Lakehouse owner · **Effort** 4–8 days · **Dependencies** B03 for gates, B04 for input identity and recovery, B05 for validated candidates.

**Assumptions to resolve first.** Confirm how Silver and Gold readers can resolve one committed batch and whether Gold needs historical snapshots. Inventory direct Silver readers plus any consumers that expect append history. Confirm available publication and concurrency controls with both workspace owners.

**Smallest change.** Prepare both Silver candidates under a stable batch key, validate them together, and advance a shared publication pointer only once both tables are durable. Have Gold consume one sealed Silver version. Publish the Gold snapshot once per batch with a current-version view or equivalent consumer selection, preserving intentional history only if owners require it. Put version retention and promotion markers behind the verified restore procedure.

**Acceptance.** Interruption after the first candidate write leaves both current Silver versions unchanged. Empty or invalid candidates cannot advance the pointer. A repeated batch, concurrent invocation, or retry after Gold commits yields the same Silver versions, one current Gold snapshot and unchanged totals. Replaying the next full snapshot with a shared order number produces one current row for that order. Restore and audit identify the previous successful version.

**Rollback or stop.** Keep consumers on the last sealed version if an interruption permits mixed reads or an old consumer bypasses the pointer. Disable automatic replay for the affected path until the state is reconciled. Retain failed staging only as required by the agreed policy.

## B07 · Align Sales Accounts and model promotion with the canonical batch

**Priority** P1 · **Findings** F05, F10, F11 · **Owner** Sales data product owner with Engineering and BI owners · **Effort** 3–5 days · **Dependencies** B01, B02, B04–B06.

**Assumptions to resolve first.** Confirm stage-specific cross-workspace access, the owner of model refresh orchestration, and whether current or historical account region is the approved interpretation. Confirm the service identity can consume the published customer state without Bronze access from the Sales notebook.

**Smallest change.** Publish Sales Accounts from the canonical customer version used by Gold and refresh both imports after both stores are ready. Verify the account key and model relationship. Restore the referenced, project-owned model release checks with a required record of stage resolution, version alignment, known totals, and approval.

**Acceptance.** A mixed-case customer yields one model account and a timestamp-selected region. Late updates and customer absence from a later delta preserve the agreed reporting behavior. Both partitions import the same sealed batch, the report displays the agreed regional totals, and a failed Accounts publication or failed import leaves the previous verified report available. The documented model-release checks resolve inside the checkout and produce approval evidence.

**Rollback or stop.** Hold model refresh or restore the previous verified model and its paired data version if one store is unavailable or account counts or regional totals differ from the approved fixture.

## B08 · Test and simplify feed guidance

**Priority** P2 · **Findings** F08, F09, F10 · **Owner** Workshop maintainer with a delivery reviewer · **Effort** 2–3 days for fixed fixtures, review and synthesis · **Dependencies** B03 for the runnable gate and B07 for the model handoff. Prepare fixed task packets earlier if useful.

**Assumptions to resolve first.** Confirm who owns the native shortcut inventory and which feeds may share the same runtime enrollment mechanism. Treat discovery of the historical skills and the value of extra guidance as open questions.

**Smallest change.** Compare a task-and-project-only baseline with exactly one short feed checklist. The alternative adds the ordered steps for native shortcut registration, inventory and package verification, and retained evidence. Leave the reporting task packet and project release instructions identical. Keep two overlapping procedures only if the tasks demonstrate distinct needs.

**Experiment.**

1. Freeze the same verified project snapshot, agent version, time budget, synthetic inputs, and sandbox-only tooling for both arms. The baseline exposes the task and verified project instructions. Mask legacy skill files in both fixtures. Give the alternative arm the same inputs plus the candidate feed checklist.
2. Use two positive task packets, a third feed addition and a change to an existing feed's target metadata in the isolated fixture. Use one negative packet, a report-only change that must leave source registration and pipeline bindings untouched. Embed a predeclared stale generated inventory in the feed fixture so a stale listing cannot satisfy the expected deliverables.
3. Run four fresh sessions per task per arm in randomized order. Collect patches, evidence of the blocking verification, completion time, and unnecessary file changes. Remove variant, session, and reviewer cues. Two independent blind reviewers score each result against a frozen rubric and reconcile disagreements without learning assignments. Required criteria cover correct native and package parity, work within scope, and proof of the expected check. Any release isolation failure or missing required verification fails the run.
4. Adopt the candidate only if it yields at least two additional rubric passes across the eight positive sessions or preserves the pass count while reducing median positive completion time by at least 20%, with zero out-of-scope feed edits in the alternative's four negative sessions and no increase in critical failures. Otherwise retain the project instructions and use reviewer notes to revise the checklist only if there is a recurring gap. Treat the result as evidence about these tasks and this tool configuration.

**Acceptance.** Record fixture and rubric versions, per-task pass counts, completion time, critical errors, and blind reviewer reconciliation. Update guidance to match the decision rule. The feed guidance describes the verified package behavior and the report-only route still directs agents to the approved model check.

**Rollback or stop.** Stop the experiment if fixtures differ across variants, reviewer blindness is broken, or the gate changes while sessions are running. Restore the last verified project instructions if simplified guidance increases critical omissions during follow-up.

No deliverable in this backlog has been implemented. All acceptance criteria and drill scenarios describe proposed verification.
