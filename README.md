# Fabric Native

Fabric Native helps teams improve how reliably agents deliver trusted Microsoft Fabric data products. It reviews both the product and the workshop that produces it — the instructions, tools, tests and release checks agents rely on.

**What gets in the way of reliable delivery, and how would we know a change helped?**

For example, if a late update can overwrite a newer Silver customer record, trace how the notebook chooses a winner and why the release checks let it through. Propose the smallest fix and an independent test that fails before the fix and passes afterward. Keep the safeguards that already work.

## Start a review

Make the [review-fabric folder](.github/skills/review-fabric) available as a skill in your approved work environment. Include its five references. Give your agent read access to the requested branch through a local checkout or an approved repository integration. The skill works on its own.

> Use review-fabric to review ../target-repo on branch develop.

The agent verifies the branch and commit, then [reviews the workshop document by document](.github/skills/review-fabric/references/workshop.md). It follows the most consequential questions into the implementation and release checks. If it cannot verify the revision it stops. The review runs without scripts, ticketing access or changes to the target.

## What you get

Expect a short explanation of what matters most, the evidence behind it and what would change the recommendation. A coverage list gives a judgment for each reviewed document and identifies anything still unread. For long reviews, use the checkpoint to resume at the same commit.

For example, if a guide requires every contributor to follow a recovery procedure, the reviewer should trace the actual failure path. Would simpler recovery remove the need for those steps? What must remain available to the operator? A reading instruction alone cannot establish what an agent actually loaded.

To focus on documentation, add “Review the workshop only.” To narrow the investigation further, name one document or ask a question.

## When you want work orders

Ask “Turn the finding about recovery into Azure Boards work orders.” The agent uses the [work order format](.github/skills/review-fabric/references/ado-work-orders.md) to produce backlog.md and backlog.json for the selected findings. It never creates tickets. Map local IDs and fields to your project's process before import.

Results appear inline by default. To save report.md or requested backlogs, specify a private output folder outside both checkouts. Keep work data in the approved environment.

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

Follow the printed instructions in a fresh session. Score the output afterward using the [answer key](evaluations/northwind-harbor/key.md). If you requested work orders, check that both backlogs match and that an agent given only the JSON can choose a first task, explain what must wait and describe how to prove success.

[Earlier experiments, Silver example and retired tools](https://github.com/databiker/fabric-native/tree/archive/before-portable-review) · [Original Harbor review](https://github.com/databiker/fabric-native/tree/2f2dcd62ef595398e673c43f23d96b74a7a5810f/experiments/005)
