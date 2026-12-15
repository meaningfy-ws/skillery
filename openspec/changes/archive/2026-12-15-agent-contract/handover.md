# Hand-over: agent-contract, after stage 4

## Done
Stage 4, the last build stage (tasks 4.2 and 4.5, ticked in `tasks.md`): the `omitClaudeMd` boolean in
`agent.schema.yaml`, the delegated-only rule in `agent_frontmatter`, fixture expects for a lead and a
string value; `agent-template.md`, `token-setup.md` and `CHANGELOG.md` updated, the Field adoption row
reads "recorded, not adopted". Tasks 4.1, 4.3 and 4.4 skipped (D-19, `evidence/delivery-decisions.md`).
Full gates PASS (`make validate` @8e00875); epic-end review (correctness, design): no Critical, six
findings under the floor, listed in `evidence/delivery-decisions.md`; the checker passed.

## Decided since the PLAN
D-19: 4.1 blocked by the spend freeze (OQ-6), so no agent sets `omitClaudeMd`. DEC-2 to DEC-14 of
`proposal.md` stay by recommendation and wait for the owner's validation.

## Open
None for the owner beyond the open todos in `tasks.md` (OQ-1, OQ-3, OQ-4, OQ-6).

## Next
EPIC close: acceptance report (`evidence/acceptance-report.md`, owner answers accept or reject), then docs
check and archive of `agent-contract`.

## Prompt
Act as the team lead. Prepare the acceptance report of openspec/changes/agent-contract on feature/agent-contract.
