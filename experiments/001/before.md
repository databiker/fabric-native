# Fabric Native review

Local observations only. Check every lead against the task and its runtime constraints.

## Coverage

JSON 2 · Python 6 · SQL 2 · automation 1 · notebook 1 · shortcuts 1 · skill 1

## Review leads

### Product / repeated-entity-list

The same ordered list of 2 SQL stems occurs in multiple Python files.

**Inspect** `.github/skills/add-silver/SKILL.md:8`, `demo.py:54`, `fabric/ExecuteSilver.Notebook/notebook-content.py:26`, `silver/transformations/customer.sql`, `silver/transformations/subscription.sql`

**Ask** Does adding one entity require editing several runners and their instructions?

**Try** Share one ordered list. Compare candidate rows, replay, packaging and failure behavior.

**Keep if** Consumers need independent release order or deliberately exercise different sets.

## Unexamined inputs

No read or parse gaps recorded within the supported scope.
