# Fabric Native

**Can an agent add a Silver entity without adding another notebook or building a transformation language?**

Follow [work order 001](work-orders/001.md) through two Bronze shortcuts, two SQL files and one shared Silver notebook. The example keeps the newest customer name when an older event arrives late. A subscription without a matching customer stops the batch.

[Architecture decisions](docs/decisions.md) · [Successful run](examples/success/manifest.json) · [Rejected run](examples/rejected/manifest.json) · [Fabric setup](docs/sandbox.md)

## Run it locally

Use Python 3.10+ with SQLite window functions. No packages, cloud access or credentials are needed.

```sh
python demo.py
python -m unittest -v
python build.py
```

The first command prints a new directory under runs/. Compare the two output passes. The second checks eight cases. The third builds the notebook and its supporting files under dist/.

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
