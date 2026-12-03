## Why

A PLAN passed the clarity gate at 9.25 while its invariant ("an entity has one label, held in two stores") covered rename and replace but missed create (#143). Nothing in planning asked for the write paths that can break an invariant, and nothing in the gate checked them. This is stage 2 of `activity-test-profiles`, re-shaped in #419.

## What

- `epic-planning`: step 2 asks which facts must stay true, each with an example; step 6 adds the `## Invariants` section; new `references/invariants.md` holds the six write-path kinds (create, update, replace, delete, bulk or import, internal), the one-test-per-path rule, the None and proposed-row cases, and #143 as a worked example.
- `clarity-gate`: checklist item 10 fails an invariant row that misses a kind or names no test per path, whatever the score; no accepted-gap decision waives it (owner decision D-52).
- The `meaningfy` design template gains `## Invariants` before `## Error matrix` (`make bundles` copy included).
- `test-strategy`: `shaping.md` `ROB` closes as `CHK-149`; `shaping.md` is the first closed family (`closed_family_errors`, cases TC-1 to TC-8); the three rows of the withdrawn stages are accepted.
- `tests/ownership.yaml`: `plan-invariants`, owned by `epic-planning`.

## How it was tested

- Baseline with fresh subagents on the skills before and after the edits (`evidence/baseline-shaping.md`):
  - IT-5 before: a derived PLAN had no invariant row tying create to both stores.
  - After: IT-6 proposes rows including create; IT-7 gives a confirmed row covering all six kinds with `tester` first; IT-8 gives "None" with a reason.
  - IT-10: the gate on the same PLAN fails it on item 10 whatever the score.
  - The before-gate already noted create in one of ten gaps (design D-60); #143 stays the recorded failure.
- Full gates, final run on `5e2fbc3` (after the fix pass and the checker's two items): `make validate`, exit 0; pytest 1710 passed, 27 skipped, 7 deselected (203 s). `openspec validate activity-test-profiles --strict`: valid. Earlier runs: `8daef21`, 1699 passed, 35 skipped; `0db0ac5` (T3), 1709 passed, 27 skipped. Skips fell because the pinned Hypothesis was installed. Of the 11 new tests, 2 are the INV-1 property file, which CI skips.
- Baseline at the stage head: IT-6, IT-7, IT-8 and IT-10 after all hold (design D-63).
- Merge: by the developer's grant for this stage, with `--admin` without waiting for CI (design D-56).

## Results

```text
result: stage=2 role=reviewer lens=L1+L2 findings=8 accepted=4
result: stage=2 role=reviewer lens=L3+L4+L5 findings=7 accepted=0
result: stage=2 role=tester tests=2 failed-first=1 findings=1 accepted=1
result: stage=2 role=checker verdict=fail findings=4 accepted=4
tester: yes, INV-1
```

- Accepted and fixed (design D-62):
  - F-1, tester: `rows()` hid a row before a separator line; fixed by a fixer.
  - F-2 to F-4, L2, re-labelled Critical because each made a signed-off scenario false: lead-fixed.
  - F-5: the gates on the head, met by T3.
- The checker failed the stage on two unmet items. The developer chose to fix both now (D-63): IT-6 to IT-8 re-run at the head, and a CI-visible F-1 test. Its other two items were records, corrected.
- Under the floor: 11 findings, listed one line each in D-62.
- The tester's sort deleted nothing: the INV-1 property and the F-1 probe are both kept.

## Trace

Refs: activity-test-profiles DEC-12, D-51, D-52, tasks 0.2 to 0.5 and 2.1 to 2.11
Closes #143
