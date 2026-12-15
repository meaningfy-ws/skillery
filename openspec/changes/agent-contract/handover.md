# Hand-over: agent-contract, after the shaping and planning session

## Done
Shaped and planned on 2026-12-15 with the owner away: `proposal.md` (LARGE, DEC-1..DEC-14),
`design.md` (D-1..D-9, DEC-15 deviation: spec deltas written inline), `tasks.md` (four stages,
29 tasks), spec deltas `agent-contract` and `role-inventory`, `inputs/qa.md`. Every DEC marked
"(by recommendation)" waits for the owner's validation. The plan attack came back the same day and
is folded in (`inputs/qa.md`, "Plan-attack fold-in").

## Decided since the PLAN
Owner answers (X-11, X-12): the schema is `agent.schema.yaml` (JSON Schema in YAML) and the
`jsonschema` dependency is approved (DEC-5, OQ-7 closed); no model spend for now, so task 4.1 stays
blocked until the owner accepts a lead's spend proposal (DEC-10, OQ-6). DEC-8: `lawyer` exempt from
`ToolSearch`, the MCP check advisory until OQ-3. DEC-9: `gate-run-2` run inline.

## Open
Gate closed: run 1 8.8 fail, run 2 9.3 pass, re-run on the owner answers 9.3 pass
(`evidence/clarity-gate.md`). The owner's items are the open todos in `tasks.md`: OQ-1 lead ranges,
OQ-4 DECs, OQ-6 the 4.1 spend proposal. Coordination: `workflow-contract` shares the schemas folder and the dependency (DEC-6);
`lint-contract` must be archived first; `economy-rules` edits four of the same agents first.

## Next
Commit the gated PLAN; deliver stage 1 after `lint-contract` is archived.

## Prompt
Act as the team lead. Deliver openspec/changes/agent-contract stage 1 once lint-contract is archived.
