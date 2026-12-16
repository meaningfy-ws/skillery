# Hand-over: evidence-scope, tasks 1.1 to 1.4 done, calibration next (2026-12-15)

## Done
EPIC and PLAN (gate 9.1). Tasks 1.1 to 1.4 (ticked in `tasks.md`): the five cases and their graders
(`tests/evals/evidence-scope/`, `evidence/cases.md`), the owner's reading of the graders recorded,
`tools/outcome_upload.py` with `tests/test_outcome_upload.py` (network stubbed; no keys, no upload), and the
dataset `evidence-scope` with its five items. The earlier PRs of this EPIC are merged (#584, #585). This
hand-over is the first PR that carries the upload tool to `develop`. Local gates were not re-run on this
branch after it was rebuilt from `develop`; CI is the check.

## Decided since the PLAN
D-8: five lines, and one for `formal-reasoning`, from the second reading; task 2.2 writes them together with
D-3's corrections.

## Open
- The calibration is approved (2 runs, $1 in total, row in `inputs/approvals.md`, 2026-12-15); the 30 runs are
  not: the owner sets that amount after the calibration (D-6).
- The owner signs off what round 3 added to `specs/` ([`inputs/qa.md`](inputs/qa.md)).
- The draft text of the rule (changes under `skills/`, `CHANGELOG.md`, `tests/test_check_scope.py`, the new
  `skills/test-strategy/references/check-scope.md`) is deliberately not in this PR (D-7): it stays out of any
  commit until *before* has run. It is held in `inputs/draft.patch` and, as uncommitted-for-merge work, on the
  branch `feature/check-scope-lessons` (worktree `../as-check-scope`, commit `45ef42ee`, a `wip:` commit).
- Langfuse keys (D-9, DEC-9) were the owner's, for task 1.4; they stay out of the repository.

## Next
Task 1.5, the calibration: 2 runs under the approved row, then record unit cost and CLI version in
`inputs/approvals.md` and the experiment name in `evidence/cases.md`. Then ask the owner for the amount for the 30
runs (2.1). Read first: `tasks.md` section 1, `design.md` D-6, D-7 and D-9.

## Prompt
On feature/evidence-scope: Act as coordinator of stage 1 of openspec/changes/evidence-scope in meaningfy-ws/skillery: read handover.md and tasks.md, load epic-delivery, follow its stage loop from task 1.5; build on feature/evidence-scope in the worktree `.worktrees/evidence-scope` of the skillery repository (worktrees live only under `.worktrees/`). Run no model beyond the calibration row in inputs/approvals.md; the 30 runs need the owner's amount first.
