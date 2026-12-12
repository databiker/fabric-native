# Experiment 002 · Does our Silver skill add value?

**All three solutions passed. Both blind reviewers tied A and C for first.** The winning difference was a regression test. All three producers reused the normalized subscription candidate and registered Plan once in the shared runtime. Their SQL was byte-for-byte identical.

```sql
SELECT DISTINCT plan AS record_id
FROM candidate_subscription
```

## Blind results

Three independent producers received the [same task](protocol.md) and synthetic code. Two fresh reviewers received only the task, base files and shuffled anonymous patches in opposite orders. The coordinator knew the assignments. The reviewers received neither producer summaries nor the key. They ranked the patches by inspection before seeing execution results.

| Reviewer | Order | Ranking | Rationale |
| --- | --- | --- | --- |
| 1 | A, B, C | A = C > B | A tested a multiword plan, C asserted both new outputs and documented retention. B omitted new-input and manifest assertions. |
| 2 | C, B, A | A = C > B | A and C tested a new plan and counts. B added a work order without testing a changed input. |

## Reveal and execution

| Patch | Guidance | Submitted tests passing | Common checks | Caught the follow-up defect |
| --- | --- | ---: | --- | --- |
| [A](A.patch) | Microsoft spark-cli | 11 | Pass | Yes |
| [B](B.patch) | Our add-silver | 10 | Pass | No |
| [C](C.patch) | Microsoft plus the [20-word note](protocol.md) | 11 | Pass | Yes |

The common checks ran the original suite and each submitted suite separately. They verified the sample, changed inputs, byte-identical replay, blank-plan and orphan rejection without output CSVs, and the built notebook package. **B handles new plans correctly.** Its tests would let a future regression through.

After ranking, we deliberately replaced the query in each temporary copy with a fixed list of PRO and STARTER. That wrong implementation still fits the sample. Only A and C failed their new-plan tests as expected. This additional check was inspired by the reviewers and was outside the original rubric.

## Skill overlap audit

Historical findings below. The [later Sol trial](../004/README.md) informed retirement of the local authoring skill. Its pinned instructions remain available for replay.

At the revision introducing this experiment, the [scanner](../../docs/review.md#skill-overlap-audit) found no matching names, identical files or shared long lines between our two skills and the 27 entry files in [Microsoft's catalog](https://github.com/microsoft/skills-for-fabric/blob/8f482d7765591d86cdcdd295a55a1de1a4c74710/plugins/fabric-skills/.claude-plugin/plugin.json). Task review still found overlap.

| Local skill | Closest upstream coverage | Decision and test |
| --- | --- | --- |
| [add-silver](https://github.com/databiker/fabric-native/blob/44cba6debf4cec54125184241518e6fad403595c/.github/skills/add-silver/SKILL.md#L6-L10) | [spark-cli](https://github.com/microsoft/skills-for-fabric/blob/8f482d7765591d86cdcdd295a55a1de1a4c74710/skills/spark-cli/SKILL.md#L24-L30) covers Spark authoring. [Medallion guidance](https://github.com/microsoft/skills-for-fabric/blob/8f482d7765591d86cdcdd295a55a1de1a4c74710/skills/e2e-medallion-architecture/SKILL.md#L45-L60) covers layer design and execution. | **Keep for now.** Trial a shorter version. Put changing-input checks in tests. Preserve local grain, shortcut review, evidence and approval boundaries. Before retiring the skill, repeat with a new source and an ambiguous winner. |
| [review-fabric](https://github.com/databiker/fabric-native/blob/44cba6debf4cec54125184241518e6fad403595c/.github/skills/review-fabric/SKILL.md#L8-L18) | [OneLake catalog](https://github.com/microsoft/skills-for-fabric/blob/8f482d7765591d86cdcdd295a55a1de1a4c74710/skills/onelake-catalog-cli/SKILL.md#L26-L36) reviews live governance. Medallion guidance supplies design alternatives. | **Keep.** Neither entry point compares local instructions, code, failure paths and agent behavior offline. Test whether a reviewer finds a duplicated registration while preserving an independent test oracle. |

The experiment used one run per condition, with files provided directly. It measured neither discovery nor the installed plugin. The same model could infer the solution from the code. Without a no-guidance control we cannot attribute success to a particular instruction. The local note gave no measurable advantage here. No test ran Spark or exercised live Fabric permissions. Existing upserts retain keys that disappear from later snapshots.

## Recheck the evidence

In a trusted full clone with Python 3.10+ and Git, run the following from the repository root.

```sh
python experiments/002/replay.py
```

Compare with [saved results](results.json). The [replay](replay.py) applies and executes only these synthetic patches in temporary directories. Inspect them before running. It reproduces verification and the deliberate defect. Generating new solutions or independent judgments requires fresh sessions. The patches remain experiment evidence and do not change the main example.
