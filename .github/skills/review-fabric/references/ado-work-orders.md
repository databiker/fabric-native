# Plan work for Azure Boards

Turn findings into the smallest set of independently verifiable outcomes. Give the executing agent enough evidence to start without this conversation. Leave implementation choices open unless a constraint demands a specific change. Preserve working controls. Propose no work for a healthy area.

## Decide what can start

- Use Azure Boards Agile names by default. A standalone Task is enough for one bounded change. Group related Tasks under a User Story when they share an outcome. Add a Feature or Epic only for real coordination. List parents first. Use only adjacent levels in Epic → Feature → User Story → Task. Use null for absent parents. Keep Parent/Child structure separate from Predecessor/Successor sequencing.
- Only leaf Tasks are dispatchable. Mark grouping items `Summary`. Use `Ready` for a bounded Task with evidence, a testable outcome and no pending prerequisite or decision. Use `Investigate` for an unblocked evidence-gathering Task. Specify the question and proof needed. Mark dependent changes `Blocked`. For an owner decision, name the role and exact choice. Let agents resolve technical unknowns first.
- Order prerequisites before dependents. Allow independent Tasks to proceed together when their writes and contracts do not conflict. Identify the highest-priority Ready Task in the report, or explain why none can start. Before later execution, recheck revision, dependencies, decisions and authorization. Readiness grants no permission.

## Deliver two views of one plan

Build one ordered list. Render every field in backlog.md, sharing common revision details once. Emit the same values in backlog.json as one valid JSON object using this exact shape. This example is illustrative. Replace all values with review evidence.

```json
{
  "version": 1,
  "repository": "example",
  "branch": "develop",
  "commit": "1234567890abcdef1234567890abcdef12345678",
  "items": [
    {
      "id": "W1",
      "type": "Task",
      "title": "Prevent a late customer event from reverting the current region",
      "parent": null,
      "dependsOn": [],
      "readiness": "Ready",
      "humanDecisions": [],
      "priority": "P1",
      "ownerRole": "Data engineer",
      "effort": "S",
      "findingIds": ["F2"],
      "evidence": ["silver/customer.sql:14-22 ranks the incoming delta alone"],
      "objective": "Retain the newest region across batches.",
      "scope": ["silver/customer.sql", "tests/customer"],
      "constraints": ["Keep the existing customer key and tie rule."],
      "acceptanceCriteria": ["After versions 5 then 4, the region remains at version 5."],
      "validation": ["Replay both batches twice in isolation and compare the exact row with a fixed expected row."],
      "completion": "Supply before and after test results with the proposed diff.",
      "stopIf": "Stop if stored versions are unavailable."
    }
  ]
}
```

Use local IDs only. Never invent ADO identities, fields, project paths or live states. This is a proposal for later mapping to a project's process. Use P0 for release blockers, P1 for material risks and P2 for improvements. Estimate effort as S, M, L or Unknown. Use nonempty strings for array entries. Keep arrays even for one value. Only dependsOn and humanDecisions may be empty arrays. Return an empty items array when no work is warranted.

Check both views against the report. Resolve every finding ID and local link. Reject duplicate IDs, cycles, self-links and Ready items with dependencies or decisions. Give every Blocked Task a predecessor or an explicit human decision. Include a falsifiable check with expected results and a stop or rollback condition. Label proposed tests as unperformed.
