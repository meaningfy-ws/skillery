<!-- STATUS 2026-12-15: SHAPED and PLAN gated (owner away; decisions by recommendation, to validate).
     Plan attack folded in; gate runs 1 and 2: evidence/clarity-gate.md. Q&A: inputs/qa.md. -->

# EPIC: agent-contract — every agent declares one goal per session

**Starts after:** `lint-contract` archived

Shares `tools/repo_lint/` with `skill-types` and `workflow-contract`: all start, the later ones
rebase. `economy-rules` edits `adversarial-reader`, `proposal-writer`, `lawyer`, `sales-agent` and
their features; it is archived before `lint-contract` starts, so this EPIC edits its archived state. Shares `skills/guardrails/assets/schemas/` with `workflow-contract` by the split of DEC-6.
Takes over `context-economy`'s open question of which agents get `omitClaudeMd` (DEC-10).

Golden-thread parents: the handbook's "Agents: leads and workers" and "Iteration contract", C3,
BU-4, BU-5, SY-2, CO-2 (`../economy-rules/inputs/seeds/`); audit F-4, F-5, F-6 and re-audit items
1.4 and 2.8 (`../economy-rules/inputs/reaudit-2026-12-15.md`); cross-cutting decisions X-2, X-4,
X-6, X-8 (`../economy-rules/inputs/cross-cutting-decisions.md`); the check contract
(`../lint-contract/design.md#the-check-contract`); the archived `stage-sessions` DEC-7 and DEC-10;
the `omitClaudeMd` measurement in `docs/environment/token-setup.md`.

## Appetite

**LARGE** (DEC-14; sliced as MEDIUM). Four related checks and a schema in core, and the 18 agents
and the role inventory migrate onto them.

## Why

`stage-sessions` scoped `team-lead` to one stage and split `epic-planner` in two, but nothing makes
that hold: `release-manager` and `technical-writer` still span the whole deliverable, `lawyer` and
`sales-agent` load their MCP tool definitions into every session (no `ToolSearch`), and 8 roles run
with no catalogue agent and no recorded reason. The agent frontmatter rules live as Python constants
in the lint, not as the one schema CO-2 and SY-2 ask for. Each agent definition is paid in every
session that spawns it.

## Solution outline

Outcome: every agent states its goal per session with its done and stop conditions, its skills, its
minimum tools and its model; a lead's goal names the workflow phases one session covers; the lint
checks the declaration against one schema in core.

1. `agent.schema.yaml` in core (X-2, X-11) holds the frontmatter contract; the lint validates every agent
   against it (DEC-2, DEC-5, DEC-7).
2. A `**Goal:**` and a `**Stop:**` line in every agent's dispatch contract; a lead's goal names the
   phases of its workflow, never the whole of it (DEC-3, DEC-4). All 18 agents conform, the
   re-audit leftovers first (`release-manager`, `technical-writer`, `team-lead` naming
   `spec-stewardship` for the close).
3. Tools: an agent that lists an MCP tool also lists `ToolSearch`, unless its list is a read-only
   safety allowlist; no tool is dropped without audit evidence (DEC-8).
4. Each role with no catalogue agent records why; `reviewer-merged` is played by a named agent
   (DEC-1, DEC-9).
5. `omitClaudeMd` on the four read-only opponents, after a verification the owner approves (DEC-10).

The algorithm, examples, invariants and error matrix are in `design.md`; the tasks in `tasks.md`.

## Key decisions

