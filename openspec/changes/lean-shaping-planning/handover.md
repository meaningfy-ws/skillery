# Hand-over: lean-shaping-planning, after stage 3

## Done
Stage 3 (tasks 3.1 to 3.10), PR #615 (merged by the merge command after this note): `epic-planning` is
15,329 bytes with `references/plan-shapes.md`; one session in `epic-planner`; lean templates; delivery
decisions live in `evidence/decisions-log.md`; `change_budget` and `plan_lint` are blocking;
`.lean-migration-pending` lists the 12 other active changes.
Merged PRs of this EPIC: #611, #612, #614, #615.

## Decided since the PLAN
D-17 to D-19 (`evidence/decisions-log.md`, Delivery decisions). Findings under the floor: #613.

## Open
None.

## Next
Stage 4, task 4.1: one PR per id of `.lean-migration-pending` (D-9; skip a held change), then 4.2 and 4.3 together.
Read first: `tasks.md` §4, `design.md` D-9, D-10, the templates and `plan-shapes.md`. Issue #613 item 5 closes at 4.2.
A fresh worktree needs `make install` (if it stops on `.venv/bin/activate.csh`, run the `pip install` line of the Makefile instead) and then `rm -rf skillery_roadmap.egg-info` before `make lint`; Serena is bound to the `develop` checkout, so builders in a worktree use Read and Grep.

## Prompt
On `feature/lean-shaping-planning` (up to date with `develop`), start on opus (guardrails §5). Act as the team lead. Deliver stage 4 of openspec/changes/lean-shaping-planning from handover.md.
