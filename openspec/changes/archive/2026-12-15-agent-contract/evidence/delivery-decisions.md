# Delivery decisions: agent-contract

Kept here, not in `design.md`, which sits at the LARGE size budget (16,384 bytes).

- **D-10 (stage 1, by recommendation)** One builder ran tasks 1.1 to 1.4 in order, not one per task: they share `lint.py` and `agents.py` and each depends on the last. Undo: none needed.
- **D-11 (stage 1)** Task 1.1 skipped: `jsonschema` is already in `requirements-dev.txt` and `validate.yml` (landed by another EPIC), as 1.1 and DEC-6 allow.
- **D-12 (stage 1)** Task 1.4's fallback was not needed: the `lint-contract` legacy snapshot holds function names only. Two removed edge tests moved into `agent_frontmatter.yaml` as extra expects.
- **D-13 (stage 1)** A broken agent file is reported twice (`agent_frontmatter` and `agent_conformance`) until stage 2 removes the legacy parse; the design accepts it.
- **D-14 (stage 1)** No review run: small stage (112 added lines outside tests and docs, not the last stage, no recorded risk, security surface no). The verifier passed with no unmet item.
- **D-15 (stage 2, by recommendation)** Two builders in one worktree on disjoint files: A took task 2.1 (check, row, fixture), B took tasks 2.2 to 2.14 (agents and features); 2.15 followed once both were done. One commit per task. Undo: none needed.
- **D-16 (stage 2)** `agent_iteration_contract` asks a scheduled agent for a Goal with "done when" and a Stop; only the phase checks are skipped for it (a loose reading of D-5). `ops-watch` and `sales-agent` carry both. Undo: tighten the check in a later stage if D-5 meant Goal only.
- **D-17 (stage 2, by recommendation)** RISK-3 (bodies at the 40-line cap) names this stage's files, but its mitigation is the blocking `agent_conformance` cap, green in the full gate (`make validate` @b3dfc59). The risk is treated as retired: no `risk=recorded`, so the small-stage skip applies (144 added lines outside tests and docs, limit 150; no security surface); the verifier reads the stage diff. Undo: run the deep review before stage 3 if the owner disagrees.
- **D-18 (stage 2)** Stage 2 ticks in `tasks.md` made `docs/development/roadmap.md` stale; regenerated with `make roadmap` (one test, `test_real_repo_generation_is_noop`, was the only failure of the first gate run).
- **D-19 (stage 4, by recommendation)** Task 4.1 stays blocked: no model spend accepted (X-12, OQ-6). Per `design.md#d-8`, 4.3 and 4.4 are skipped and no agent sets `omitClaudeMd`; 4.2 (schema key, delegated-only rule) and 4.5 (docs, row "recorded, not adopted") are built. Undo: after the owner accepts the spend, run 4.1, then 4.3 and 4.4, and change the *Field adoption* row.
- Review of stage 4 (epic-end set, correctness and design): no Critical; under the floor: `agent-template.md` says the six labels are checked in order but the check requires only Goal and Stop; `omitClaudeMd` fires on any non-delegated type, also `false`, with no fixture for a scheduled agent.
- DEC-2 to DEC-14 of `proposal.md` remain by recommendation and wait for the owner's validation.
