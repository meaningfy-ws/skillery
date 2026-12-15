# Hand-over: agent-contract, after stage 1

## Done
Stage 1 (tasks 1.1 to 1.4, ticked in `tasks.md`): `skills/guardrails/assets/schemas/agent.schema.yaml`
with its enum pin tests; the `agent_frontmatter` check (`tools/repo_lint/checks/agents.py`, `SY-2`,
blocking) with its fixture; the legacy frontmatter code and tests removed from `lint.py`. Full
gates PASS (`make validate`); no review run (small stage); the verifier passed. Delivery decisions
D-10 to D-14: `evidence/delivery-decisions.md` (`design.md` is at its size budget).

## Decided since the PLAN
Task 1.1 skipped, `jsonschema` already landed. DEC-2 to DEC-14 of `proposal.md` stay by
recommendation (owner away, 2026-12-15) and wait for the owner's validation; DEC-10 and task 4.1
stay blocked until the owner accepts a lead's spend proposal. `skill-types` and `workflow-contract`
run in parallel; the later merge rebases `tools/repo_lint/registry.yaml` and `roadmap.yaml`.

## Open
None for the owner beyond the open todos in `tasks.md` (OQ-1 lead ranges, OQ-4 DECs, OQ-6).

## Next
Stage 2: Goal and Stop in every agent (tasks 2.1 to 2.15). Its `agent_iteration_contract` row takes
`due` = stage 2's start date. Re-measure the agents edited by `economy-rules` against the 40-line cap
at task start.

## Prompt
Act as the team lead. Deliver openspec/changes/agent-contract stage 2 on feature/agent-contract.
