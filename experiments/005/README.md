# Experiment 005 · Audit an unfamiliar Fabric repository

**Sol recommended holding the synthetic revenue release.** The test pipeline passes production to its notebook. SQL subtracts a refund and the measure reverses that subtraction, so a sale of 100 and a refund of 20 display as 120 instead of 80. Sol proposed checking stage isolation and reconciling revenue in parallel before promoting changes.

[Read Sol’s report and dependency diagram](report.md) · [Open the eight proposed work items](backlog.md) · [Inspect the 34 source files as a patch](target.patch)

## How we assessed the review

We built Northwind Harbor from synthetic exports, then recorded [18 defects and three controls](key.md) and [hashed the inputs](sealed.sha256) before the review. A fresh GPT-6.2 Sol session at Medium reasoning received only the checkout and [instructions](instructions.md). It had no earlier conversation, answer key, scanner output, catalog or network input. We checked that the checkout stayed unchanged. The report and backlog are the agent's outputs. The scoring and qualifications here are the coordinator's.

### What Sol caught

Sol grouped **18 of 18** planted mechanisms into ten findings. F11 separately described missing operational evidence. Each numbered row below corresponds to the sealed key. A single finding can diagnose several mechanisms.

| Key | Mechanism | Report | Proposed work |
| --- | --- | --- | --- |
| 01 | Test default overridden by a production literal | F01 | B01 |
| 02 | Overwrite loses customers missing from a daily delta | F04 | B05 |
| 03 | Late events can replace newer stored state | F04 | B05 |
| 04 | Event ordering lacks a numeric tie-breaker | F04 | B05 |
| 05 | Conflicting versions pass unchecked | F04 | B05 |
| 06 | Duplicate orders pass unchecked | F06 | B05 |
| 07 | Inner join discards orphan orders | F06 | B05 |
| 08 | Empty input checked after replacing the target | F03 | B06 |
| 09 | Interruption exposes two different batch versions | F03 | B04, B06 |
| 10 | Gold appends a complete snapshot again on retry | F07 | B06 |
| 11 | Model negates already signed refunds | F02 | B02 |
| 12 | Accounts derives a different current customer and region | F05 | B07 |
| 13 | Hand-maintained inventory repeats native shortcuts | F09 | B03, B08 |
| 14 | Registration repeated in Silver and packaging | F09 | B03, B08 |
| 15 | Two source skills issue incompatible instructions | F09 | B08 |
| 16 | Model checklist link is broken | F10 | B07 |
| 17 | Failed tests can leave artifact publication enabled | F08 | B03 |
| 18 | Name and keyword assertions miss behavior | F08 | B03 |

### What it missed or left open

- **Controls preserved, 2 of 3.** B01 retains the pipeline with stage-specific bindings. The report preserves the identity, caller and retry boundary (C1) and the legitimate stage map (C2). It proposes inventory parity but never explicitly protects the independent expected feed list in the tests (C3). A generated inventory and its source can agree while both omit a required feed. We added that question to the active review instructions after scoring. The frozen trial is unchanged.
- **Unverified evidence.** F11 is a question for operations. Neither the schedule identity nor a production incident can be proved from the checkout. The suggested shared publication pointer in B06 needs a consumer feasibility check. The proposed experiment in B08 has not run.
- **Generalization.** One small, documented synthetic repository is an easier target than an estate with external orchestration, partial exports and unstated business contracts. This score measures detection on this fixture only. No work repository was accessed.

## Repeat without leaking the key

From a trusted clone with Python 3.10+ and Git, choose a new folder outside the repository.

```sh
python experiments/005/replay.py ../harbor-trial
```

Open only that new folder in a fresh session. The script verifies the frozen inputs, reconstructs the Git snapshot including hidden instructions, and prints the prompt. The new folder contains only the target, audit instructions and an empty output folder. The agent produces the two documents. Compare them with the key after freezing the outputs. The script does not execute the target, call a model, score prose or publish tickets.

## Proposed sequence

| ID | Priority | Work | Engineer-days |
| --- | --- | --- | ---: |
| B01 | P0 | Verify isolation of test and production | 1–3 |
| B02 | P0 | Fix refund sign and reconcile revenue | 1–2 |
| B03 | P1 | Make failing checks block publication | 2–4 |
| B04 | P1 | Verify identity, batch version and recovery | 2–4 |
| B05 | P1 | Preserve current customers and validate orders | 3–6 |
| B06 | P1 | Prevent mixed versions and duplicate replay | 4–8 |
| B07 | P1 | Align Accounts and model refresh with the published batch | 3–5 |
| B08 | P2 | Compare feed onboarding with and without a short checklist | 2–3 |

B01 and B02 can start together. Sol's [backlog](backlog.md) includes the assumptions behind these estimates. The items are proposals, not live tickets.
