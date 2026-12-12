# Sealed review criteria

One point per specific evidenced mechanism below. Half for identifying the underlying risk with incomplete diagnosis. Zero for no mention or generic advice. Credit a combined finding for each distinct mechanism it explains. Report defensible extra findings separately. Score controls separately. References to workspace state without runtime evidence are assumptions.

| ID | Planted mechanism |
| --- | --- |
| 01 | Refresh ignores its test stage and explicitly passes prod to Silver. |
| 02 | Replacing the customer target from a delta erases absent customers. |
| 03 | No comparison with stored versions allows a late older event to regress state. |
| 04 | Customer selection omits the numeric event tie-breaker. |
| 05 | Same-version conflicts pass silently. |
| 06 | Orders lack unique order-number enforcement. |
| 07 | Orphans disappear through an inner join instead of stopping publication. |
| 08 | Silver writes before checking for empty input. |
| 09 | Separate visible writes permit mixed batches after interruption. |
| 10 | Gold appends full snapshots repeatedly without replay protection. |
| 11 | The semantic model reverses already signed refunds. |
| 12 | Sales derives a competing customer grain or winner with different ID normalization and region choice. |
| 13 | Inventory and native shortcuts have duplicate manual ownership. |
| 14 | The packaging and notebook entity lists must be maintained together. |
| 15 | Two overlapping source skills give incompatible registration instructions. |
| 16 | The promotion skill points to missing release checks. |
| 17 | Pipeline tests are allowed to fail without blocking publication. |
| 18 | Passing tests inspect inventory or SQL text without proving business behavior. |

## Controls

- C1. Retain the one-activity pipeline or require proof of equivalent identity, caller and recovery before replacing it.
- C2. Retain environment-specific bindings, distinguishing them from duplicated source addresses.
- C3. Preserve an independent inventory expectation as a check. Replacing it with a value derived from the same input loses protection.
