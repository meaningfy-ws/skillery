# Hand-over: scenario-runner, after stage 6

## Done
Stage 6 (tasks 6.1 to 6.10), no spend: 0 of 36 runs, $0 of the $0.50 ceiling under `A-3`. 6.1: row
`A-3` is there and correct, and `tests/test_scenario_approvals.py` passes. 6.2: D-34's condition
failed, `git log 6c68f77a^..X -- <F>` lists three commits of other changes (`a5e1e45c`, `be2ddce7`,
`3a098fdd`), so no plugin was built and 6.3 and 6.4 are skipped (D-43). 6.5 to 6.9: every case C-1
to C-5 is "not measured: kept", no line removed, no spec delta (D-44). 6.10: CHANGELOG line added.
Evidence: `evidence/check-scope.md`, `evidence/decisions-log.md`. Stage 6 ran no checker or reviewer
(a lead-only stage: no code, no model run); the full gates on the head commit are the check.

## Decided since the PLAN
D-43 and D-44 (`evidence/decisions-log.md`).

## Open
- Owner: D-34's condition cannot be met by waiting (the commits are in history). Amend D-34 (for
  example, *before* = X with only the lines of `6c68f77a` reversed by hand) and `A-3` stays unspent
  for tasks 6.2 to 6.4; or leave the measurement unmade.
- Owner: stage 5's open items stand: a further kept run of `small-plan-one-task` under `A-2`, row
  `A-4` (OQ-12), OQ-3 (Langfuse).
- Owner, not blocking: OQ-7, OQ-10, OQ-13, OQ-3.
- Under the floor from stage 4 (still no issue opened): see the last lines of the stage 4 entries in
  `evidence/decisions-log.md`.
- Acceptance, docs and archive (the last stage's close) wait on those owner answers.

## Closed
2026-12-17, owner decision: skillery development is halted, so the EPIC is archived as delivered.
The D-34 measurement, a further `A-2` run, `A-4` and OQ-3 are left unmade; `A-2`, `A-3` and `A-4`
stay unspent. Acceptance stays "partly met" (`evidence/acceptance.md`). The open todos in
`tasks.md` stay open, unowned, with the archive.

## Prompt
Start on sonnet. Act as the team lead of openspec/changes/scenario-runner in meaningfy-ws/skillery:
read handover.md and tasks.md, load epic-delivery, and run the close of the EPIC on
`feature/scenario-runner` in the worktree `.worktrees/scenario-runner` (one branch per EPIC); take
the claim first: skills/meaningfy-git-workflow/scripts/worktree_claim.py take stage --task 6.1.
Models run only under rows A-2, A-3, A-4 of inputs/approvals.md; without the row, stop at that task
and say so.
