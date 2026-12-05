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

## DEC-7's four proofs (task 6.1)

| Proof | Where | Holds |
|---|---|---|
| The catch files | `evidence/catch-shaping.md`, `evidence/catch-documentation.md` | yes |
| Both families closed | `tests/test_test_strategy.py`: `CLOSED_FAMILIES = ["shaping.md", "documentation.md"]`, its test green in `make validate` | yes |
| The invariants trace | `evidence/invariants-trace.md`: INV-1 proven by the tester's property (D-50); in CI it rests on TC-1..8, as Hypothesis is not installed there | yes |
| The two tool-run summaries | `evidence/toolrun-vale.md`, `evidence/toolrun-ls-lint-docs.md` (ls-lint run, not adopted, D-65) | yes |

Checked by the lead on 2026-12-05, against develop at 495d371.

## Acceptance demo (task 6.2)

- **Asked:** the developer chose "run the demo and also assess it" (2026-12-05).
- **Path shown:** worked example 1 (#143), end to end.
  1. Interview: `epic-planning` step 2 asks which facts must stay true, with an example of each
     holding and breaking; "none" needs a reason; the answers go in `inputs/qa.md`.
  2. PLAN: step 6 and the template (`openspec/schemas/meaningfy/templates/design.md`) put
     `## Invariants` before `## Error matrix`; `references/invariants.md` holds the six kinds and
     the test rule.
  3. Gate: a fresh reader, given only `clarity-gate` and its checklist, applied item 10's
     invariants clause to the two tables of worked example 1. Verdicts: the #143 PLAN **fails**
     (four kinds not addressed, tests for two paths only); the corrected PLAN **passes**. Both
     match the worked example.
  4. Delivery: `evidence/invariants-trace.md` shows INV-1 reaching the tester and proven. The
     stage 2 baselines (IT-6, IT-7, IT-8 in `evidence/baseline-shaping.md`) hold at the stage head.
- **Lead's assessment: accepted, with three findings under the floor** (none changes a verdict):
  - A-1. The gate checklist does not say whether one property over several paths counts as "a
    test per path"; `epic-planning/references/invariants.md` says it does, but the gate reader
    does not load it. Follow-up: one clause in item 10, or a pointer to that rule.
  - A-2. Item 10 fails a row "still proposed" without naming the marker; the marker ("proposed,
    not confirmed") lives only in `invariants.md`. Same follow-up as A-1.
  - A-3. Item 10 does not check the *Example* cell's "breaks" half, which the interview asks for;
    the #143 row had none and the gate reader did not flag it. Follow-up, low.
  - Item 10 stays a reader's judgement: no lint checks an `## Invariants` section. Accepted: the
    clarity gate is a reading gate.
- **Who:** the lead ran and assessed it; the developer's verdict is given on this change's last PR.
- **When:** 2026-12-05.
