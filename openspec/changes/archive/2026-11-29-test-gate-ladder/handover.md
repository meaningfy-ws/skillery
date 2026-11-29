# Hand-over: test-gate-ladder, after stage 1

## Done
Stage 1 (tasks 1.1 to 1.6) is delivered in PR #401: the gate ladder in `test-strategy`, parallel
test sessions in `project-setup`, the stage-loop citation, the single-home test and the replay
(`evidence/replay.md`, no gap). One review pass (L2+L3), one fix pass (DD-4), full gates twice.

## Decided since the PLAN
DD-1 to DD-4 in `deviations.md` (lead's delivery decisions, for the developer to validate).

## Open
- #402: the three `test_quality` ruff errors (pre-existing; they appear wherever ruff 0.17.5 is
  installed). `make validate` is red on them until it is fixed.
- The comment on #363 is drafted in the PR body; it is posted only with the developer's OK.
- Under the floor, for a later wording pass: `make test-seed` has no "where the project has it"
  (#363 adds the target); the stage-loop citation's form; two borderline colour cuts in
  `architecture-guardrails.md` and `interview.md`.
- #363 and #366 follow this EPIC, in that order.

## Next
Close: accept (SMALL; the demo may be skipped, recorded in `evidence/acceptance.md`), docs owed
(`evidence/docs-owed.md`), then archive per `spec-stewardship`.

## Prompt
Act as the team lead. Close openspec/changes/test-gate-ladder from handover.md: acceptance, docs
owed, archive.
