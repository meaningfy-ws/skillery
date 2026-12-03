# Hand-over: activity-test-profiles, after stage 2

## Done
Section 0 and stage 2 (shaping), PR #421, merged after this note with `gh pr merge --admin` by the
developer's grant (design D-56). #143 closes with it.

## Decided since the PLAN
D-56 to D-63 (design.md, Delivery decisions).

## Open
- Next in the order is not this change. Design D-55: the rest of B's stage 1, then B's stage 2
  (`harden-checks-and-tests`), then this change's stage 1.
- Under the floor in D-62, for a later pass:
  - the `plan-invariants` tripwire pattern matches no text;
  - the six kinds are copied in the checklist, the template and the `CHK-149` row;
  - four test-helper tidy-ups in `tests/test_test_strategy.py`.
- `.venv` needs `requirements-quality.txt` (Hypothesis) for the INV-1 property to run locally;
  CI skips it and relies on TC-1..9.
- Open issue #415 (merge only on green CI) is the conflict D-56 overrode for this stage.

## Next
Stage 1 (documentation), task 1.1, once B's stage 2 is merged. Read first: tasks.md §1,
design.md D-55, D-7, D-8, specs/documentation-workflow and specs/quality-checks.

## Prompt
Act as the team lead. Deliver stage 1 of openspec/changes/activity-test-profiles from handover.md,
after checking that harden-checks-and-tests stage 2 is merged.
