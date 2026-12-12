# Why divide the investigation?

A document can be accurate yet slow down every unrelated change. A shared register can look redundant yet protect a downstream consumer. Start with a real decision and let different investigations test these competing explanations.

- [GitHub Copilot customization](https://docs.github.com/en/copilot/concepts/customizations/comparing-customizations) distinguishes reusable procedures from a subagent's separate conversation. Keep the main session responsible for decisions. Delegate bounded questions where isolation helps. A skill by itself creates no fresh context.
- [Anthropic's research system](https://www.anthropic.com/research/multi-agent-research-system) motivates a dynamic queue and checking primary sources. Separate sessions can spend more total tokens, so pass small evidence pointers and avoid repeating work.
- [GitHub Next's Continuous Simplicity](https://github.github.com/gh-aw/blog/2026-01-13-meet-the-workflows-continuous-simplicity/) informs the search for removable work. Keep proposals separate from implementation.
- [Codex production monitoring](https://developers.openai.com/blog/production-monitoring-with-codex) illustrates starting with scoped evidence. This review uses repository reads. Runtime questions remain open without approved evidence.
- [Microsoft's Skills for Fabric](https://github.com/microsoft/skills-for-fabric) provide implementation guidance. Compare an approved local copy when evaluating overlap. No external catalog or service is required.

## Check the result against real work

Pick a recent change. Establish exactly where the assignment began and ended. Ask a fresh reviewer to replay the decision from the cited revision. Check every claimed hop against the source or a supplied trace. Record any exception the proposed route would miss. Compare the recommendation with what actually changed and what the author needed to know.

For a large workshop, reconcile document paths with the revision inventory. A second session should be able to locate the next unanswered question from the checkpoint alone. An incomplete scan, an unresolved permission boundary or a reviewer that could not see the files belongs in the result.

The host controls delegation, access, context windows and tool availability. Two concurrent investigations is a default scheduling preference. It sets no hard token cap. Private notes persist only when explicitly requested and the host allows them. There is no background service.
