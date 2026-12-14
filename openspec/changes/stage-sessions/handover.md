# Hand-over: stage-sessions, after stage 2

## Done
Stage 2, PR #526 (merged by the merge command after this note): tasks 2.1 to 2.13. Impact lines
pasted at planning and none run in delivery, bundled builders for small tasks, traceability in the
correctness lens, the narrow verifier (`stage-check`, workflow check entry, stage loop), the tester
mapped per invariant, stage-2 scenarios, changelog. Full gates `PASS make validate @0c887f1`; review
skipped (small stage, 113 lines), the verifier once (3 stale lines fixed, D-31).

## Decided since the PLAN
D-27 to D-31 (design.md, Delivery decisions). D-27 defers task 2.14.

## Open
- Task 2.14 (collapse the three identical LARGE-and-up review entries) is not done: it needs a `same_as` field in `reviewError`, `types.d.ts` and `dispatch.ts`, a schema change the no-gos exclude (D-27). The developer decides: drop it or open a follow-up EPIC.
- OQ-2 re-measure with `token_anatomy.py` one week after the stage-1 merge; OQ-3 branch protection must allow `--admin` (owner).
- The navigator warned on every stage-2 commit (no `test-driven-development` skill loaded, no recorded `full-gates` result because the gate ran through `quiet-gate.sh`); `deviations.md` lists them.
- Stage-1 follow-ups under the floor are unchanged (see the stage-1 note in git history).

## Next
Stage 3, task 3.1. Read first: tasks.md §3, design.md D-12, D-13, specs/ (role-inventory, agent specs). Stage 3 renames `checker` to `verifier`: the workflow role `checker` stays (D-7, RISK-6).

## Prompt
Start on sonnet (guardrails §5). Act as the team lead. Deliver stage 3 of
openspec/changes/stage-sessions from handover.md; first line `mark: change=stage-sessions phase=deliver stage=3`.
