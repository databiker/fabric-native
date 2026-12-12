# Fabric Native

Find out what it takes for an agent to deliver a reliable Microsoft Fabric change. Trace an ordinary assignment, challenge the design behind the work, and identify what could be removed without losing a safeguard.

## Start in GitHub Copilot

Open a trusted checkout of Fabric Native in your approved work environment. Keep this repository separate from the one being reviewed. Give the session approved read-only access to the target checkout and its revision metadata. Keep the [skills](.github/skills), [issue template](.github/ISSUE_TEMPLATE/investigation.md) and [reviewer](.github/agents/challenge-finding.agent.md) together under .github. Copying just the entry skill will leave out the investigators.

> Use review-fabric to evaluate ../target-repo on branch develop.

That's enough for a general review. For a specific decision, add a question.

> How many steps does it take an agent to prepare a Git change adding a shortcut? Which steps exist for human navigation? What would break if we removed them?

The reviewer needs a verified commit. A branch name in a URL or an unverified folder is insufficient. Use your organization's approved permissions and sandbox. Written instructions alone cannot enforce isolation. No target scripts, live Fabric access, ADO credentials or installations are required for the review.

## One assignment, four perspectives

Use the framework from [The Way We Build](https://github.com/databiker/the-way-we-build) to follow one decision. For a shortcut change, ask what the **Worker** can see, which **Workshop** instructions it follows, how the **Work** itself is designed and how the **Factory** checks and coordinates changes. The need for a second approval might trace back to several teams writing one shared definition. Verify that relationship before recommending more training or fewer approvals.

Discovery builds a [map of relationships](.github/skills/review-fabric/references/relationships.md). Planning selects a question that could change a decision. Investigation follows the evidence across that map, checks alternatives and records what would change the answer. Use approved research only for questions the repository cannot settle.

For example, a real case in this repository connects all four perspectives.

```mermaid
flowchart TD
    W["Worker · agent looking for the next question"] -->|consults| T["Workshop · queue preview"]
    T -->|reads| P["Work · issue data and selection logic"]
    F["Factory · previous investigation"] -->|records an answer in| C["Issue comment"]
    F -->|can leave unchanged| B["Ready status in the issue body"]
    B --> P
    C -->|when included in the export| P
    P -->|suggests a candidate or a hold| W
```

The [answer on #3](https://github.com/databiker/fabric-native/issues/3#issuecomment-7658611236) and its Ready status told different parts of the story. Check both before assigning work. A comment alone cannot mark an issue complete.

## Work in stages

Use the same repository and branch for each request. For a later session, supply the saved checkpoint or approved tracker.

| Ask review-fabric to… | What happens |
| --- | --- |
| [Discover](.github/skills/discover-repo/SKILL.md) | Map the repository, ordinary assignments, existing issues, decisions and gaps. Stop before recommending changes. |
| [Plan investigations](.github/skills/plan-investigations/SKILL.md) | Rank questions. Search open and closed issues, comments and PRs. Reuse a match, add new evidence, link a related question or draft an issue. Stop before executing. |
| [Preview or run the next investigation](.github/skills/run-investigations/SKILL.md) | Check prerequisites, scope and ownership. Take one ready question, challenge the answer and record it against the same ID. Resume from a checkpoint or request a bounded batch. |

> Discover and plan only. Use the existing tracker for context. Keep the proposed issues private.

An [investigation](.github/ISSUE_TEMPLATE/investigation.md) starts with a target, question and note. **Later** parks an observation without interrupting the current investigation. **Ready** means a question is worth answering next. **After** lists only genuine prerequisites. A related issue can proceed independently. A finding belongs on its investigation. A new question goes through the same search before it joins the queue.

Posting requires an explicit destination and permission. The [tracker rules](.github/skills/review-fabric/references/tracker.md) apply even to follow-ups. Keep private work in its own approved environment. If history is unavailable the coordinator returns drafts for reconciliation. No scheduled worker is installed.

## How questions are investigated

The active Copilot agent uses [review-fabric](.github/skills/review-fabric/SKILL.md) to choose questions from evidence at that commit. It can use several techniques on the same assignment.

| Question | How it investigates |
| --- | --- |
| What does an agent actually have to do? | [Trace agent work](.github/skills/trace-agent-work/SKILL.md) reconstructs the route, counts transitions and compares equivalent outcomes. |
| Which information changes a decision? | [Inspect workshop](.github/skills/inspect-workshop/SKILL.md) asks why each document exists, follows its links and shows where two readers might take different actions. |
| What makes those steps necessary? | [Investigate Fabric](.github/skills/investigate-fabric/SKILL.md) follows the underlying design, checks and recovery path. |
| What could we make simpler? | [Simplify work](.github/skills/simplify-work/SKILL.md) tries removing a step, finishing one small piece, moving a decision to its proper owner, preventing conflicting work or rewriting unclear instructions. |
| What might disprove the recommendation? | [Challenge finding](.github/agents/challenge-finding.agent.md) independently checks sources and looks for a safeguard the proposed shortcut would lose. |

Questions can lead to other questions. The coordinator keeps the queue small and brings back evidence locations and conclusions. Where delegation is unavailable it works sequentially and labels self-review. A reviewer without access to the pinned files cannot verify a finding.

You can also ask for a narrower review.

> Use simplify-work on this procedure. What could we drop? Whose job is each remaining decision? Show me the first change you would make.

## Results and resuming

Expect a concise recommendation, reproducible evidence, uncertainty and coverage. A documented route is a reconstruction unless a real session trace establishes what happened. A shorter path still needs the same authorization, validation and recovery guarantees.

Results are inline by default. For a long review, add “Save checkpoints and the report in ../private-review” using an approved private folder outside both checkouts. Only the coordinator writes there. To continue, ask it to resume from that folder at the same repository and branch. [Review state](.github/skills/review-fabric/references/state.md) explains how a new session picks up open questions and handles a changed commit.

When a finding is worth pursuing, ask “Turn F1 into Azure Boards work orders.” The [optional planning format](.github/skills/review-fabric/references/ado-work-orders.md) produces backlog.md and backlog.json. These are proposals. The reviewer never creates Azure Boards work items.

## Optional tools

For an approved local checkout, run `python -I -B tools/inventory.py ../target-repo` yourself for counts and the largest folders. Use `--scope FOLDER --list` or `--links` for pages of paths or static references. Results describe local files and must be checked against the reviewed commit. See [design notes](docs/design.md) for sources, limitations and how to assess a review on real work.

For a quick eligibility check, use an approved JSON export of issues from **one** repository, including closed issues and the fields number, title, body, state, assignees and comments. Include all comment bodies as an array of objects with a body field, or use zero for a verified empty thread.

```sh
python -I -B tools/queue_preview.py --limit 5 < ../private-review/issues.json
```

Missing comment history or an Answer heading puts a Ready item on hold for review. Partial exports or other wording can escape this check. This offline filter returns candidate numbers in ascending order and reasons for holds. It cannot see new comments, verify answers, prioritize by impact or claim an issue. The coordinator rechecks those before dispatch.
