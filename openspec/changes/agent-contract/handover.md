# Hand-over: agent-contract, after stage 2

## Done
Stage 2 (tasks 2.1 to 2.15, ticked in `tasks.md`): the `agent_iteration_contract` check (`C3`, now
blocking, no owner or due) with its fixture; Goal and Stop in all 18 agents per D-4, the D-9 merges
applied; the roadmap page regenerated. Full gates PASS (`make validate` @e79210e); no review run
(small stage, 144 added lines, limit 150); the verifier passed with no unmet item. Delivery
decisions D-15 to D-18: `evidence/delivery-decisions.md`.

## Decided since the PLAN
D-16: a scheduled agent needs a Goal with "done when" and a Stop (the check skips only the phase
checks for it). D-17: RISK-3 (40-line bodies) treated as retired, the blocking cap was green in the
gate; the owner may overrule and ask for the deep review. DEC-2 to DEC-14 of `proposal.md` stay by
recommendation and wait for the owner's validation; DEC-10 and task 4.1 stay blocked until the owner
accepts a lead's spend proposal. `workflow-contract` runs in parallel; the later merge rebases
`tools/repo_lint/registry.yaml` and `roadmap.yaml`.

## Open
None for the owner beyond the open todos in `tasks.md` (OQ-1 lead ranges, OQ-4 DECs, OQ-6).

## Next
Stage 3: tools and roles (tasks 3.1 to 3.5). Its `agent_mcp_deferred` row takes `due` = stage 3's
start date. Task 3.2 touches `agents/sales-agent.md`, edited in stage 2; the body cap stays at 40.

## Prompt
Act as the team lead. Deliver openspec/changes/agent-contract stage 3 on feature/agent-contract.
