# Hand-over: scenario-runner, after stage 2

## Done
Stage 2, PR #568 (merged by the merge command after this note): tasks 2.1 to 2.3. Spike of `shape-lint-size`, three runs under `A-1`: $0.128, $0.142, $0.153, total $0.42; `start_tokens` 21,054 (21,062 in run 3); all statuses `ok`. Checks: cap held, the owner's login unchanged, no hit in the project transcripts, deny of Read and Grep confirmed (Glob, Edit, Write and `Bash(git *)` not covered). The review found 1 Critical (the merge conflict, fixed) and 6 Important, handled by D-30. The stage check passed. All three scores are 0.0 (D-29): the score reads the wrong layout. Full gates on the head of PR #568: make validate, make validate-spine, openspec validate --strict, all PASS.
Merged PRs of this EPIC: #559, #568.

## Decided since the PLAN
D-15 to D-30, now in [evidence/delivery-decisions.md](evidence/delivery-decisions.md).

## Open
Blocks stage 4: row `A-2` in `inputs/approvals.md` (OQ-2); the owner writes it.
Not blocking: OQ-3 (Langfuse keys); OQ-7 (the owner validates DEC-3 to DEC-20).

## Next
Stage 3: compare, accept, affected, upload, the delivery scenario (tasks 3.0a to 3.11). It runs no model. Start with 3.0a to 3.0c (D-30): the score reads the real layout, the token scan fails closed with a `scanned` field, the deny probe covers Glob, Edit and Write. Read first: tasks.md §3, evidence/spike.md, evidence/delivery-decisions.md (D-29, D-30).
Notes: the worktree has no `pyproject`; set up with `make install`. `AGENTS.md` has no Checks block; the full gates are `make validate` and `make validate-spine`. Findings under the floor: issue #560.

## Prompt
On feature/scenario-runner: Act as coordinator of stage 3 of openspec/changes/scenario-runner in meaningfy-ws/skillery: read handover.md and tasks.md, load epic-delivery, follow its stage loop; build on feature/scenario-runner in the Orca worktree scenario-runner. No model run is needed or allowed.
