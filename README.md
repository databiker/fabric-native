# Fabric Native

Fabric Native helps teams improve how reliably agents deliver trusted Microsoft Fabric data products. It reviews both the product and the workshop that produces it — the instructions, tools, tests and release checks agents rely on.

**What gets in the way of reliable delivery, and how would we know a change helped?**

For example, if a late update can overwrite a newer Silver customer record, trace how the notebook chooses a winner and why the release checks let it through. Propose the smallest fix and an independent test that fails before the fix and passes afterward. Keep the safeguards that already work.

## Start a review

Make the [review-fabric folder](.github/skills/review-fabric) available as a skill in your approved work environment. Include its five references. Give your agent read access to the requested branch through a local checkout or an approved repository integration. The skill works on its own.

> Use review-fabric to review ../target-repo on branch develop.

The agent verifies the branch and commit, traces a business outcome through the product and workshop, and decides which improvements can start. If it cannot verify the revision it stops. The review runs without scripts, ticketing access or changes to the target.

## What you get

- **report.md** gives a recommendation, the first task an agent can take, evidence and gaps in coverage.
- **backlog.md** groups findings into Azure Boards work items. A single Task can stand alone. Add a User Story, Feature or Epic only when grouping helps coordinate delivery.
- **backlog.json** carries the same [work orders](.github/skills/review-fabric/references/ado-work-orders.md) for another agent. Local IDs connect evidence, parents and dependencies. Map these proposals to your project's process before import.

A **Ready** Task gives an agent a bounded outcome, constraints and an independent check. **Investigate** identifies missing evidence an agent can gather. **Blocked** names the prerequisite or decision that must come first. **Summary** groups work. The reviewer leaves implementation choices open and never creates tickets or executes fixes.

Results appear inline by default. To save files, add “Write the three deliverables to ../private-review” and provide an empty private folder outside both checkouts. Keep work data in the approved environment. Repository evidence alone cannot establish live workspace behavior.

For a focused answer without the full backlog, add a question such as “Can a late update overwrite a newer Silver customer record, and would our checks catch it?”

## Optional inventory for large repositories

The reviewer uses targeted searches by default. If you have approved the separate Python 3.10+ inventory tool, you can prepare a local summary yourself from Fabric Native. Use a clean checkout of the desired branch and a new output directory.

```sh
python -I -B tools/inventory.py ../target-repo --prepare ../private-review
```

Use the printed prompt for the current branch. Start with counts and the eight largest folders. Narrow the scope, then request paths or static references in pages of 20 (maximum 50).

```sh
python -I -B tools/inventory.py ../target-repo --scope engineering --list --kind notebook
python -I -B tools/inventory.py ../target-repo --links --offset 0
```

Use the returned `next` value for the next offset. Links cover top-level pipeline notebook activities by logical ID and report models by relative path within scope. A null match needs investigation. Inspect source for dynamic dependencies. Paging limits tool output. For long reviews, carry forward a short summary of findings and remaining paths at the same commit.

## Test it

Run `python -m unittest discover -s tests -v` for local checks. To try the synthetic Northwind Harbor audit with Git installed, run

```sh
python evaluations/northwind-harbor/replay.py ../harbor-trial
```

Follow the printed instructions in a fresh session. Score the output afterward using the [answer key](evaluations/northwind-harbor/key.md). Check that both backlogs match and that an agent given only the JSON can choose a first task, explain what must wait and describe how to prove success.

[Earlier experiments, Silver example and retired tools](https://github.com/databiker/fabric-native/tree/archive/before-portable-review) · [Original Harbor review](https://github.com/databiker/fabric-native/tree/2f2dcd62ef595398e673c43f23d96b74a7a5810f/experiments/005)
