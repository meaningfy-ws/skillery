# Acceptance record: activity-test-profiles

## Scenario sign-off (task 0.1)

- **What was signed off:** the spec scenarios of this change, in `specs/test-strategy`,
  `specs/epic-shape`, `specs/documentation-workflow`, `specs/operations-practice` and
  `specs/quality-checks`, as in the gated PLAN of PR #219.
- **Also confirmed** (design D-16, D-13):
  - the start condition: C's delivery starts when B's stages 1 and 2 are merged; B's stage 3 is
    not needed;
  - the stated limit of the invariants trace: it shows C's own invariant reaching the tester
    through its error-matrix row, and cannot show the row alone carried it.
- **Left open, by the owner's choice:** what checkmake does if the `infrastructure-stacks`
  checkout holds no Makefile. It is decided at stage 3, by the one question of design D-7.
- **Who:** the developer (the repository owner).
- **When:** 2026-11-14.
- **Verdict:** the owner chose "Record my sign-off", "Merge PR #219" and, for checkmake, "Decide at
  stage 3", in answer to the planner's two questions after the PLAN passed the clarity gate
  (9.15/10).

Delivery had not started when this was recorded; it starts at task 0.2, once B's stages 1 and 2
are merged.

## Re-sign-off after the re-shape (task 0.4)

- **What was re-signed:** the twelve scenarios each delta's header marks as changed by the
  re-shape of 2026-12-03: in `specs/epic-shape`, *A write path left out*, *Deriving a PLAN with an
  invariant left to the tester*, *A tester dispatched on an invariant left to it* and the three
  scenarios of *The gate checks every write path*; in `specs/test-strategy`, *A gap without a
  failure*, *A family that left the EPIC*, *Vale on the docs tree*, *A tool with nothing to read*,
  *A closed family* and *A gap row added later*.
- **Also recorded:** D-24 confirmed and D-30 rejected (owner, 2026-12-03). Design D-55 supersedes
  the start condition above: stage 2 starts after the #417 fix, before B's stages. The
  `operations-practice` delta and the checkmake question above are superseded by design D-48
  (stage 3 withdrawn).
- **Who:** the developer (the repository owner).
- **When:** 2026-12-03.
- **Verdict:** "Sign off all 12", in answer to the lead's question at the start of stage 2
  (design D-57).

## Stage 1 sign-off (task 1.4)

- **What:** the new requirement *The docs stage checks for stale, unproven and unsafe pages*
  (`specs/documentation-workflow`) and its three scenarios (*A renamed command*, *A gate that
  passes a broken link*, *A client name on a public page*); the rewritten `test-strategy`
  scenario *A gap without a failure*; noted as deleted, the two ls-lint docs requirements
  (`documentation-workflow`, `quality-checks`), as ls-lint was not adopted.
- **Who:** the developer.
- **When:** 2026-12-04.
- **Verdict:** "Sign off all", with the decision table of `evidence/survey-documentation.md`
  (design D-65).
