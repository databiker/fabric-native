# Review a Fabric repository from a separate checkout

Keep Fabric Native alongside the target in an approved environment. You can start with a terminal and Python 3.10+. No installation in the target, network service, API key or Fabric connection is needed for the scan.

## 1 · Inspect the target

From the root of Fabric Native, replace the second path with the repository to review.

```sh
python -I -B tools/audit.py "../target-repo"
python -I -B tools/audit.py "../target-repo" --json
```

The first command prints review questions and evidence locations. The second includes the file inventory. Output goes to the terminal. To preserve a report, redirect it to a private location outside both repositories. Paths and filenames can be sensitive. Keep work code, results, links, identifiers and prompts inside the approved environment.

## 2 · Ask the agent to trace a change

Open both folders in an approved agent environment. Explicitly point the agent to the review file so skill auto-discovery is unnecessary.

> Read fabric-native/.github/skills/review-fabric/SKILL.md and use it to review the adjacent target repository. Follow the task of adding a Bronze source that feeds a shared Silver dimension. Show me where the agent has to express the same decision more than once, which safeguards are valuable, and the smallest experiment that could disprove your recommendation. Read only. Keep all results here.

For a narrower review, replace the task with one question.

- **Product.** Does our configuration describe something that varies at runtime, or does it just repeat what the agent could edit directly?
- **Workshop.** Which step in the Silver skill compensates for a missing check or a duplicate registration? What fails if we remove it?
- **Factory.** Where would an interrupted run restart? Which side effects could repeat, and what prevents that?

## 3 · Separate evidence from judgment

| The scanner observes | The reviewer still needs to establish |
| --- | --- |
| A native OneLake shortcut and another JSON record have the same destination path, name, workspace, item and target path | Whether both are hand-edited, whether one is generated, and who owns environment mapping |
| Two Python files contain the same ordered sequence of at least two SQL file stems | Whether each list controls execution or one is an independent expectation |
| A skill lacks a simple trigger, repeats a long line elsewhere or references a missing local file | Whether discovery or task completion suffers and what must stay for safety |
| A pipeline has one top-level notebook activity | Whether it provides retries, an operational boundary, parameters or a shared entry point |

A skill reference next to a finding is a clue. Read it before claiming a dependency. A scheduling configuration with no matching native record is deliberately left alone. Distinct schemas, generated code and indirect references can escape these checks.

The scanner recognizes standard shortcut and pipeline JSON filenames, Python sources, SQL filenames, common agent instruction files and skills. It inventories other notebook formats, TMDL and common CI filenames without evaluating their behavior. It does not resolve lineage, parse Spark SQL, validate permissions, inspect live runs or infer skill effectiveness. It skips links, files over 2 MiB, common build and dependency folders and saved example input snapshots. It scans working files, including untracked ones. Use a local, stable, trusted filesystem checkout. The scanner never calls a model or executes target code.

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
