# Fabric Native

**What would we build differently if an agent were doing the work?**

Use this workshop to review a Microsoft Fabric repository alongside the instructions, tools and automation its agents rely on. Start with one real change. Look for work an agent could avoid, then test whether removing it preserves the outcome.

[Start a 30-minute review](docs/review.md) · [Compare shortcut files](docs/review.md#compare-two-shortcut-files) · [See the first experiment](experiments/001/README.md) · [Read the architecture decisions](docs/decisions.md)

## Try it

From this checkout, run the read-only scanner with Python 3.10+.

```sh
python -I -B tools/audit.py .
python -I -B tools/audit.py "../target-repo"
```

The first command reviews this project. Replace the example path in the second command. The [scanner](tools/audit.py) collects evidence locally. An agent using the [review skill](.github/skills/review-fabric/SKILL.md) can then trace the task and challenge the design. The scanner works on its own. No target code runs, and it prints its report locally. Keep internal findings in your approved environment.

## Can an upstream skill replace ours?

[Audit skill overlap](docs/review.md#skill-overlap-audit) across two local checkouts. In our [blind Silver trial](experiments/002/README.md), three producers independently wrote identical SQL. Only two test suites caught a deliberately broken version that hard-coded the sample answers.

In the [four-way comparison](experiments/003/README.md), the project-only agent solved both tasks. The hardest difference to spot was which tests would catch a broken notebook when the local demo still passed.

## What the first review changed

Our own Silver skill told the agent to register every new entity twice. Both runners needed the same execution order. We moved that list into their shared runtime, simplified the skill and tried adding one entity. **Three edited files became two.** The output rows, retry and rejection checks agreed. [Inspect the original finding and replay the comparison](experiments/001/README.md).

| Review | Start by asking |
| --- | --- |
| Product | Would a native artifact and shared code cover the same behavior? |
| Workshop | Which instructions help agents make better choices, and which compensate for unnecessary complexity? |
| Factory | Which operations need judgment, which have deterministic checks, and where can failures safely resume? |

## Architecture reference

[Compare one change manually](docs/compare.md) · [Run the synthetic example](#run-it-locally)

| Decision | Starting point | Evidence |
| --- | --- | --- |
| Bronze | Edit native shortcut definitions directly | Sample metadata with fictional IDs |
| Silver | Write business rules in SQL and share validation and writes | Local SQL tests and replay. Spark execution still needs a sandbox |
| Configuration | Keep settings that change at runtime | Design guidance with trade-offs |
| Gold, models and orchestration | Start with native definitions | Proposals for further trials |

Use the comparison guide inside your own environment. Keep private implementation details and findings there. Only public sources and synthetic examples belong here.

## Can one notebook serve two entities?

Follow [work order 001](work-orders/001.md) through two Bronze shortcuts, two SQL files and one shared Silver notebook. The example keeps the newest customer name when an older event arrives late. A subscription without a matching customer stops the batch.

[Successful run](examples/success/manifest.json) · [Rejected run](examples/rejected/manifest.json) · [Fabric setup](docs/sandbox.md)

## Run it locally

Use Python 3.10+ with SQLite window functions. No packages, cloud access or credentials are needed.

```sh
python demo.py
python -m unittest -v
python build.py
```

The first command prints a new directory under runs/. Compare the two output passes. The second runs the scanner and Silver tests. The third builds the notebook and its supporting files under dist/.

| Input | Decision | Result |
| --- | --- | --- |
| Four customer events | Latest date wins, then highest event ID | [Two customers](examples/success/2-customer.csv) |
| Three subscriptions | Normalize plan names and verify customer references | [Three subscriptions](examples/success/2-subscription.csv) |
| Retry of the same batch | Compare all values after a second upsert | Identical rows |
| An extra subscription for C9 | Stop before writing either table | [Failed validation](examples/rejected/manifest.json) |

## Review the actual change

1. [Bronze](fabric/Bronze.Lakehouse/shortcuts.metadata.json) declares intended OneLake references directly. The example uses dummy IDs.
2. [Customer SQL](silver/transformations/customer.sql) and [subscription SQL](silver/transformations/subscription.sql) contain the business decisions.
3. [Shared code](silver/shared/runtime.py) handles contracts and Delta merge generation. [One notebook](fabric/ExecuteSilver.Notebook/notebook-content.py) runs both entities with writes off by default.
4. [Local execution](demo.py) runs the same SQL and checks using SQLite. It substitutes CSV inputs and SQLite upserts for OneLake and Delta. [Test results](examples/tests.txt) cover that local path. Fabric deployment and Spark execution remain untested.
5. [Agent skill](.github/skills/add-silver/SKILL.md) describes how to add the next entity. [PR checklist](.github/pull_request_template.md) and [CI](.github/workflows/check.yml) make the evidence reviewable.

Try changing the late customer event in fixtures/customers.csv. Give it a newer date, run the demo again and compare the saved CSVs. The original evidence stays intact. Use synthetic data only. The demo intentionally copies inputs into each run directory.
