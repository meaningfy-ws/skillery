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
- Two amounts, as dated rows in `inputs/approvals.md`: 2 calibration runs, then 30 (D-6).
- The worktree's changes under `skills/`, `CHANGELOG.md`, `tests/test_check_scope.py` and the new
  `check-scope.md` are the draft. They stay out of any commit until *before* has run (D-7);
  `inputs/draft.patch` holds an earlier copy.
- The worktree `../as-check-scope` (branch `feature/check-scope-lessons`) is behind the planning
  branch, which holds its commits: fast-forward it first; the draft files are not touched by that.

## Next
Task 1.3, after the approval.

## Prompt
Deliver openspec/changes/evidence-scope from its handover.md in the worktree ../as-check-scope.
Fast-forward it to the planning branch, then start at task 1.3 once the calibration is approved. Run no model, commit nothing and push nothing
without my yes.
