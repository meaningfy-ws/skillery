# Hand-over: scenario-runner, after stage 4

## Done
Stage 4 (tasks 4.2 to 4.8, no model run), PR #639 (merged by the merge command after this note).
Merged PRs of this EPIC: #559, #568, #570, #590, #608 (task 4.5(a), direct), #639.
`stage-check`'s gate-evidence defect is closed on `develop` (PR #608).

## Decided since the PLAN
D-32 to D-35 (design.md); the delivery decisions of stages 3 and 4 are in
`evidence/decisions-log.md`.

## Open
none

## Next
Stage 5, task 5.1 (diagnostic run with `--keep`, under `A-2`), then 5.2 to 5.7. Read first: tasks.md §5,
design.md D-33 and Example 1, `inputs/approvals.md` rows `A-2` and `A-4`.
Rows: stage 5 runs under `A-2` (11 of 12 runs left, $29.73 of $30); task 5.5 needs `A-4` (OQ-12);
stage 6 needs `A-3` (OQ-11, recommended 36 runs, $0.50). Without the row, stop at that task.
Under the floor in stage 4 (follow-up list, no issue opened yet; the last two lines of the stage 4
entries in `evidence/decisions-log.md`): a re-encoded or line-split token, a whitespace-only token,
`--keep` dest inside `work/`, the transcripts or with `..`, a dangling-symlink login; a `--keep` that
kept nothing exits 0; `keep` grows `home.py` and `run.py` calls a private `home` function.
For the owner, not blocking: OQ-7, OQ-10, OQ-13, OQ-3.
Environment: a `uv run` in the worktree repoints `.venv/bin/python`; if `make validate` says "No
module named pytest", `rm -rf .venv && make install`.

## Prompt
Start on sonnet. Act as the team lead of openspec/changes/scenario-runner in meaningfy-ws/skillery:
read handover.md and tasks.md, load epic-delivery, deliver stage 5 (tasks 5.1 to 5.7) on a new branch
`feature/scenario-runner-stage-5` from `develop` in the worktree `.worktrees/scenario-runner`; take the
claim first: skills/meaningfy-git-workflow/scripts/worktree_claim.py take stage --task 5.1. Models run
only under rows A-2, A-3, A-4 of inputs/approvals.md; without the row, stop at that task and say so.
