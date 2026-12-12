# Fabric Native

Review a Microsoft Fabric repository and the workshop agents use to change it. Trace one business outcome through data, automation and release checks. Decide what to fix first, what to simplify and which safeguards to keep.

## Start a review

Open a trusted copy of Fabric Native alongside the target checkout in your approved work environment. From Fabric Native, using Python 3.10 or later, run

```sh
python -I -B tools/inventory.py ../target-repo --prepare ../private-review
```

Paste the printed prompt into your coding agent. The command creates a new folder outside both checkouts with a small inventory. The agent writes phase notes, **report.md** with evidence and a recommendation, and **backlog.md** with ordered changes and acceptance tests. Keep these private. The review is read-only and cannot establish live workspace behavior.

For a focused question, point the agent at [review-fabric](.github/skills/review-fabric/SKILL.md) directly. The whole skill folder is portable. The inventory tool is optional.

> Review ../target-repo using review-fabric. Does the Silver customer dimension handle late updates correctly? Return findings inline.

## Large repositories

Start with counts and the eight largest folders. Narrow the scope, then request paths or static references in pages of 20 (maximum 50).

```sh
python -I -B tools/inventory.py ../target-repo --scope engineering --list --kind notebook
python -I -B tools/inventory.py ../target-repo --links --offset 0
```

Use the returned `next` value for the next offset. Links cover top-level pipeline notebook activities by logical ID and report models by relative path within scope. A null match needs investigation. Inspect source for dynamic dependencies. Paging limits tool output. For long reviews, start a fresh session with the phase notes.

## Test it

Run `python -m unittest discover -s tests -v` for local checks. To try the synthetic Northwind Harbor audit with Git installed, run

```sh
python evaluations/northwind-harbor/replay.py ../harbor-trial
```

Follow the printed instructions in a fresh session. Score the output afterward using the [answer key](evaluations/northwind-harbor/key.md).

[Earlier experiments, Silver example and retired tools](https://github.com/databiker/fabric-native/tree/archive/before-portable-review) · [Original Harbor review](https://github.com/databiker/fabric-native/tree/2f2dcd62ef595398e673c43f23d96b74a7a5810f/experiments/005)
