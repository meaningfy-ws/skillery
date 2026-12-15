# Hand-over: scenario-runner, after stage 1

## Done
Stage 1, PR #559 (merged by the merge command after this note): tasks 1.1 to 1.12. Full gates on `d30ff74`: make validate, make validate-spine, openspec validate --strict, all PASS. The review found 1 Critical; the tester wrote 64 tests (3 findings accepted); four Criticals were fixed (D-19 to D-22). The checker passed. 13 findings under the floor are in issue #560.
Merged PRs of this EPIC: #559.

## Decided since the PLAN
D-15 to D-24, now in [evidence/delivery-decisions.md](evidence/delivery-decisions.md).

## Open
Blocks stage 2: row `A-1` in `inputs/approvals.md` (OQ-1). Task 2.1 is an owner action; no agent writes it; the owner sets the cap, the ceiling and the models.
Not blocking: OQ-3 (Langfuse keys); OQ-7 (the owner validates DEC-3 to DEC-20).

## Next
Stage 2, the spike (tasks 2.1 to 2.3). It runs models and starts only after the owner writes the dated row `A-1`. Task 2.2 now also checks the deny rule with a deliberate read attempt of the login, and names the budget-stop field and the login-expiry signal (OQ-9). Read first: tasks.md §2, evidence/delivery-decisions.md.
Notes: the worktree has no `pyproject`; set up with `make install`. `AGENTS.md` has no Checks block; the full gates are `make validate` and `make validate-spine`.

## Prompt
On feature/scenario-runner: Act as coordinator of stage 2 of openspec/changes/scenario-runner in meaningfy-ws/skillery once row A-1 is in inputs/approvals.md: read handover.md and tasks.md, load epic-delivery, follow its stage loop; build on feature/scenario-runner in the Orca worktree scenario-runner.
