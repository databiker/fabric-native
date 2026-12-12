# Fabric Native

Point an approved coding agent at a local Fabric checkout. Get an architecture map, a recommendation on what to fix first, and a proposed engineering backlog with evidence and acceptance tests.

[See Sol’s report](experiments/005/report.md) · [Read the backlog](experiments/005/backlog.md) · [Compare with the hidden answer key](experiments/005/README.md)

## Run your first review

Keep Fabric Native and the target in separate folders. From Fabric Native, use Python 3.10+ and choose a new private output directory outside both checkouts.

```sh
python -I -B tools/audit.py "../target-repo" --prepare "../first-review"
```

1. The command writes `inventory.json` and `instructions.md` and prints a prompt. It reads files locally without executing the target or contacting a service.
2. Give that prompt to your approved coding agent with access to the target and review folder. The agent reads source files, traces a change and a failure, checks which safeguards exist, and writes two documents. The command alone does not launch an agent.
3. Open **report.md** for the recommendation, diagram, evidence and unknowns. Open **backlog.md** for ordered work items, suggested owners, dependencies, tests and rollback conditions. Verify the top finding with the owner before scheduling work. No tickets are filed and no code is changed.

Keep private paths, code, findings and prompts inside your approved environment. To skip the scanner, give the agent just the [instructions](.github/skills/review-fabric/SKILL.md) and target. That is how we ran the [blind trial](experiments/005/README.md).

## What the review covers

| Audit | Question | Details |
| --- | --- | --- |
| Architecture | Which artifact owns each decision? | [Trace a change](docs/compare.md) and [check decision owners](docs/decisions.md#decision-register) |
| Workshop | What can an agent safely stop doing? | [Compare skills](docs/review.md#skill-overlap-audit) |
| Validation | Would the checks prevent a bad release? | [Test a defect](docs/review.md#validation-audit) |
| Experiments | Would less guidance work as well? | [Run a blind comparison](docs/review.md#experiment-baseline) |

The review covers repository evidence. For deployed configuration, access and operational signals, consider [Fabric Architecture Review](https://github.com/microsoft/fabric-architecture-review) separately. See [when to reuse existing tools](docs/review.md#related-projects).

## What we learned

In the [Sol trial](experiments/004/README.md), all four solutions passed all 15 common cases. Two removed an existing customer absent from the incoming data. Two kept a duplicate spelling of another customer. The data owner needs to decide what absence means before an agent changes write behavior.

Earlier experiments cover [duplicate registration](experiments/001/README.md), [Silver authoring guidance](experiments/002/README.md) and [a project-only baseline](experiments/003/README.md).

## Run it locally

The [synthetic example](work-orders/001.md) uses two [Bronze shortcuts](fabric/Bronze.Lakehouse/shortcuts.metadata.json), [shared SQL](silver/transformations), and [one notebook](fabric/ExecuteSilver.Notebook/notebook-content.py). Run these commands in a trusted checkout.

```sh
python demo.py
python -m unittest -v
python -I -B tools/validation_audit.py
python build.py
```

The demo saves both passes under `runs/`. The audit injects five defects into temporary copies. The build packages the notebook under `dist/`. Local checks use SQLite. [Sandbox instructions](docs/sandbox.md) cover the remaining Fabric checks.

[Successful run](examples/success/manifest.json) · [Rejected run](examples/rejected/manifest.json) · [Shortcut comparison](docs/review.md#compare-two-shortcut-files) · [PR checklist](.github/pull_request_template.md)
