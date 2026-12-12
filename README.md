# Fabric Native

**What does an agent need to know that it cannot safely infer from the repository?**

Review one real Fabric change alongside the instructions, tools and automation that produced it. Start with a task you understand. Follow it from source to consumer, identify one avoidable step or missing safeguard, and test the smallest change.

## Choose a review

| Audit | Question | Start here |
| --- | --- | --- |
| Architecture | Does configuration carry runtime policy or repeat a native artifact? | [Trace a change](docs/compare.md) and [check decision owners](docs/decisions.md#decision-register) |
| Workshop | Which skills and instructions improve the result? | [Compare skills](docs/review.md#skill-overlap-audit) |
| Validation | Would the existing checks catch a plausible mistake? | [Test a defect](docs/review.md#validation-audit) |
| Experiments | What happens when the agent gets only the task and repository? | [Run a blind comparison](docs/review.md#experiment-baseline) |

## Review another repository

From this checkout, run the read-only scanner with Python 3.10+ and the path to an adjacent checkout.

```sh
python -I -B tools/audit.py "../target-repo"
```

The [scanner](tools/audit.py) inspects local files without running the target. Keep work code, prompts, results and identifiers inside your approved environment. Follow the [30-minute review](docs/review.md) or give your approved agent this prompt.

> Use the [review instructions](.github/skills/review-fabric/SKILL.md) to trace one recently completed Bronze-to-Silver change. Identify one decision that needs an owner, one safeguard to preserve, and the smallest experiment that could disprove your recommendation. Cite the files. Keep the review read-only.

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
