# Seed: a lighter review, restructured (split from delivery-economy, 2026-12-13)

The owner re-planned on 2026-12-13 ("yes, re-plan AR and DE now"): `delivery-economy` closes after
its stage 1; its stage 2, which edits the navigator's lens ids and the `reviews` block of
`epic-delivery.workflow.json` that `workflow-engine` owns until its task 4.1, becomes this EPIC, so
no stage waits for another EPIC's stage (`flow-delivery`, seed item 1).

**Starts after:** `workflow-engine` is archived. Nothing else.

**Source:** `delivery-economy`'s stage 2 as re-shaped on 2026-12-13 (DEC-14 to DEC-20, re-gated in
its `evidence/clarity-gate.md`): design D-5, D-6, D-7, D-14, D-15; plan tables T-2 and T-5; the
`pr-review-modes` delta and the stage 2 parts of the `epic-delivery` delta. Anchors below point to
`delivery-economy`'s files, archived on 2026-12-13 under
`openspec/changes/archive/2026-12-13-delivery-economy/`. Its closing session moved those delta
parts into this change's `specs/`; the MODIFIED requirements carry the final text of all stages and
apply on top of the living specs.

**Also feeds it:** the review-efficiency investigation the owner asked for on 2026-12-13 (reviewers
accepted 41 of 462 findings, the checker 2 of 34:
`../../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md`). Its result is read at shaping, before task
2.1.

**Open from delivery-economy:** the owner's sign-off of the new and changed scenarios of the re-shape.

## The moved tasks, word for word (delivery-economy tasks.md, stage 2)

- [ ] 2.1 Entry: `workflow-engine`'s task 4.1 is on `develop` and its merge gate leaves out the hand-over note (O-1); re-read the migrated file and `reviewError`; check the siblings as in 1.1; rewrite `tests/features/review-sets.feature` to the new sets before any build (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`). **Accept:** one line in the PR body and the feature names no old set; otherwise the stage does not start.
- [ ] 2.2 Navigator, test-first: `LENSES` as the three ids with the D-14 map in the error, `epic_end`, a `small_stage` with 0 reviewers, the ceiling; the invariant test against `meaningfy-code-review`'s table (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`, `design.md#invariants`). **Accept:** `make mods` green with the navigator rows of `plan-tables.md#t-2-tests-written-moved-or-rewritten`.
- [ ] 2.3 The `reviews` block and the `apply` criteria (`matrix` and `model-matrix.json` unchanged), worded for the merge policy (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`). **Accept:** the file loads with no report; `plan-tables.md#t-5-the-review-sets` holds in the test.
- [ ] 2.4 `epic-delivery`: review sets by pointer, the lens-to-role rule (`team-and-briefs.md:17`) and one result line per lens from a grouped run (`team-and-briefs.md:57`), the small-stage count and PR line, the security-surface line on every stage, the tester's condition and its brief with the security checklist, the scoped epic-end input with its commands, the list of merged PRs in the hand-over note, the floor's issue, the option *fix every finding*, reviewer brief with the skip list (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`, `design.md#d-7-the-floors-list-moves-to-one-follow-up-issue-dec-7`). **Accept:** no sentence of the skill names the old sets or repeats the file's table.
- [ ] 2.5 The one edit of `meaningfy-code-review` (three lenses, the four-step diff-driven procedure, cap, calibration), with `agents/code-reviewer.md` and its feature (`design.md#d-6-one-edit-of-meaningfy-code-review`). **Accept:** `make lint` green; refusal text and the D-14 answer equal in agent, feature and delta; the skill's body is smaller than before.
- [ ] 2.6 Live text that names a lens or an old set: the files of T-1 stage 2, `navigator.md` with the `head-runs` example, `trigger_probes.yaml`, `epic-delivery.feature` (`design.md#d-14-the-id-map-and-old-references-dec-14`, `design.md#d-3-ci-lanes-all-drops-t3-only-the-engines-merge-gate-must-follow`). **Accept:** a search for `\bL[1-5]\b` outside `openspec/changes/archive/`, old result lines and the CHANGELOG map finds only levels, not lenses, each listed in the PR body.
- [ ] 2.7 `session-retrospective`: the *Review cost* section, test-first (`design.md#d-15-the-review-cost-record-dec-19`). **Accept:** its row of `plan-tables.md#t-2-tests-written-moved-or-rewritten` is green.
- [ ] 2.8 CHANGELOG with **BREAKING** for the ids (with the D-14 map), the sets and the cap; `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-12-deltas-and-order`). **Accept:** all green.
- [ ] 2.9 Run `review-sets.feature` and `review-report-cap.feature` by hand (`design.md#d-6-one-edit-of-meaningfy-code-review`). **Accept:** both reports are in `evidence/acceptance.md`.
- [ ] 2.10 At the start of stage 3, before anything is archived: run the *Review cost* report over stage 2's own sessions and write `evidence/review-cost.md` (`design.md#d-15-the-review-cost-record-dec-19`). **Accept:** the file holds runs, tokens and accepted findings per lens for stage 2.

## Note for shaping

Task 2.1's entry becomes a stage-start check (the engine is archived by then). Task 2.10 moves to
this EPIC's close, before its archive, since stage 3 is now another EPIC.
