> Derives from: EPIC `activity-test-profiles` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md).

<!-- PLAN (tasks half). Re-derived 2026-12-03 for the re-shape (proposal DEC-9 to DEC-13; design
     D-48 to D-55): two stages; stages 3 to 5 withdrawn (listed at the end, with where each went).
     Kept tasks keep their ids, so #143's comment (tasks 2.2, 2.4 to 2.8) still reads true; #143
     is now covered by tasks 2.2 and 2.4 to 2.10. Delivery order: design.md#d-55. -->

Every stage follows the stage loop of design.md#algorithm--approach. A stage whose decision table
has no `fill` line skips its tasks marked *fill only* (design.md#d-14). "The checker" is the stage
checker of `epic-delivery`'s review set.

## 0. Before the first stage (rides in stage 2's PR)

- [x] 0.1 The developer signs off the spec scenarios and the start condition, recorded in
  `evidence/acceptance.md` (2026-11-14). *Re-shape:* stands for the scenarios that did not change;
  the changed ones are task 0.4.
- [x] 0.2 Preflight: the #417 fix is merged (it edits `epic-planning` steps 7 and 8; stage 2 writes
  on top of it) and the branch is on current `develop`; read `epic-planning`, `clarity-gate`
  (SKILL.md and checklist), the design template, `technical-writing` and the tester's brief and
  condition in `epic-delivery` against design.md#context; record each difference in
  `evidence/preflight.md` as a `D-n`, and the last `CHK-` id (design.md#d-55, design.md#d-29).
- [x] 0.3 `CLOSED_FAMILIES` (empty), `closed_family_errors` and its test in
  `tests/test_test_strategy.py`, test-first, cases TC-1 to TC-8 (design.md#d-11; spec *A closed
  family stays closed*).
- [x] 0.4 The developer re-signs the scenarios the re-shape changed (marked in each delta's
  header). Record in `evidence/acceptance.md`: the re-sign-off; D-24 confirmed and D-30 rejected
  (owner, 2026-12-03); that design.md#d-55 supersedes the start condition signed on 2026-11-14;
  that its `operations-practice` and checkmake entries are superseded by design.md#d-48
  (design.md#d-54).
- [x] 0.5 Record the three rows that left as `accepted`: `devops.md` `ADQ`, `architecture.md`
  `ROB`, `modelling.md` `RSK`, with the reason of design.md#d-53; `make validate` green (spec *A
  family that left the EPIC*).

## 2. Stage 2: shaping (first)

- [x] 2.1 Preflight, step 1 of the loop, for `shaping.md` and the `epic-shape` delta against the
  live spec (design.md#algorithm--approach).
- [x] 2.2 Copy the gap row into `evidence/survey-shaping.md`; record #143 as `F-shaping-1`; run the
  survey searches for `epic-planning` and `clarity-gate` (design.md#d-5).
- [x] 2.3 Owner round, kinds 1 and 3; kind 1 asks only for failures beyond `F-shaping-1`
  (design.md#d-6).
- [x] 2.4 Baseline, before any skill edit: write the samples of design.md#d-15 (EPIC 1, EPIC 2,
  `qa-1.md`, `qa-2.md`, the complete PLAN 1) to `evidence/baseline/`; run IT-5 and the before
  half of IT-10; results in `evidence/baseline-shaping.md` (design.md#d-15).
- [x] 2.5 Write `skills/epic-planning/references/invariants.md`: the six kinds, the test rule and
  the #143 case replayed as worked example 1; no account of what an invariant is (design.md#d-4,
  design.md#d-51).
- [x] 2.6 `epic-planning` SKILL.md: the sentence in step 2 and the sentence in step 6 with the
  pointer to 2.5 and to the gate item, saying no accepted gap waives it; body measured before and
  after in `evidence/catch-shaping.md`; the `plan-invariants` entry in `tests/ownership.yaml`
  (design.md#d-4, design.md#d-52, design.md#d-15; spec *The shaping interview asks for
  invariants*, *The PLAN records invariants*; CK-2).
- [x] 2.7 The template: heading and comment, the `schema.yaml` bullet, then `make bundles`;
  `tests/test_bundle_gen.py` green (design.md#d-1, design.md#d-2, design.md#d-51; spec *The EPIC
  and PLAN templates speak plain language*; CK-1).
- [x] 2.10 *(new; after 2.7, before 2.8)* `clarity-gate`: checklist item 10 as D-52, the clause in
  *Reading the score*, and "(not checklist item 10's invariants clause)" in SKILL.md's exception
  sentence; the checklist stays 13 items under 4,096 bytes, the skill under 24,576
  (design.md#d-52; spec *The gate checks every write path*; CK-4).
- [x] 2.8 Baseline, after, at the stage's head commit: IT-6, IT-7, IT-8 and the after half of
  IT-10; on a miss revise 2.5, 2.6, 2.7 or 2.10 and repeat that run, at most twice
  (design.md#d-15).
- [x] 2.11 *(moved from 1.9)* The trace on the stage's tester run (INV-1, condition met): the
  report against Proven, written to `evidence/invariants-trace.md` (design.md#d-50; IT-9).
- [x] 2.9 Close, step 6 of the loop, for `shaping.md` (worked example 1 is the catch); the checker
  with CK-1, CK-2, CK-4, CK-5; the PR body in `evidence/pr-shaping.md` first, one PR into
  `develop` closing #143 (design.md#d-10, design.md#d-11, design.md#d-17).

## 1. Stage 1: documentation (second)

- [x] 1.1 Preflight for `documentation.md` and the `documentation-workflow` and `quality-checks`
  deltas: the rest of B's stage 1 and B's stage 2 are merged; read `quality/README.md` and the
  tester's brief as B left them; record each difference as a `D-n` (design.md#d-55).
- [x] 1.2 Copy the four gap rows into `evidence/survey-documentation.md`; run the survey searches
  (design.md#d-5; spec *A family's failures come from a recorded survey*).
- [x] 1.3 Tool runs: Vale and ls-lint into scratch; confirm the facts of D-8 first; run on `docs/`;
  write `evidence/toolrun-vale.md` and `evidence/toolrun-ls-lint-docs.md` (design.md#d-7,
  design.md#d-8, design.md#d-17; spec *A tool is adopted only after a run on a real tree*).
- [x] 1.4 Owner round, kinds 1 to 3; rules marked against Meaningfy's voice (design.md#d-6,
  design.md#d-39).
- [x] 1.5 *Fill only.* Tools on `PATH`, network for Vale's sync: fixture pairs and C-TC-9 to
  C-TC-12, C-IT-1, C-IT-2 for each adopted tool, red first; then the files and their
  `quality/README.md` rows; Vale in `docs/development/quality.md` and `CONTRIBUTING.md`; red and
  passed output kept (design.md#d-9, design.md#d-18).
- [x] 1.6 *Fill only.* The three facts and the skip note per check in its `quality/README.md` row;
  `technical-writing`: the `verify` step and one sentence per check with the naming rule, body
  measured before and after in `evidence/catch-documentation.md`; Vale in `dependencies.yaml`
  (design.md#d-12, design.md#d-39; `documentation-workflow` delta; CK-3).
- [x] 1.7 *Fill only, for `ADQ`, `ROB` or `RSK` with a failure:* the signed-off requirement, the
  worked example, the check in `technical-writing/references/` with its pointer (design.md#d-14).
- [x] 1.8 Close for `documentation.md`: `CLOSED_FAMILIES` red then green, rows, conditional
  requirements kept or deleted (an emptied delta's folder and *Capabilities* line go too), catch
  file, CHANGELOG (design.md#d-10, design.md#d-11, design.md#d-14).
- [x] 1.10 The checker with CK-3 and CK-5; the PR body in `evidence/pr-documentation.md` first; one
  PR naming #212 (design.md#d-17). Done in PR #428 (the checker's result line in
  `evidence/pr-documentation.md`).

## 6. Closing the EPIC

- [x] 6.1 DEC-7's four proofs in `evidence/acceptance.md`: the catch files; `shaping.md` and
  `documentation.md` in `CLOSED_FAMILIES`; `evidence/invariants-trace.md`; the two tool-run
  summaries (design.md#d-18, design.md#d-50).
- [x] 6.2 The acceptance demo offered to the developer: the invariants path on worked example 1,
  from the interview to the gate; the verdict, or the skip, in `evidence/acceptance.md`
  (design.md#d-15).
- [x] 6.3 Archive after B while a `quality-checks` requirement is left in this change
  (design.md#d-50).

## Withdrawn by the re-shape (design.md#d-48)

- 1.9 → 2.11. Stage 3, 3.1 to 3.9: `devops.md` `ADQ` → 0.5; #216 closed by the owner. Stage 4,
  4.1 to 4.5: `architecture.md` `ROB`, `modelling.md` `RSK` → 0.5. Stage 5, 5.1 to 5.4: no row left
  (`ui-testing`).

## Roadmap

In the order of design.md#d-55.

- [x] 0.1 · [x] 0.2 · [x] 0.3 · [x] 0.4 · [x] 0.5
- [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6 · [x] 2.7 · [x] 2.10 · [x] 2.8 · [x] 2.11 · [x] 2.9
- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7 · [x] 1.8 · [x] 1.10
- [x] 6.1 · [x] 6.2 · [x] 6.3

## Verification

Per stage: `make validate` green, `openspec validate activity-test-profiles --strict`, the
checker's verdict. For the EPIC: the four proofs and the developer's verdict.
