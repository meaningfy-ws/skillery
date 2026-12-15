# Hand-over: agent-contract, after stage 3

## Done
Stage 3 (tasks 3.1 to 3.5, ticked in `tasks.md`): the `agent_mcp_deferred` check (`BU-5`, advisory,
`owner: team-lead`, `due` 2026-12-15, `lawyer` exempt); `ToolSearch` on `sales-agent` and its role row;
`no_agent_reason` on the eight D-7 role rows; the `role_agent_or_reason` check (`BU-4`, blocking);
`role_inventory_report` and its three tests removed, `LEGACY_NAMES` in `tests/test_lint_contract.py`
now 50. The roadmap page regenerated. Full gates PASS (`make validate` @1030b99); no review run
(small stage, 90 added lines, limit 150); the checker passed with no unmet item.

## Decided since the PLAN
No new D-n. The checks of the earlier stages stand. `agent_mcp_deferred` stays advisory until OQ-3
(the `scenario-runner` measurement). DEC-2 to DEC-14 of `proposal.md` stay by recommendation and wait
for the owner's validation. `workflow-contract` runs in parallel; the later merge rebases
`tools/repo_lint/registry.yaml` and `roadmap.yaml`.

## Open
None for the owner beyond the open todos in `tasks.md` (OQ-1 lead ranges, OQ-3, OQ-4 DECs, OQ-6).

## Next
Stage 4: `omitClaudeMd` and docs (tasks 4.1 to 4.5). Task 4.1 stays blocked until the owner accepts a
lead's spend proposal (OQ-6, X-12): without it, 4.3 and 4.4 are skipped as a logged `D-n` (`design.md#d-8`),
and 4.2 and 4.5 are built (4.5's `omitClaudeMd` rows per 4.1's outcome, i.e. not adopted).

## Prompt
Act as the team lead. Deliver openspec/changes/agent-contract stage 4 on feature/agent-contract.
