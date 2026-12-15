# agent-contract Specification

## Purpose

What every agent in `agents/` declares (frontmatter validated against one schema, a Goal and a Stop per session, minimum tools) and the lint checks that hold it; created by the archived change `agent-contract`.

## Requirements

### Requirement: The agent frontmatter is defined once, in core
The frontmatter contract of every `agents/*.md` SHALL be the JSON Schema
`skills/guardrails/assets/schemas/agent.schema.yaml` (JSON Schema written in YAML), and the lint check `agent_frontmatter` (SY-2)
SHALL validate every agent against it and against the cross-field rules of the agent authoring
standard; the model SHALL be a family alias and no field SHALL hold a token or money budget
(agent-contract DEC-2, DEC-7, DEC-13).

#### Scenario: An agent without a model
- **WHEN** the lint runs on an agent definition that names no model
- **THEN** `agent_frontmatter` fails and names the agent's file and the missing field

#### Scenario: An unknown field
- **WHEN** an agent's frontmatter carries `maxTurns`
- **THEN** `agent_frontmatter` fails, naming the field as outside the schema

#### Scenario: The schema and the generator disagree
- **WHEN** a model alias is added to `bundle_gen.MODEL_ALIASES` and not to the schema
- **THEN** `make test` fails in `tests/test_agent_schema.py`

### Requirement: Every agent declares its goal and stop per session
Every agent's `## Dispatch contract` SHALL open with a `**Goal:**` line, one sentence stating the goal
of one session or run and ending in "done when …", and SHALL close with a `**Stop:**` line stating
what ends it unfinished; the lint check `agent_iteration_contract` (C3) SHALL report an agent
without either (agent-contract DEC-3).

#### Scenario: No goal
- **WHEN** the lint runs on an agent whose dispatch contract has no `**Goal:**` line
- **THEN** `agent_iteration_contract` reports the agent's file and the fix "add a Goal"

#### Scenario: A goal without its done condition
- **WHEN** an agent's `**Goal:**` line does not say "done when"
- **THEN** `agent_iteration_contract` reports the agent's file

### Requirement: A lead's goal names the workflow phases one session covers
A lead agent's `**Goal:**` SHALL name, in backticks, phase ids of the workflow file of its primary
skill, and SHALL NOT name a range from that workflow's first phase to its last; a scheduled agent and
a lead whose primary skill has no workflow file SHALL be reported as exempt with the reason
(agent-contract DEC-4).

#### Scenario: A lead whose goal spans the whole activity
- **WHEN** the lint runs on `release-manager` with the goal `` `branch` to `back-merge` ``
- **THEN** `agent_iteration_contract` reports "goal spans the whole workflow release" with the agent's name

#### Scenario: A phase was renamed
- **WHEN** a lead's goal names a phase id its workflow no longer has, and no other
- **THEN** `agent_iteration_contract` reports that the goal names no phase of the workflow

#### Scenario: A scheduled agent
- **WHEN** the lint runs on `ops-watch`
- **THEN** its phase rule is listed as exempt with the reason "scheduled: one run per trigger"

### Requirement: An agent's MCP tools stay deferred
An agent whose `tools` list names an `mcp__` tool SHALL also list `ToolSearch`, unless its list is a
safety allowlist named in the check (`lawyer`), since `ToolSearch` can fetch tools outside the list;
the lint check `agent_mcp_deferred` (BU-5) SHALL report an agent that does not, as advisory until the
deferral is measured (agent-contract DEC-8). Dropping a tool stays under the `role-inventory`
requirement on audit evidence.

#### Scenario: MCP tools without ToolSearch
- **WHEN** the lint runs on an agent listing `mcp__odoo__*` and no `ToolSearch`
- **THEN** `agent_mcp_deferred` reports the agent with the fix "add ToolSearch to tools"

#### Scenario: A safety allowlist
- **WHEN** the lint runs on `lawyer`, which names six `mcp__overleaf__` read tools and no `ToolSearch`
- **THEN** `agent_mcp_deferred` lists it as exempt with the reason "safety allowlist"

### Requirement: Read-only opponents run without the project instructions
The field `omitClaudeMd` SHALL be allowed on delegated agents only. When a verification on a shipped
bundle agent, run once the owner accepts its spend proposal, shows that the key lowers the first call and the
rules-first block still arrives, `plan-attacker`, `gate-runner`, `verifier` and `adversarial-reader`
SHALL set `omitClaudeMd: true`; otherwise no agent sets it and the reason is recorded
(agent-contract DEC-10).

#### Scenario: A lead sets omitClaudeMd
- **WHEN** a lead agent's frontmatter sets `omitClaudeMd: true`
- **THEN** `agent_frontmatter` fails, naming the agent and the delegated-only rule

#### Scenario: A gate run starts after a passed verification
- **WHEN** the lead dispatches `gate-runner` in a repository with a project instruction file
- **THEN** the subagent starts without that file and reads only its brief and the files the brief names
