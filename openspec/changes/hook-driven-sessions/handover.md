# Hand-over: hook-driven-sessions, stage 1 under way (task 1.1 done)

## Done
Task 1.1, commit `d260ca07`: `skills/epic-delivery/scripts/check-handover.py` holds the hand-over content rules (`HEADINGS`, `headings`, `section`, `check_handover`) moved out of `tests/test_handover.py`, plus the `Accept` rule for the last stage's `Next`; the test imports the script by path. `make validate` exited 0 (1598 node tests, python and lint checks). No code review yet: the plan has one stage PR for tasks 1.1 to 1.4, so review runs there. The EPIC is shaped and its PLAN gated (`evidence/clarity-gate.md`).

## Decided since the PLAN
Nothing: task 1.1 followed the PLAN as written (D-1, D-12, INV-2).

## Open
- Q1 to Q6 of `design.md` *Open Questions*: the owner answers them in the closing decision round (not blocking stage 1).
- After the release: the owner installs the hooks from `orca-bot.md` and runs `tests/manual/merge-starts-next-stage.feature`, recording it in `evidence/acceptance.md` (D-11).
- GitNexus index is stale (65 commits behind); the impact results are pasted in `tasks.md`.

## Next
Stage 1, task 1.2: `--pr <n> --repo <r>` mode in `check-handover.py` with `tests/test_check_handover_pr.py` and `tests/gh_fake.py`; then 1.3 (`stage-feed.py`) and 1.4 (`stop-gate.py`, the riskiest, its own builder). Read first: `tasks.md` §1, `design.md#d-1` to `#d-3`, INV-1 to INV-5.

## Prompt
On feat/hook-driven-sessions: Act as coordinator of stage 1 of openspec/changes/hook-driven-sessions in meaningfy-ws/skillery: read handover.md and tasks.md, load epic-delivery, follow its stage loop from task 1.2 (1.1 is done); build on feat/hook-driven-sessions in the worktree `.worktrees/hook-driven-sessions` of the skillery repository (worktrees live only under `.worktrees/`).
