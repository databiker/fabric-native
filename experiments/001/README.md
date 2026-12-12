# Experiment 001 · How many places must an agent register one entity?

**Result.** Adding a Plan entity took three file edits before and two after. Both versions returned PRO and STARTER. All three output files matched byte for byte across designs and retries. Both rejected an unknown customer before writing any outputs.

| Step | [Before](before.md) | [After](after.md) |
| --- | --- | --- |
| Author the query | Add plan.sql | Add the identical plan.sql |
| Register it | Change demo.py and the notebook | Change ENTITIES in the shared runtime |
| Check results | Compare exact rows, retry and inject an orphan | Same checks |

[Original skill](https://github.com/databiker/fabric-native/blob/d403ce9e2658dbd34b8b128ef382e20f9469975f/.github/skills/add-silver/SKILL.md) · [Change](https://github.com/databiker/fabric-native/commit/d3230106839d52d925664d00b17fce6b04aef2b3) · [Result hashes](results.json)

The instruction to edit both adapters made sense while the runners owned separate lists. Removing that sentence alone could have left one runner behind. The shared runtime already ships with both adapters, so it can own execution order. The independent test still names the expected entities to catch accidental omissions.

## Reproduce

In a full clone of Fabric Native with Python 3.10+ and Git, run the following from the project root.

```sh
python experiments/001/replay.py
```

The script materializes two pinned revisions in temporary directories, checks the saved reports, runs the original suites, applies the same synthetic request, packages both notebooks and compares the local outputs. It exercises the two trusted example revisions only. No target repository is executed. File counts cover the example change to an existing source and exclude tests and documentation common to both variants.

**Limits.** This is a scripted edit comparison. It measures editing surface, not agent success rates or Spark behavior. A new source would require fixture and loader work. Reconsider the shared list if the runners need independent execution order. Reject the change if a runner skips a required entity, accepts the orphan or produces different rows.
