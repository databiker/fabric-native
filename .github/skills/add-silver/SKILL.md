---
name: add-silver
description: Add a Silver entity from an existing Bronze source and preserve reproducible evidence.
---

Read the work order. Establish the output grain and an unambiguous tie-breaker. Search existing SQL and native shortcuts for reuse. Use only synthetic fixtures and fictional IDs here. Keep any tenant verification in a separate approved environment. Record untested assumptions.

Edit the native metadata only for a missing source. Run `python -I -B tools/shortcut_diff.py BASE_FILE PROPOSED_FILE` on both complete definitions. Investigate every removal or changed target. Write one SQL SELECT returning record_id. Reuse shared checks and merge logic. Add it once to ENTITIES in silver/shared/runtime.py, after its dependencies. Add fixtures and loader support for new sources. Test exact rows, repeat execution and a failure.

Run python -m unittest -v and python demo.py. Inspect the saved manifest and compare both CSV passes. Include the work order, changed files, checks, limitations and synthetic evidence in the PR. Treat a local pass as local evidence only.
