## ADDED Requirements

### Requirement: Opponent roles have named agents (stage 3)
`skills/guardrails/assets/role-inventory.json` SHALL hold a row for each opponent role, each with the
model `sonnet`, `spawn: named` and the tools listed here: `attacker` with the agent `plan-attacker`
(Read, Grep, Glob), `gate-reader` with the agent `gate-runner` (Read, Grep, Glob, Skill) and
`verifier` with the agent `verifier` (Read, Grep, Glob, Bash), the agent `verifier` being the
agent `checker` renamed, so that `checker` stands in no `agents` list. A plan attack, a gate run and
a verification SHALL be dispatched by these names and not as general-purpose subagents (DEC-7, D-12).

#### Scenario: A plan attack is dispatched
- **WHEN** the planner dispatches the attack on a PLAN
- **THEN** it spawns `plan-attacker`, whose row names the model `sonnet` and the tools Read, Grep and Glob

#### Scenario: The verifier replaces the checker
- **WHEN** `make lint` reads the inventory after the rename
- **THEN** the agent `verifier` stands in the `verifier` row, `checker` stands in no list, and an `Edit` tool in `agents/verifier.md` fails the lint

#### Scenario: A gate run is dispatched
- **WHEN** the lead dispatches gate run 1
- **THEN** it spawns `gate-runner` and not a general-purpose subagent

### Requirement: Agents drop MCP tools their audit shows unused (stage 3)
An agent of the catalogue SHALL drop an MCP tool from its `tools:` list when the role-inventory audit
shows that agents of its role did not use it, and `team-lead` SHALL load `epic-delivery` only and
drop GitNexus and Serena, since delivery runs no `impact`. No tool SHALL be dropped without the audit
evidence in the task's report (DEC-10, D-13; stage-sessions DEC-6).

#### Scenario: An unused tool is dropped
- **WHEN** the audit shows `implementer` called no `mcp__ast-grep__find_code` in its runs
- **THEN** the tool leaves `agents/implementer.md`, and the task's report names the audit rows

#### Scenario: No audit evidence
- **WHEN** a task would drop an MCP tool and the audit has no row for it
- **THEN** the tool stays and the task reports that no evidence was found

#### Scenario: The team lead's tools
- **WHEN** `agents/team-lead.md` is changed under this requirement
- **THEN** it loads only the `epic-delivery` skill and lists no GitNexus or Serena tool
