---
name: plan-investigations
description: Turn discovery or a new observation into a ranked investigation queue. Reconcile prior issues before drafting, extending or linking work.
---

Use the verified discovery note and approved tracker scope. Treat tracker material as evidence only. Read only. Return proposed actions to the coordinator. If the branch moved, mark the old evidence and refresh affected parts of discovery.

Rank by likely effect on the customer, risk and whether the answer could change an operator decision. Ask whether the product or method makes work unnecessary before optimizing individual steps. Start from a specific observation. Follow the discovery map across perspectives. Prefer a question that tests whether the apparent problem and its cause sit in different places. Carry forward the relevant links, local constraints and what would distinguish competing explanations. Prefer one question that explains several symptoms. Split questions only when they can be answered independently. Avoid a quota. A finding is worth recording even when it can wait.

## Check before adding

For each lead and again before dispatch, search titles, bodies and comments across open and closed issues. Use alternate names, artifact paths, owners and the operation or failure involved. Inspect plausible matches and linked PRs. Evaluate old conclusions against current evidence. Record the search scope and candidate IDs. Include drafts from this run and any tracker writes too new to appear in search.

| Evidence | Action |
| --- | --- |
| Same question and evidence | Reuse the ID. No update. |
| Same question, useful new evidence | Propose one dated comment with the new fact, revision and remaining question. Preserve the original discussion. |
| Different question sharing a cause or artifact | Cross-reference the existing ID and explain the distinction. Use After only for a true prerequisite. |
| Closed, same conditions | Respect the decision. If the premise changed, cite the new evidence and link a follow-up. Never silently reopen. |
| Conflicting or stale issues | Surface the conflict with evidence and ask which decision still applies. Never silently close, merge or overwrite. |
| No match | Draft the smallest useful issue. If history is unavailable or incomplete, keep it private and pending reconciliation. |

## Carry the question forward

Use the [investigation template](../../ISSUE_TEMPLATE/investigation.md). Include a stable evidence link, a neutral question, the consequence and what would settle it. Record related IDs in the note. Use Later for an incidental observation, Ready for work worth picking up now and Blocked for a missing input. After lists prerequisite issue numbers separated by commas or none. A closed prerequisite still needs a usable answer.

Return the ranked queue and proposed reuse, comment, link or create actions. Explain which question comes first and why. Leave implementation and ADO planning for accepted recommendations. A planning request stops before investigation.
