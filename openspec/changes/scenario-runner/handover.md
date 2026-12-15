# Hand-over: scenario-runner, stage 4 parked after the cost probe

## Update (2026-12-15, stage 4 started, then parked)
- PR #590 merged: the `small-plan-one-task` score now needs `goodbye()` built and `test_goodbye` present (issue #571, Important item 1). The untouched input scores 0.00.
- Row `A-2` written (task 4.1) on the owner's written instruction: scope `shape-lint-size`, `small-plan-one-task`; claude-sonnet-5-5; 12 runs; cap 5; ceiling 30. Nothing else was edited in `inputs/approvals.md`.
- Task 4.2 cost probe run once (run `3994c5f23bb0`): status `ok`, cost 0.2748 USD (far under the cap, so no D-n cut for cost), 1 session, 1 worker, 0 reviews, `deliver/1` 488,357 tokens, `start_tokens` 21,116. **Score 0.0: all three checks failed.** Cause not diagnosed (the scratch home is removed after a run). 1 of 12 `A-2` runs used.
- Not done: tasks 4.2 (close), 4.3, 4.4, 4.5, 4.6; the live Glob, Edit and Write deny probe (3.0c); the other #571 items.
- Next: read the digest of run `3994c5f23bb0` to see where the lead stopped. Decide: fix the scenario input or prompt (a D-n), or accept 0.0. Then at most one more diagnostic probe (about 0.30 USD) before 4.3. Do not start 4.3 on a 0.0 score.
- Row `A-2` and the record are in this branch under `openspec/changes/scenario-runner/`, never outside the repository.

# Earlier hand-over: after stage 3

## Done
Stage 3, PR #570 (merged by the merge command after this note): tasks 3.0a to 3.11. The score of `shape-lint-size` reads the real layout, the token scan fails closed with a `scanned` field, the deny probe covers Glob, Edit and Write on stub records (live re-probe not run). Compare, accept, affected and upload, with their subcommands; `post` and `attr` moved to `tools/langfuse_route.py`; the delivery scenario `small-plan-one-task` with its score; `tests/features/skill-scenarios.feature`. Review (correctness, design): 0 Critical, 3 Important, 6 Minor. Tester: 6 defects; 3 on the security surface accepted and fixed (D-31), 3 under the floor. Stage check: pass. Full gates on the head: make validate, make validate-spine, openspec validate --strict, all PASS. Findings under the floor: issue #571.
Merged PRs of this EPIC: #559, #568, #570.

## Decided since the PLAN
D-15 to D-31, in [evidence/delivery-decisions.md](evidence/delivery-decisions.md).

## Open
Blocks 4.3: the cost probe of run `3994c5f23bb0` scored 0.0 and the cause is undiagnosed; the owner or the coordinator decides first (see the Update above). Row `A-2` is written (OQ-2 closed); 1 of 12 runs used.
Not blocking: OQ-3 (Langfuse keys); OQ-7 (the owner validates DEC-3 to DEC-20).
For the owner: during stage 3 a builder's red test run, with real Langfuse keys in its shell, probably posted one fake record to the real Langfuse (dataset `scenarios`, one item, one trace, 2 scores, scenario `demo`, run `r1`). The code is fixed (keys read at call time; tests clear the environment and stub the network). Deleting the records is the owner's call.

## Next
Stage 4: first baselines and the rule (tasks 4.1 onwards; 4.2 to 4.4 run models under approval `A-2`). The score fix of #571 is merged (#590); the live Glob, Edit and Write deny probe (task 3.0c) is still to re-run. Do not start 4.3 on the 0.0 score: diagnose first (see the Update above). Read first: tasks.md §4, evidence/delivery-decisions.md (D-29 to D-31), issue #571.
Notes: set up with `make install`; the full gates are `make validate` and `make validate-spine`.

## Prompt
On feature/scenario-runner: Act as coordinator of stage 4 of openspec/changes/scenario-runner in meaningfy-ws/skillery: read handover.md and tasks.md, load epic-delivery, follow its stage loop; build on feature/scenario-runner in the worktree `.worktrees/scenario-runner` of the skillery repository (worktrees live only under `.worktrees/`). Runs need the owner's row A-2 in inputs/approvals.md; without it, stop and say so.
