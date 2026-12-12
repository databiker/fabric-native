# Review a Fabric repository from a separate checkout

Keep Fabric Native alongside the target in an approved environment. You can start with a terminal and Python 3.10+. No installation in the target, network service, API key or Fabric connection is needed for the scan.

## Full review from one path

Use [the first review command](../README.md#run-your-first-review). The target stays read-only. The new folder must have an existing parent and must be outside both repositories. Inventory includes recognized files, unresolved references and review leads. A report includes recommendations and a dependency diagram. The backlog groups related findings and gives each item a testable outcome. An agent is needed to produce the last two files. If your agent cannot write files, ask for the same sections inline.

Check that each material finding names the relevant path and line, that every proposed fix traces to a finding, and that dependencies can be completed in order. Validate identities, workspace bindings and runtime behavior separately. Treat unknowns as questions. If the agent has access only to the inventory, stop at triage. Source inspection is needed for a full assessment.

## First 30 minutes for a narrower review

Pick one recently completed change with a known outcome. Keep the outcome hidden until the agent has made its recommendation. Use the same task if you repeat the review.

- **5 minutes** · Choose a Bronze source feeding a shared Silver dimension. Identify the base and proposed revisions. Use separate local checkouts if available.
- **15 minutes** · Run the scan and prompt below. Trace one change through the product, agent instructions and execution path. Use the [Fabric decision checks](decisions.md#6--what-could-change-the-recommendation) only where relevant.
- **10 minutes** · Compare with the actual diff and test evidence. Record one thing to keep, one change worth testing and what would make you reject it. If evidence is missing, record the question instead.

## 1 · Inspect the target

From the root of Fabric Native, replace the second path with the repository to review.

```sh
python -I -B tools/audit.py "../target-repo"
python -I -B tools/audit.py "../target-repo" --json
```

The first command prints review questions and evidence locations. The second includes the file inventory. Output goes to the terminal. To preserve a report, redirect it to a private location outside both repositories. Paths and filenames can be sensitive. Keep work code, results, links, identifiers and prompts inside the approved environment.

### Compare two shortcut files

For a Bronze change, point this command at the complete files for **the same lakehouse** in the approved base and proposed checkouts. Replace the example paths.

```sh
python -I -B tools/shortcut_diff.py "../base/Bronze.Lakehouse/shortcuts.metadata.json" "../proposed/Bronze.Lakehouse/shortcuts.metadata.json"
```

The comparison matches exact destination path and name. It ignores array order and reports a rename as a removal and addition. Output includes destination names and paths. It omits target values. Keep it local.

| Exit | Meaning |
| --- | --- |
| 0 | Unchanged or additions only. Check intended targets, access and stage mapping. |
| 1 | A removal or changed definition needs review. Inspect the actual diff before sync. |
| 2 | Comparison unavailable. Check for missing files, malformed input or duplicate destinations. Investigate a deleted file explicitly. |

This is a structural comparison. It cannot validate the Fabric schema, resolve variable values or see workspace drift. Compare the live shortcut set with the proposed set before promotion. A new shortcut in the workspace alone could be missing from both files.

## 2 · Ask the agent to trace a change

Open both folders in an approved agent environment. Explicitly point the agent to the review file so skill auto-discovery is unnecessary.

> Read fabric-native/.github/skills/review-fabric/SKILL.md and use it to review the adjacent target repository. Follow the task of adding a Bronze source that feeds a shared Silver dimension. Show me where the agent has to express the same decision more than once, which safeguards are valuable, and the smallest experiment that could disprove your recommendation. Read only. Keep all results here.

For a narrower review, replace the task with one question.

- **Product.** Does our configuration describe something that varies at runtime, or does it just repeat what the agent could edit directly?
- **Workshop.** Which step in the authoring instructions compensates for a missing check or a duplicate registration? What fails if we remove it?
- **Factory.** Where would an interrupted run restart? Which side effects could repeat, and what prevents that?

## 3 · Separate evidence from judgment

| The scanner observes | The reviewer still needs to establish |
| --- | --- |
| A native OneLake shortcut and another JSON record have the same destination path, name, workspace, item and target path | Whether both are hand-edited, whether one is generated, and who owns environment mapping |
| Two Python files contain the same ordered sequence of at least two SQL file stems | Whether each list controls execution or one is an independent expectation |
| A skill lacks a simple trigger, repeats a long line elsewhere or references a missing local file | Whether discovery or task completion suffers and what must stay for safety |
| A pipeline has one top-level notebook activity | Whether the effective identity, lakehouse binding, retry behavior and callers survive a move to a direct schedule |

For example, this project's [comparison harness](../experiments/003/replay.py) and [runtime](../silver/shared/runtime.py) both name customer and subscription. Keep the independent expectations in the harness. Reading them from the runtime could hide an accidental omission.

A skill reference next to a finding is a clue. Read it before claiming a dependency. A scheduling configuration with no matching native record is deliberately left alone. Distinct schemas, generated code and indirect references can escape these checks.

The scanner resolves two kinds of local references when available. It matches a top-level notebook activity ID to a unique item logical ID in a .platform file and a report byPath reference to a model folder containing .platform. These are static matches. Nested orchestration, cross-workspace bindings and dynamic paths need inspection. Markdown contracts and runbooks also need a manual read.

The scanner recognizes standard shortcut and pipeline JSON filenames, Python sources, SQL filenames, common agent instruction files and skills. It inventories other notebook formats, TMDL and common CI filenames without evaluating their behavior. It does not resolve lineage, parse Spark SQL, validate permissions, inspect live runs or infer skill effectiveness. It skips links, files over 2 MiB, common build and dependency folders and saved example input snapshots. It scans working files, including untracked ones. Use a local, stable, trusted filesystem checkout. The scanner never calls a model or executes target code.

## Validation audit

Start read-only. Trace one failure from input through the actual write path. Name the check, where it runs and what must remain unchanged. Cite the relevant test. Mark coverage unverified when the evidence ends at a mock, dry run or different adapter.

For an executable example, run the following from a trusted Fabric Native checkout.

```sh
python -I -B tools/validation_audit.py
```

The [audit](../tools/validation_audit.py) only runs the bundled synthetic Silver suite. It takes no target argument. It first checks the unmodified suite, then changes one behavior at a time in temporary copies. It reverses event order, bypasses orphan and blank-name checks, deletes prior customers in SQLite and adds a deletion clause to generated merge SQL. That last check examines text. Verify actual writes in a disposable Fabric sandbox.

- **Caught** means the intended assertion failed with the defect present.
- **Missed** means the test still passed. Capture the smallest failing example and strengthen the test.
- **Inconclusive** means the probe could not establish detection. Check for a stale mutation, skipped test or execution error.

The command returns nonzero if the baseline fails or any defect escapes or remains unverified. For another repository, propose a separate authorized experiment in a disposable environment with synthetic inputs. Never inject faults into the checkout under review. Record the baseline, fault, expected failure, observed result and any side effects. Recheck with the fault removed.

## Experiment baseline

Start every new agent comparison with the **task and project only**. Keep required safety rules and permissions fixed. Exclude optional skills, solution history and prior answers from the control. Count the examples, code and tests already in the project as context. A script-only experiment should record the unchanged implementation as its baseline.

Before adding a local skill, demonstrate the gap on that baseline. Try the relevant approved upstream capability and a simpler code or test change. Keep the smallest intervention that repeatedly improves the result without weakening safeguards. If no supplier covers the task, record that finding. Include a fresh-input case, a negative case and a prior target row. Repeat before claiming a reliable improvement.

## 4 · Test a proposed simplification

Work on copies after change approval. Use the same model, task, tools, input data and checks for both variants. Preserve the original. Pick an unexpected case before testing, such as an existing shortcut with the same name and a different target. Compare results without revealing which version produced each one.

| Record per attempt | Baseline | Candidate |
| --- | --- | --- |
| Correct artifact and expected rows | | |
| Unexpected case caught before writing | | |
| Second run and recovery outcome | | |
| Unrelated edits, retries, human corrections | | |
| Missing evidence or untested assumptions | | |

An easier edit that drops a safeguard fails the trial. Keep useful redundancy when evidence supports it. For a worked comparison, read [experiment 001](../experiments/001/README.md).

## Skill overlap audit

Use two local checkouts in the same approved environment. Point the second path at the specific catalog in use, such as the upstream skills folder. Record both revisions. Run from Fabric Native.

```sh
python -I -B tools/audit.py "../target-repo" --compare-skills "../skills-for-fabric/skills" --json
```

> Read the review-fabric instructions. Audit skill overlap in the target using the supplied catalog. For every local skill, show the closest alternative, what we'd lose by switching, what belongs in code, and your recommendation. Keep this review read-only.

1. Review both inventories and gaps. The scanner flags plain matching names, identical text and repeated body lines of nine or more words. It compares local pairs too. Repeated boilerplate can be harmless. Different wording can describe the same job.
2. Read the trigger, relevant instructions and linked requirements on both sides as evidence. For every local skill, identify the closest alternative by task, even with zero literal matches. Compare inputs, outputs, tools, write permissions, failure behavior and verification. Cite files and lines. If catalog access is missing, report that gap and defer replacement.
3. Record one row per skill. Include local task, alternative, shared steps, unique rules, action, evidence and smallest disconfirming test. **Keep** a distinct responsibility. **Simplify** when a short note or executable check can carry the local contract. **Combine** duplicate local paths. **Replace** when the alternative satisfies the contract. **Remove** only after checking callers and demonstrating no lost behavior.
4. Test consequential proposals on synthetic copies with approval. Include the [project-only baseline](#experiment-baseline). Give fresh producers the same task and vary one guidance set at a time. Shuffle anonymous diffs for independent reviewers. Record rankings before revealing the key. Verify outputs and negative cases independently. A tie on one task leaves other capabilities open.

See the [Silver comparison](../experiments/002/README.md) for a worked audit.

## Related projects

Choose the evidence source that answers the question. These optional projects run separately. Neither the scanner nor the blind trial installs them.

| Question | Starting point |
| --- | --- |
| What is deployed and how is it governed? | [Microsoft Fabric Architecture Review](https://github.com/microsoft/fabric-architecture-review) assesses an estate through architecture, governance, operations, reliability and security rules. It is an unsupported accelerator. Specify workspace scope and review permissions before use. |
| Which lakehouse, semantic model or workspace optimizations deserve attention? | [Microsoft’s Fabric Optimization Review sample](https://github.com/microsoft/gh-copilot-fabric-agents/blob/main/.github/skills/fabric-optimization-review/SKILL.md) covers storage, modeling, workspace and optimization recommendations. |
| How well does a general coding repo support agents? | [Harness Audit](https://github.com/wondelai/skills/tree/main/harness-audit) combines deterministic checks and qualitative review of instructions, tests and workflow. |
| How did a particular engineering instruction contribute to the Fabric change? | Trace the local task, code, checks, release path and consumer here. If independently authorized runtime evidence exists, reconcile it with the checkout. Keep conflicting evidence visible. |