All but DEC-1 and DEC-5 (the owner's) are by recommendation (owner away, 2026-12-15), to validate; the reasoning is in
`inputs/qa.md`.

- **DEC-1** An opponent gets an agent of its own rather than a general-purpose subagent (handbook,
  "Agents"; `stage-sessions` DEC-7).
- **DEC-2** (by recommendation; format by the owner, X-11) The schema is
  `skills/guardrails/assets/schemas/agent.schema.yaml`, JSON Schema written in YAML,
  (X-2) and covers the frontmatter only; the body's contract lines are the lint's — a JSON Schema
  cannot read Markdown; rejected: body sections in the schema.
- **DEC-3** (by recommendation) Goal, done and stop live in the body's `## Dispatch contract`:
  `**Goal:**` first (one sentence, "done when …"), `**Stop:**` last; a lead's Glue "Stop when" step
  moves into it — the body is what the agent reads; rejected: frontmatter fields.
- **DEC-4** (by recommendation) A lead's goal names, in backticks, the phase ids of its primary
  skill's workflow that one session covers; a range from the first to the last phase is a finding.
  The ranges per lead are `design.md#d-4`; rejected: a goal judged by a reviewer only.
- **DEC-5** (decided by the owner, X-11, 2026-12-15) One JSON Schema mechanism for both siblings:
  the `jsonschema` package as a dev and CI dependency, which CI installs (`workflow-contract` DEC-11); rejected: a standard-library subset validator (two validators).
- **DEC-6** (by recommendation) Split with `workflow-contract`: each EPIC owns its own schema file in
  `skills/guardrails/assets/schemas/`; the first to land adds the folder and the `jsonschema`
  dependency, the second reuses them; neither edits the other's schema; this EPIC reads only phase
  ids and their order from workflow files; rejected: one shared schema file.
- **DEC-7** (by recommendation) Frontmatter validation moves from the legacy `agent_conformance`
  onto a contract check `agent_frontmatter`; the legacy check keeps the body and feature parts —
  one defect, one finding; rejected: running both.
- **DEC-8** (by recommendation) No MCP tool is dropped without audit evidence (living
  `role-inventory` requirement); `sales-agent` gains `ToolSearch` (its `disallowedTools` keep its
  denials); `lawyer` is exempt, because his six Overleaf read tools are a read-only safety allowlist
  that `ToolSearch` would lift; `implementer` keeps its seven named tools; the check stays advisory
  until the deferral is measured (OQ-3); rejected: dropping tools now, `ToolSearch` for `lawyer`.
- **DEC-9** (by recommendation) No new agent: `reviewer-merged` is played by `code-reviewer`
  (general-purpose only for the UX designer); `gate-run-2` stays general-purpose, run inline by the
  planner; `fixer` by `implementer`; `spec-delta` stays general-purpose (a proponent, not an
  opponent); `explorer`, `general`, `utility`, `fork` are built-ins; each such row records
  `no_agent_reason`.
- **DEC-10** (by recommendation) `omitClaudeMd: true` on `plan-attacker`, `gate-runner`, `verifier`,
  `adversarial-reader`, allowed on delegated agents only, once a verification on one real bundle
  agent shows the key honoured and the rules-first block still arriving (one scratch-agent run so
  far, 14 Dec 2026); no model spend for now (X-12): the verification waits until the owner accepts a lead's spend
  proposal; rejected: every
  delegated agent, adoption on the one run.
- **DEC-11** (by recommendation) Gherkin: a re-scoped lead gets a row in its own feature; the
  contract-wide behaviour change (`omitClaudeMd`) gets one shared `tests/features/agent-contract.feature`;
  restating an existing unit as Goal and Stop is not behavioural; rejected: 18 new scenarios.
- **DEC-12** (by recommendation) Check levels per X-4: `agent_frontmatter` and `role_agent_or_reason`
  blocking when they land (the catalogue passes them); `agent_iteration_contract` advisory, blocking
  after stage 2's migration; `agent_mcp_deferred` advisory until OQ-3 (DEC-8).
- **DEC-13** (by recommendation) Models stay family aliases in the schema; no token or money field
  (X-6); no agent changes model.
- **DEC-14** (by recommendation) Appetite LARGE: four checks, a core schema and two migrations.
- **DEC-15** (by recommendation, deviation) The spec deltas are the planner's, not a `spec-delta`
  subagent's; the plan attack and gate run 1 read them.

## Rabbit-holes

- Re-tuning each agent's prose: only the contract lines, the tools and `omitClaudeMd` change; a body
  over its 40-line cap is reflowed, not rewritten.
- Re-designing an activity's workflow to suit a lead's goal: the goal names existing phase ids only.
- Rendering `no_agent_reason` in `docs/development/agent-roles.md`: the JSON holds it.

## No-gos

- No new agent, no new lead persona; no Orca launch options (`orca-binding`).
- No change to the review lenses, to any workflow file or to navigator.
- No model change for any agent; no token or money budget anywhere (X-6).
- No MCP tool dropped without audit evidence.

---

## What Changes

- `skills/guardrails/assets/schemas/agent.schema.yaml`; `skills/guardrails/assets/role-inventory.json`.
- `requirements-dev.txt`, `.github/workflows/validate.yml`: `jsonschema` (unless `workflow-contract`
  added it first).
- `tools/repo_lint/`: `checks/agents.py`, `checks/roles.py`, `registry.yaml` rows; `lint.py` loses
  the frontmatter part of `agent_conformance` and `role_inventory_report`.
- `agents/*.md` (18): Goal and Stop lines; `ToolSearch` for `sales-agent`; `omitClaudeMd` for four.
- `tests/`: fixtures, `test_agent_schema.py`, `tests/features/agent-contract.feature`, eight lead
  features; `docs/development/agent-template.md`, `docs/environment/token-setup.md`, `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `agent-contract`: what every agent declares and how it is checked.

### Modified Capabilities

- `role-inventory`: a role with no catalogue agent records why.

## Impact

All bundles with agents (core, building, architecture, sales, devops, legal); `make bundles` runs
after every agent edit (`docs/development/agent-template.md`).

## Delivered

Accepted by the owner on 2026-12-15 (`evidence/acceptance.md`); DEC-2 to DEC-15 stand as validated.

| Stage | PR | Outcome |
|---|---|---|
| 1 schema and `agent_frontmatter` | #575 | as shaped |
| 2 Goal and Stop, `agent_iteration_contract` blocking | #576 | as shaped |
| 3 `agent_mcp_deferred`, `role_agent_or_reason`, `no_agent_reason` | #577 | as shaped |
| 4 `omitClaudeMd` key and docs | #578 | key and docs only |

Not delivered: outline item 5, `omitClaudeMd: true` on the four read-only opponents. Task 4.1 stayed
blocked by the model-spend freeze (X-12, OQ-6), so 4.3 and 4.4 were skipped (D-19); the docs say
"recorded, not adopted". `agent_mcp_deferred` stays advisory until OQ-3 measures the deferral.
