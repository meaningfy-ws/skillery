# Hand-over: evidence-scope, cases written, nothing measured (2026-12-12)

## Done
EPIC and PLAN (gate 9.1). The paper read completely ([`inputs/seed.md`](inputs/seed.md)). Tasks 1.1 and
the writing part of 1.2: five cases under `tests/evals/evidence-scope/` and `evidence/cases.md`,
merged into the planning branch `docs/shape-agent-runtime-and-delivery-economy` on 2026-12-12.

## Decided since the PLAN
D-8: five lines, and one for `formal-reasoning`, from the second reading. They are not in the
worktree's draft text yet; task 2.2 writes them together with D-3's corrections.

## Open
- The owner reads the graders in `evidence/cases.md` (the rest of task 1.2).
- The owner signs off what round 3 added to `specs/` ([`inputs/qa.md`](inputs/qa.md)).
- The calibration is approved (2 runs, $1 in total, row in `inputs/approvals.md`, 2026-12-15); the 30 are
  not: the owner sets that amount after the calibration (D-6).
- The Langfuse keys (D-9, DEC-9): the owner's, before task 1.4. Until then task 1.3 can be built and tested.
- The worktree's changes under `skills/`, `CHANGELOG.md`, `tests/test_check_scope.py` and the new
  `check-scope.md` are the draft. They stay out of any commit until *before* has run (D-7);
  `inputs/draft.patch` holds an earlier copy.
- The worktree `../as-check-scope` (branch `feature/check-scope-lessons`) is behind the planning
  branch, which holds its commits: fast-forward it first; the draft files are not touched by that.

## Next
Task 1.3 (the upload tool, test first), then 1.4 once the keys are given, then 1.5 (the calibration).

## Prompt
Deliver openspec/changes/evidence-scope from its handover.md in the worktree ../as-check-scope.
Fast-forward it to the planning branch, then start at task 1.3. The calibration is approved; run no other model.
