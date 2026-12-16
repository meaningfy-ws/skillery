# Hand-over: scenario-runner, after stage 5

## Done
Stage 5 (tasks 5.1 to 5.7), one kept diagnostic run, one confirming run, three baseline runs, all
under `A-2` (6 of 12 runs, $1.10 of $30). `shape-lint-size` has its `baseline.json` (score 1.0, three
runs, `compare` gives PASS). `small-plan-one-task`: cause H3 (`pytest` not on the scratch PATH,
`python3 -m pytest` denied), fixed in `scenario.yaml` test first (D-39); the confirming run still
scored 0.0, so the scenario is cut with no baseline (D-40). 5.5 skipped (no row `A-4`, D-41); 5.6
skipped (OQ-3 open, D-42). Evidence: `evidence/delivery-diagnosis.md`, `evidence/acceptance.md`.
CI on PR #642 caught a stage 4 defect: `home._holds_token` used `Path.walk` (Python 3.12 and later;
CI runs 3.11), fixed with `iterdir` and a test. The stage ran no checker or reviewer: the dispatch allowed no helper workers; the full gates on the
head commit are the check.

## Decided since the PLAN
D-39 to D-42 (`evidence/decisions-log.md`).

## Open
- Owner: `small-plan-one-task` still scores 0.0 and its second cause is unread (the confirming run
  was not kept). Approve one more kept run under `A-2` (6 runs left), or leave it cut.
- Owner: row `A-4` (OQ-12) for the live deny probe; OQ-3 (Langfuse) for the upload of the baseline.
- Owner, not blocking: OQ-7, OQ-10, OQ-13, OQ-3.
- Under the floor from stage 4 (still no issue opened): see the last lines of the stage 4 entries in
  `evidence/decisions-log.md`.
- Environment: this machine's root volume ran out of inodes during the gates (`/tmp/pytest-of-lps`
  held about 140,000 files); old pytest temp folders were removed. An empty `semgrep-mcp/` folder
  appeared in the worktree root and fails `make lint` (`top_level_folders`): remove it with `rmdir`.

## Next
Stage 6, task 6.1 (row `A-3`, OQ-11, owner): without that row no model runs; stop at 6.1 and say so.
Read first: tasks.md §6, design.md D-34 and D-35, `inputs/approvals.md`.

## Prompt
Start on sonnet. Act as the team lead of openspec/changes/scenario-runner in meaningfy-ws/skillery:
read handover.md and tasks.md, load epic-delivery, deliver stage 6 (tasks 6.1 to the end) on
`feature/scenario-runner` in the worktree `.worktrees/scenario-runner` (one branch per EPIC); take the
claim first: skills/meaningfy-git-workflow/scripts/worktree_claim.py take stage --task 6.1. Models run
only under rows A-2, A-3, A-4 of inputs/approvals.md; without the row, stop at that task and say so.
