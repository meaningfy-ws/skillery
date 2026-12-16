# Hand-over: scenario-runner, re-shaped 2026-12-16 as the main EPIC of group A

## Done
Stages 1 to 3 (PRs #559, #568, #570) and the score fix #590; task 4.1 (row `A-2`, one cost probe:
`ok`, $0.27, score 0.0). Re-shaped 2026-12-16 (DEC-21 to DEC-29): main EPIC of the measurement group;
`evidence-scope`, `evaluate-catalogue` and `context-economy` parked. PLAN re-derived into stages 4
to 6, attacked and re-gated: run 3 8.5, run 4 9.1, pass (`evidence/clarity-gate.md`).

## Decided since the PLAN
D-15 to D-31, in `evidence/decisions-log.md` (Delivery decisions); the re-shape's DEC-21 to DEC-29
(`proposal.md`) and D-32 to D-35 (`design.md`).

## Open
- Stage 4 needs nothing from the owner. Stage 5 runs under `A-2` (11 of 12 runs left, $29.73 of $30);
  task 5.5 needs row `A-4` (OQ-12). Stage 6 needs row `A-3` (OQ-11, recommended 36 runs, $0.50).
- For the owner, not blocking: OQ-7 (validate DEC-3 to DEC-29), OQ-10 (was the merge of `6c68f77a`
  before *before* intended?), OQ-13 (the fake Langfuse record of stage 3), OQ-3 (Langfuse keys for
  scenario uploads).
- Live on `develop` until task 4.5 lands: `stage-check` fails gate evidence "not on the head of the
  diff range", which fails every stage of two or more tasks (`evidence-scope` D-3).

## Next
Stage 4, task 4.2, then 4.3 to 4.8 (no spend); 4.5 first if the stage-check defect bites a delivery.
Read first: tasks.md §4, design.md D-32, D-33, INV-6, `evidence-scope` D-3 and D-8 (its `design.md`,
frozen). Re-index GitNexus first (`npx gitnexus analyze --skip-agents-md`): on 2026-12-16 it did not
hold `tools/scenarios/`.
Notes: set up with `make install`; the full gates are `make validate` and `make validate-spine`.

## Prompt
On a new branch `feature/scenario-runner-stage-4` from `develop`: Start on sonnet. Act as the team
lead of openspec/changes/scenario-runner in meaningfy-ws/skillery: read handover.md and tasks.md, load
epic-delivery, deliver stage 4 (tasks 4.2 to 4.8, no model run) in the worktree
`.worktrees/scenario-runner` (worktrees live only under `.worktrees/`). Stages 5 and 6 run models only
under rows A-2, A-3, A-4 of inputs/approvals.md; without the row, stop at that task and say so.
