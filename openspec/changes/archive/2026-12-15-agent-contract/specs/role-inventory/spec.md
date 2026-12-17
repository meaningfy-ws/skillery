## ADDED Requirements

### Requirement: A role with no catalogue agent records why
A role row SHALL carry a non-empty `no_agent_reason` when no `agents/*.md` declares it as its
`metadata.role` (rows of `skills/guardrails/assets/role-inventory.json`), and the lint check
`role_agent_or_reason` (BU-4) SHALL report a row without one; it replaces the advisory
`role_inventory_report`. The `reviewer-merged` role SHALL be played by `code-reviewer`; the
`gate-run-2` row SHALL keep general-purpose with `spawn: model` and the reason "run inline by the
planner" (agent-contract DEC-1, DEC-9).

#### Scenario: A new role without an agent or a reason
- **WHEN** a row `tester` is added that no agent declares and that has no `no_agent_reason`
- **THEN** `role_agent_or_reason` fails, naming the row and the fix "add the reason"

#### Scenario: The last agent of a role is removed
- **WHEN** the only agent declaring a role is deleted and the row carries no reason
- **THEN** `role_agent_or_reason` fails, naming the row

#### Scenario: Gate run 2 has no catalogue agent
- **WHEN** the lint runs on the `gate-run-2` row, which no agent declares
- **THEN** `role_agent_or_reason` passes on the reason "run inline by the planner"
