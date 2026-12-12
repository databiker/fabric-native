# Why divide the investigation?

A document can be accurate yet slow down every unrelated change. A shared register can look redundant yet protect a downstream consumer. Start with a real decision and let different investigations test these competing explanations.

- [GitHub Copilot customization](https://docs.github.com/en/copilot/concepts/customizations/comparing-customizations) distinguishes reusable procedures from a subagent's separate conversation. Keep the main session responsible for decisions. Delegate bounded questions where isolation helps. A skill by itself creates no fresh context.
- [Anthropic's research system](https://www.anthropic.com/research/multi-agent-research-system) motivates a dynamic queue and checking primary sources. Separate sessions can spend more total tokens, so pass small evidence pointers and avoid repeating work.
- [GitHub Next's Continuous Simplicity](https://github.github.com/gh-aw/blog/2026-01-13-meet-the-workflows-continuous-simplicity/) informs the search for removable work. Keep proposals separate from implementation.
- [Codex production monitoring](https://developers.openai.com/blog/production-monitoring-with-codex) illustrates starting with scoped evidence. This review uses repository reads. Runtime questions remain open without approved evidence.

## Check the result against real work

Pick a recent change. Establish exactly where the assignment began and ended. Ask a fresh reviewer to replay the decision from the cited revision. Check every claimed hop against the source or a supplied trace. Record any exception the proposed route would miss. Compare the recommendation with what actually changed and what the author needed to know.

For a large workshop, reconcile document paths with the revision inventory. A second session should be able to locate the next unanswered question from the checkpoint alone. An incomplete scan, an unresolved permission boundary or a reviewer that could not see the files belongs in the result.

The host controls delegation, access, context windows and tool availability. Two concurrent investigations is a default scheduling preference. It sets no hard token cap. Private notes persist only when explicitly requested and the host allows them. There is no background service.

## Optional local tools

The review works with read-only file searches. An operator who wants a shorter starting list can run these commands from this trusted checkout with Python 3.10 or newer. Keep the results private.

```sh
python -I -B tools/inventory.py ../target-repo
python -I -B tools/inventory.py ../target-repo --links --limit 20
python -I -B tools/queue_preview.py --limit 5 < ../private-review/issues.json
```

Inventory reads a local folder, including untracked files. Compare it with the pinned revision. It recognizes common file types and simple relative Markdown links. It also recognizes some Fabric items, pipeline references and model links for existing users. Gaps and unresolved links need inspection. A link alone tells you nothing about actual use.

Queue preview takes a JSON array of issues from one repository with number, title, body, state, assignees and comments (an array of objects with body text or zero). Recheck candidates against live history before picking one up. Neither command runs the target or posts issues.

The Northwind Harbor evaluation is a historical Fabric example. Keep it outside ordinary reviews.

## What we borrowed for investigation #8

We checked these sources on December 12, 2026. They answer different questions.

- [GitHub’s assignee API](https://docs.github.com/en/rest/issues/assignees#add-assignees-to-an-issue) preserves previous assignees. This settles whether adding yourself excludes another worker. It cannot tell us whether duplicate work actually occurred.
- [Symphony](https://github.com/openai/symphony/blob/main/SPEC.md#8-polling-scheduling-and-reconciliation) tracks claims and reconciles active work before scheduling. Keep the existing recheck before pickup. A local list cannot coordinate unrelated schedulers.
- [GitHub’s maintainer guidance](https://github.com/github/gh-aw/blob/main/.github/aw/maintainer.md) and [Repo Assist](https://github.com/githubnext/agentics/blob/main/docs/repo-assist.md) start from repository conditions. Keep discovery and selection tied to real issues. A scheduled portfolio of tasks would add machinery without settling who can claim one issue.
- [Anthropic’s research procedure](https://github.com/anthropics/claude-cookbooks/blob/main/patterns/agents/prompts/research_subagent.md) informs how we weigh sources and return unresolved disagreements. The investigator still decides whether the evidence applies locally.
- [Blind comparison](https://github.com/anthropics/skills/blob/main/skills/skill-creator/agents/comparator.md) helps when choosing between two outputs. Here a reviewer could challenge a single factual claim against the documented behavior directly.

## When the ready queue runs out

For [#6](https://github.com/databiker/the-way-we-improve/issues/6) we checked two approaches on December 12, 2026. [Repo Assist](https://github.com/githubnext/agentics/blob/main/docs/repo-assist.md) switches tasks when one has no useful work. [Symphony](https://github.com/openai/symphony/blob/main/SPEC.md#8-polling-scheduling-and-reconciliation) checks current state before dispatching eligible work. We use one fallback within the requested scope. Return to planning once, keep dispatch closed and let evidence justify any recommendation.

For example, [#5](https://github.com/databiker/the-way-we-improve/issues/5#issuecomment-7659292289) gained a concrete case for testing a reviewer handoff. A planner could recommend that check once Ready work runs out. The comment alone never authorizes starting it.
