# Hand-over: delivery-economy, after stage 1

## Done
Stage 1, PR #459 (draft, into `develop`; merged by the merge command after this note, once the
owner approves). Tasks 1.1 to 1.7 ticked. Rebased onto `develop` after #458. Gates on the last code
commit `ca662e13`: `make validate` green (pytest 1847 passed, 25 skipped; mods 745 + 310 passed),
`make validate-spine` green, `openspec validate --strict` valid. Review: two grouped runs (L1+L2,
L3+L4+L5), 24 findings, 2 accepted as Critical and fixed; the checker's verdict and the floor list
are in the PR body. Task 1.6's run is in `evidence/acceptance.md`.

## Decided since the PLAN
- D-16 (owner, 2026-12-13): a cancelled check stops a `local-gates` merge even with no step; fixed
  in `cee837f3`, full gates green. The two Critical re-labels are in `1ee2be1e`, `ca662e13`.
- The owner approved the merge of #459 under `merge-on: ci`.
- `tests/features/epic-delivery.feature:118` ("watch-and-merge command") goes to task 2.6.
- O-3: P-0009 restated as `merge-on: local-gates; ci-lanes: partial` on branch
  `docs/p-0009-merge-policy`, to merge after #459.

## Re-planned 2026-12-13 (owner)
This EPIC closes after stage 1. Stage 2 moved to `review-restructure` (after `workflow-engine` is
archived), stage 3 to `test-control` (after `role-rules` is archived); their seeds carry the tasks
word for word. O-2 and O-4 moved to `test-control`; the sign-off of the stage 2 re-shape scenarios
moved to `review-restructure`. Retrospective counts: [`evidence/retro-2026-12-13.md`](evidence/retro-2026-12-13.md).

## Next
§4 of `tasks.md`: split the deltas, docs for stage 1, archive. Read
[`spec-stewardship`](../../../skills/spec-stewardship/SKILL.md) for the archive.

## Prompt
Act as the team lead. Close openspec/changes/delivery-economy by §4 of its tasks.md, in a new
worktree on a branch from develop: move the stage 2 delta parts to openspec/changes/review-restructure
and the stage 3 parts to openspec/changes/test-control, add the missing stage 1 docs, archive with
spec-stewardship. Ask me nothing (rule P-0010): commit, push, open the PR and merge it once make
validate and make validate-spine are green and the review is done.
