# Validation

Follow each important invariant into a test, a runtime check and the release gate. Identify what can still be written, promoted or seen by a consumer on failure. Distinguish code inspection, local execution, simulated writes and live verification.

- Trace a conflicting event, missing customer or duplicate key. Check rejection before any externally visible write.
- Compare a new input with the original sample. Check exact outputs, not just counts or syntax. Preserve an independent expectation that detects omissions even when generated files agree.
- Follow a retry after a partial write and after a successful commit with a lost acknowledgement. Check input identity and whether totals change.
- Track a failing test to the publish step. Distinguish preparing an artifact from deploying it. Verify stage selection and execution identity before proposing a release.

Propose the smallest deliberate defect that should break a named assertion. Describe a disposable copy, synthetic inputs, expected failure and evidence of no side effects. A broken setup is inconclusive. Do not run mutations during a read-only review.
