# Fabric Native

Find out what it takes for an agent to deliver a reliable Microsoft Fabric change. Trace an ordinary assignment, challenge the design behind the work, and identify what could be removed without losing a safeguard.

## Start in GitHub Copilot

Open a trusted checkout of Fabric Native in your approved work environment. Keep this repository separate from the one being reviewed. Give the session approved read-only access to the target checkout and its revision metadata. Keep the [skills](.github/skills) and [reviewer](.github/agents/challenge-finding.agent.md) together under .github. Copying just the entry skill will leave out the investigators.

> Use review-fabric to evaluate ../target-repo on branch develop.

That's enough for a general review. For a specific decision, add a question.

> How many steps does it take an agent to prepare a Git change adding a shortcut? Which steps exist for human navigation? What would break if we removed them?

The reviewer needs a verified commit. A branch name in a URL or an unverified folder is insufficient. Use your organization's approved permissions and sandbox. Written instructions alone cannot enforce isolation. No target scripts, live Fabric access, ADO credentials or installations are required for the review.

## What happens

The active Copilot agent uses [review-fabric](.github/skills/review-fabric/SKILL.md) to choose questions from evidence at that commit. It can use several techniques on the same assignment.

| Question | How it investigates |
| --- | --- |
| What does an agent actually have to do? | [Trace agent work](.github/skills/trace-agent-work/SKILL.md) reconstructs the route, counts transitions and compares equivalent outcomes. |
| Which information changes a decision? | [Inspect workshop](.github/skills/inspect-workshop/SKILL.md) accounts for documents and skills in batches, including gaps. |
| What makes those steps necessary? | [Investigate Fabric](.github/skills/investigate-fabric/SKILL.md) follows the underlying design, checks and recovery path. |
| What could we make simpler? | [Simplify work](.github/skills/simplify-work/SKILL.md) tries removing a step, finishing one small piece, moving a decision to its proper owner, preventing conflicting work or rewriting unclear instructions. |
| What might disprove the recommendation? | [Challenge finding](.github/agents/challenge-finding.agent.md) independently checks sources and looks for a safeguard the proposed shortcut would lose. |

Questions can lead to other questions. The coordinator keeps the queue small and brings back evidence locations and conclusions. Where delegation is unavailable it works sequentially and labels self-review. A reviewer without access to the pinned files cannot verify a finding.

You can also ask for a narrower review.

> Use simplify-work on this procedure. What could we drop? Whose job is each remaining decision? Show me the first change you would make.

## Results and resuming

Expect a concise recommendation, reproducible evidence, uncertainty and coverage. A documented route is a reconstruction unless a real session trace establishes what happened. A shorter path still needs the same authorization, validation and recovery guarantees.

Results are inline by default. For a long review, add “Save checkpoints and the report in ../private-review” using an approved private folder outside both checkouts. Only the coordinator writes there. To continue, ask it to resume from that folder at the same repository and branch. [Review state](.github/skills/review-fabric/references/state.md) explains how a new session picks up open questions and handles a changed commit.

When a finding is worth pursuing, ask “Turn F1 into Azure Boards work orders.” The [optional planning format](.github/skills/review-fabric/references/ado-work-orders.md) produces backlog.md and backlog.json. These are proposals. The reviewer never creates tickets.

## Optional tools

For an approved local checkout, run `python -I -B tools/inventory.py ../target-repo` yourself for counts and the largest folders. Use `--scope FOLDER --list` or `--links` for pages of paths or static references. Results describe local files and must be checked against the reviewed commit. See [design notes](docs/design.md) for sources, limitations and how to assess a review on real work.
