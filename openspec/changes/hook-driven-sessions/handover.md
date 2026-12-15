# Hand-over: hook-driven-sessions, after stage 1

## Done
Stage 1, PR #598 (merged by the merge command after this note): `check-handover.py` holds the hand-over rules and its `--pr <n> --repo <r>` mode (`fetch_pr_change`, `check_pr`), `stage-feed.py` and `stop-gate.py` with their tests and `tests/gh_fake.py` (tasks 1.1 to 1.4). Full gates (`make validate`, `make validate-spine`) green on `49ec205` (after merging develop); one review pass (correctness, design) found no Critical finding, and its Warnings are in follow-up issue #599.

## Decided since the PLAN
none (design.md, Delivery decisions).

## Open
none

## Next
Stage 2, task 2.1. Read first: tasks.md §2, design.md D-5 to D-11, specs/stage-automation/spec.md. Owner items (Q1 to Q6, the install and the `@manual` run) stay in tasks.md *Open todos*.

## Prompt
On feature/hook-driven-sessions: Act as coordinator of stage 2 of openspec/changes/hook-driven-sessions in meaningfy-ws/skillery: read handover.md and tasks.md, load epic-delivery, follow its stage loop from task 2.1 (stage 1 is merged); work in the worktree `.worktrees/hook-driven-sessions` of the skillery repository.
