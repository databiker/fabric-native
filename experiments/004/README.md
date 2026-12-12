# Experiment 004 · Can Sol handle the same Customer change?

**Yes.** All four GPT-6.2 Sol submissions passed all 15 common cases. Each producer's tests caught all three deliberately broken notebook checks. Their handling of existing customers differed.

## Blind review and reveal

Two fresh Sol reviewers saw the common project, [task](../003/customer.txt) and anonymous diffs in opposite orders. Both ranked **W > Z > X > Y**. They considered correctness, both runners, safeguards, reuse, regression protection and scope. The coordinator knew the key. Neither reviewer saw producer notes, assigned instructions or execution results.

| Patch | Guidance | Submitted tests passed | Reviewers' observations |
| --- | --- | ---: | --- |
| [W](W.patch) | Microsoft spark-cli | 15 | Shared history, whitespace and ASCII checks, simulated snapshot replacement. An overwrite has wider effects than the original upsert. |
| [Z](Z.patch) | Project only | 14 | Shared normalization functions and simulated replay. Legacy case variants require a migration. |
| [X](X.patch) | Microsoft plus [20 local words](../002/protocol.md) | 14 | Tested a late arrival between applies. Deleted unmatched customers and accepted some invalid IDs. |
| [Y](Y.patch) | [Local add-silver](https://github.com/databiker/fabric-native/blob/44cba6debf4cec54125184241518e6fad403595c/.github/skills/add-silver/SKILL.md) | 14 | Rejected non-ASCII IDs. Recorded notebook write requests without checking the resulting target rows. |

## Why the top-ranked patch needs a decision

After the common checks, we seeded the local customer target with a legacy lowercase key, `c1`, and a customer absent from both feeds, `C88`. The incoming history contained `C1` and `C2`. We also tested a tab-only key and a non-ASCII key separately.

| Patch | Keys after retry | Tab alone | Non-ASCII |
| --- | --- | --- | --- |
| W | C1, C2 | Rejected | Rejected |
| Z | C1, C2, C88, c1 | Rejected | Rejected |
| X | C1, C2 | Accepted | Accepted |
| Y | C1, C2, C88, c1 | Accepted | Rejected |

W and X removed the obsolete spelling and also removed C88. Z and Y kept C88 and left two spellings of C1. The task supplied complete event histories but did not authorize a retention policy. The [decision register](../../docs/decisions.md#decision-register) separates key migration from deletion. No submitted patch was applied to the working example.

## Reproduce

Use a trusted full clone with Python 3.10+ and Git. Inspect the patches before running them.

```sh
python experiments/004/replay.py
```

Compare with [saved results](results.json). The replay imports the [previous harness](../003/replay.py), reconstructs the pinned base with its [billing seed](../003/seed.patch), and applies each frozen patch in a temporary folder. The submitted and deliberately broken notebook tests use the producer's fixtures. Common cases use the original fixtures because Y expanded its sample. W groups both sources in one query, so its duplicate probe restricts validation to CRM to bypass only billing. The other probes bypass blank-name and orphan checks.

We ran four fresh producers at Medium reasoning using the [same guidance files](../002/protocol.md) as before. The control received the project and task only. These are single observations. They establish neither model superiority nor the causal effect of instructions. The replay checks saved code and leaves the original blind rankings intact. SQLite, simulated notebook writes and packaging checks cannot verify real Spark, Delta or tenant permissions.

## Repository decision

Retire the experimental add-silver instructions from active discovery. Keep the [historical version](https://github.com/databiker/fabric-native/blob/44cba6debf4cec54125184241518e6fad403595c/.github/skills/add-silver/SKILL.md) for comparison. No-skill runs solved both example tasks. The [PR checklist](../../.github/pull_request_template.md), [Silver tests](../../test_demo.py) and [validation audit](../../docs/review.md#validation-audit) now carry the key safeguards. New-source onboarding was outside the trial. Reconsider if repeated project-only runs miss a required step that a test or shorter instruction cannot cover.
