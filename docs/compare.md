# Compare one engineering change

Choose an entity your team is about to change. Follow one request from source to consumer. Start with the decision that takes the most effort to explain in review.

**Keep the comparison in your approved environment.** Use this public reference as reading material. Keep internal code, identifiers, links, data, screenshots, results and findings in the system where they belong. The examples here use synthetic inputs.

## A prompt for your internal assistant

> Review one existing Bronze-to-Silver change in this repository. Work read-only. Trace where the source is declared, where business rules live, which code runs for every entity and what evidence proves a retry is safe. Cite local files and flag anything you cannot verify. Compare those choices to the Fabric Native decisions below. For each difference, explain the local constraint it serves. Recommend one small experiment and a rollback condition. Keep all findings here.

If the public repo is unavailable to your internal assistant, use the questions below during a manual review. Follow your organization’s rules on using external material.

## Start with a concrete change

A source delivers a late customer event. The newest name must survive a retry. A new subscription references a customer the source has never supplied.

| Ask | Public example | What would justify a different design? |
| --- | --- | --- |
| Where is the source defined? | [One native shortcut file](../fabric/Bronze.Lakehouse/shortcuts.metadata.json) | One logical source must generate multiple targets, or a catalog owns policy. Identify which definition wins if they disagree. |
| Who decides which name wins? | [Customer SQL](../silver/transformations/customer.sql) orders by date and event ID. | A shared function works if every source has the same ordering contract. A partial batch also needs a comparison against the current target. |
| What changes for the next entity? | The notebook and local runner now share [one ordered tuple](../silver/shared/runtime.py). See [the comparison](../experiments/001/README.md). | A small registry can remove duplicated scheduling data. It need not interpret joins, filters or formulas. |
| What happens on a bad relationship? | [Shared checks](../silver/shared/runtime.py) reject the batch before writing. | Delayed dimensions might require quarantine or a defined unknown member. Decide how to reconcile them later. |
| What survives a failure? | [Local evidence](../examples/success/manifest.json) shows two identical passes on a full snapshot. | Separate table commits require a recovery test. Rerun after the first write and inspect what consumers could see in between. |
| Did the consumer get the same answer? | This example stops at Silver. | Test totals, filter behavior, freshness and access for representative users in the actual model. |

## Try one change before standardizing

Take one transformation currently expressed through configuration. Write the same logic as a single SQL query alongside it. Keep the input snapshot, shared writer and validation rules fixed. Compare keys and values in both directions, including duplicate counts. Replay the batch and inject an old event and an orphan. Review the diff with the engineer who will own it.

If the outputs diverge or recovery becomes harder, keep the existing path and investigate. If they agree, compare the number of places edited, how easily a reviewer can explain the rule, and whether operations still has the controls it needs. A working configuration that buys real operational flexibility is a valid outcome.

## Record the decision locally

| Field | What to write |
| --- | --- |
| Decision | Keep, adapt or replace one specific behavior |
| Evidence | Paths, results, failure behavior and unresolved questions |
| Trade-off | What becomes easier and what becomes harder |
| Revisit when | An observable condition that would change the choice |
