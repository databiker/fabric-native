# The Way We Improve

Point an agent at a repository and ask what would help it deliver a better result for the people who depend on it.

[The Way We Build](https://github.com/databiker/the-way-we-build) explains how to build an agent factory. **The Way We Improve** helps an engineer operate and improve one, even when most of the work is still manual.

## Start with one request

Open this repository in your approved coding environment. Give the agent read-only access to the target repository, its branch metadata and any issue history you want it to consider. In GitHub Copilot, keep the skills, reviewer and issue template together under `.github`.

> Use review-factory to evaluate ../target-repo on branch develop.

The [coordinator](.github/skills/review-factory/SKILL.md) verifies the commit and follows a real assignment. If you know what matters to the customer, add it. If the evidence is thin, the agent should tell you what it cannot establish.

> Readers need to decide whether to automate a task. Where does our guide production process lose sight of that decision?

## What counts as an improvement?

A reader wants to make a decision. An illustrated guide is the **product**. Making a sound decision is the **outcome**. Researching and explaining the idea is the **work**. The illustration, editorial process and review technique are choices about **method**.

The engineer is the **operator** who sets the goal and boundaries. The agent is the **worker**. Its instructions, tools and references form the **workshop**. The **factory** connects requests, workers, checks and feedback over time.

Publishing twice as many guides tells us about throughput. To learn whether readers can make better decisions, give a fresh reader a real choice and ask them to explain it. If a shorter explanation works just as well, the best improvement may be to do less.

Use [these distinctions](.github/skills/review-factory/references/relationships.md) to follow a problem wherever it leads. The repository may produce software, research, analytics, publications or something else.

## Run one phase or continue over time

| Request | What you get |
| --- | --- |
| [Discover](.github/skills/discover-repo/SKILL.md) | A map of the product, people, work, tools and prior decisions. Unverified connections stay visible. |
| [Plan investigations](.github/skills/plan-investigations/SKILL.md) | Questions worth answering. Search prior issues before extending, linking or drafting one. |
| [Run the next investigation](.github/skills/run-investigations/SKILL.md) | Evidence for and against an explanation, what the operator can decide, and what would prove the result improved. |
| Revisit a finding after a change | Compare the same customer outcome and safeguards before and after. Record a gain, a regression or what is still unknown. |

The agent can [trace a worker's steps](.github/skills/trace-agent-work/SKILL.md), [read the workshop document by document](.github/skills/inspect-workshop/SKILL.md), [question the product and method](.github/skills/investigate-product/SKILL.md) or [look for simpler work](.github/skills/simplify-work/SKILL.md). A [fresh reviewer](.github/agents/challenge-finding.agent.md) challenges consequential findings where supported. Without delegation, the agent labels self-review.

## Leave the next worker a useful record

An [investigation issue](.github/ISSUE_TEMPLATE/investigation.md) needs a target, question and note. Park observations as **Later**. Select **Ready** work only after checking the latest evidence. For example, [an earlier investigation](https://github.com/databiker/the-way-we-improve/issues/3) had an answer in a comment while its body still said Ready. That distinction changed how our queue preview works.

Reviews return inline by default. To resume across sessions, request [private checkpoints](.github/skills/review-factory/references/state.md) in a folder outside both checkouts. Posting requires an [authorized tracker](.github/skills/review-factory/references/tracker.md). A later request can turn accepted findings into [Azure Boards proposals](.github/skills/review-factory/references/ado-work-orders.md). No background worker, deployments or automatic fixes are enabled.

[Design and optional tools](docs/design.md) · Existing users should replace the old `review-fabric` entry point with `review-factory` and refresh the full package.
