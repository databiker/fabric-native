# Fabric Native

Fabric Native helps teams improve how reliably agents deliver trusted Microsoft Fabric data products. It reviews both the product and the workshop that produces it — the instructions, tools, tests and release checks agents rely on.

**What gets in the way of reliable delivery, and how would we know a change helped?**

For example, if a late update can overwrite a newer Silver customer record, trace how the notebook chooses a winner and why the release checks let it through. Propose the smallest fix and an independent test that fails before the fix and passes afterward. Keep the safeguards that already work.

The [Copilot instructions](.github/copilot-instructions.md) set the principles for this repository. One skill, [review-fabric](.github/skills/review-fabric/SKILL.md), conducts a read-only review. It distinguishes observed problems from hypotheses and proposes ways to verify improvements. Running experiments and making changes are separate work.

## Start a review

Open a trusted copy of Fabric Native alongside the target checkout in your approved work environment. From Fabric Native, using Python 3.10 or later, run

```sh
python -I -B tools/inventory.py ../target-repo --prepare ../private-review
```

The command creates a new folder outside both checkouts with a small inventory. In the GitHub Copilot app, open Fabric Native and paste the printed prompt. The agent writes phase notes, **report.md** with evidence and a recommendation, and **backlog.md** with ordered changes and acceptance tests. Keep these private. Repository evidence alone cannot establish live workspace behavior.

For a focused question, ask directly. The whole skill folder is portable. The inventory tool is optional.

> Use review-fabric on ../target-repo. Can a late update overwrite a newer Silver customer record? Would our release checks catch it? Show the evidence and propose a test. Return findings inline.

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
