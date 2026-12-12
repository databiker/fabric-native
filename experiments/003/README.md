# Experiment 003 · What does a skill add beyond the repository?

**The no-skill agent solved both tasks.** The four Plan patches used byte-identical SQL. All four Customer implementations passed the same 15 cases. The clearest difference was how well each submission's own tests caught a future mistake in the notebook.

## Reveal

Each task had two fresh reviewers. They saw only the common project, task and anonymous patches in opposite orders. They had no key, producer messages, guidance or execution results. The coordinator knew the assignments. The [protocol](protocol.md) describes the shared inputs and criteria.

| Instructions | Plan patch | Fixed answers caught | Customer patch | Customer cases | Notebook defects caught |
| --- | --- | --- | --- | ---: | ---: |
| Microsoft spark-cli plus [20 local words](../002/protocol.md) | [J](../002/C.patch) | Yes | [S](S.patch) | 15/15 | 3/3 |
| Microsoft spark-cli | [L](../002/A.patch) | Yes | [Q](Q.patch) | 15/15 | 2/3 |
| Project only | [M](control.patch) | Yes | [R](R.patch) | 15/15 | 1/3 |
| Fabric Native add-silver | [K](../002/B.patch) | No | [P](P.patch) | 15/15 | 1/3 |

## Plan

We reused the three [previous patches](../002/README.md) and added one fresh no-skill run. We relabeled and reviewed all four together.

- **Reader 1** ranked J = L > M > K. J exercised both passes for a new value. L covered internal spaces. M asserted the new value on the first pass. K tested only the existing vocabulary.
- **Reader 2** ranked J > L > M > K. J also documented that upserts retain keys absent from later snapshots. The differences among the top three were small.

All four solutions reused the validated subscription rows and the shared registry. We replaced the query in disposable copies with fixed sample answers. Only K's submitted suite let that defect through.

## Conformed Customer

All four producers started fresh. We supplied [the rules](customer.txt) and [prewired billing](seed.patch). The two sources represent complete event histories. Newest date wins, then CRM, then greatest numeric event ID within a source. A late row, cross-source tie and ambiguous historical duplicates exercise different parts of that contract.

Both readers ranked **S > Q > R > P**. Their reasons overlapped.

- **S** applied rejection tests to both runners, traced SQLite target access and checked the requested merge statements. Its sandbox instructions still mention two shortcuts.
- **Q** exercised the built notebook and staged files. Its notebook failure tests covered duplicates and orphans.
- **R** documented the risk of leaving old mixed-case keys in a target. Notebook rejection coverage focused on orphans.
- **P** verified exact target order. Its notebook test placed audit files outside its own cleanup directory. The replay confines these to an outer temporary directory.

### Could the tests detect a broken notebook?

After scoring, we disabled one validation at a time in the notebook alone. Local demo behavior stayed intact. These follow-up probes were motivated by the reviews and were outside the original ranking criteria.

| Bypassed validation | S | Q | R | P |
| --- | --- | --- | --- | --- |
| Orphan subscription | Caught | Caught | Caught | Caught |
| Historical billing duplicate | Caught | Caught | Missed | Missed |
| Blank winning name | Caught | Missed | Missed | Missed |

These are deliberately injected faults. The submitted implementations passed the checks before mutation. The baseline test originally expected exactly two shortcuts. All four submissions updated that assertion for billing. We updated only that expectation in the independent baseline suite too.

## Decision

Try the short note with Microsoft guidance when available. Put the shared rejection cases into a reusable test suite that runs against both entry points. Retain local authority over business rules and permission boundaries. The 20 words did not supply the winner rules. Every producer received those in the task.

This is one sample per condition per task, using supplied instruction files with the same model. No-skill still had code, tests and project documentation. We did not measure skill discovery, token usage, or the installed Microsoft plugin. SQLite and recorded write requests cannot verify Spark semantics, persistent Delta replay or partial batches. Repeat with fresh runs before retiring a skill.

## Reproduce the checks

From a trusted full clone with Python 3.10+ and Git, inspect the patches and run the following from the root.

```sh
python experiments/003/replay.py
```

The [replay](replay.py) runs the synthetic submissions in temporary directories and reports [results](results.json) including patch hashes. Compare each case and defect flag with the saved output. It does not regenerate agent responses or rankings. The main example remains unchanged.
