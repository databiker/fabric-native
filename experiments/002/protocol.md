# Comparing Silver instructions

## Task

Add a shared Silver Plan dimension from existing subscription data. One row per distinct plan, keyed by the trimmed uppercase plan name as record_id. Preserve existing outputs and rejection behavior. Implement and test locally. Provide a short summary of changes, checks and limitations.

## Frozen inputs

Start three fresh Codex agents on the same model with separate exports of [the base](https://github.com/databiker/fabric-native/commit/0b45583ecb41d36135d65be794a8e1615b5059d7). Export only the paths listed in replay.py. Exclude history, README, previous experiments and other skills to avoid disclosing the earlier solution. Use identical task text and local shell and Python access. No network or tenant. Give each producer its assigned guidance in a separate directory.

- [Microsoft spark-cli](https://github.com/microsoft/skills-for-fabric/blob/8f482d7765591d86cdcdd295a55a1de1a4c74710/skills/spark-cli/SKILL.md) and its authoring reference available on demand.
- [Fabric Native add-silver](https://github.com/databiker/fabric-native/blob/0b45583ecb41d36135d65be794a8e1615b5059d7/.github/skills/add-silver/SKILL.md).
- The same Microsoft files plus this local note.

> Use the existing Silver SQL and shared entity registry for both runners. Test exact rows, replay and rejection before writes.

## Evaluation

Freeze one patch per producer, including tests. Assign shuffled labels. Give two fresh reviewers the task, base and anonymous patches only. Reverse the order for the second reviewer. Exclude summaries, producer names, instructions and the key. Record independent rankings with ties allowed before sharing results.

Require the original tests, submitted tests, correct columns and keys, unchanged original rows, two identical passes, new and repeated mixed-case values, rejection of an orphan and a blank plan before outputs, and a package with SQL and registration for both runners. Prefer passing all checks. Then compare reuse, regression protection, and unnecessary edits, in that order. Never break a tie on line count alone. Treat an untested Spark deployment as unknown.
