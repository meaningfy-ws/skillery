<!-- STATUS 2026-12-15: SLICED, not shaped (roadmap: docs/development/roadmap.md). Shape it in a
     fresh session from "Open for shaping". Seeds: ../economy-rules/inputs/. -->

# EPIC: agent-contract — every agent declares one goal per session

**Starts after:** `lint-contract` archived

Shares `tools/repo_lint/` with `skill-types` and `workflow-contract`: all start, later ones rebase.
Takes over `context-economy`'s open question of which agents get `omitClaudeMd`.

Golden-thread parents: the handbook's "Agents: leads and workers" and C3, BU-5, SY-2; audit F-4,
F-5, F-6 and re-audit items 1.4 and 2.8 (`../economy-rules/inputs/`); the archived `stage-sessions`
DEC-7 and DEC-10.

## Appetite

**MEDIUM** (provisional). One new capability, the agent schema and its check, applied to the 18
agents.

## Why

`stage-sessions` scoped `team-lead` to one stage and split `epic-planner` in two, but nothing makes
that hold: `release-manager` and `technical-writer` still span the whole deliverable, `implementer`
and `lawyer` carry 7 MCP tools each that load into every session, and 8 roles still run as
general-purpose subagents. Each agent definition is paid in every session that spawns it.

## Solution outline

Outcome: every agent states its goal per session, its done and stop conditions, the skills it loads,
its minimum tools and MCP servers, and its model; the lint checks the declaration.

1. The agent schema, defined once beside the workflow schema (SY-2).
2. All 18 agents conform: the re-audit leftovers first (`release-manager` and `technical-writer`
   goals, `implementer` and `lawyer` tools, `team-lead` naming `spec-stewardship` for the close).
3. A decision per role without an agent (`fixer`, `reviewer-merged`, `spec-delta`, `gate-run-2`,
   ...): its own agent, or general-purpose with a recorded reason.
4. `omitClaudeMd` decided per agent, from `context-economy`'s measurements.

## Key decisions

- **DEC-1** An opponent gets an agent of its own rather than a general-purpose subagent (handbook,
  "Agents"; `stage-sessions` DEC-7).

## Rabbit-holes

- Re-tuning each agent's prose: only the declared contract and its tools change.

## No-gos

- No new lead persona; no Orca launch options (`orca-binding`).
- No change to the review lenses.

## Open for shaping

- The schema's home (with the workflow schema in core) and whether it validates frontmatter only or
  sections of the body too.
- Which of the 8 roles without an agent deserve one.
- Each behavioural agent change needs a Gherkin scenario (`AGENTS.md`): one per changed agent, or
  one shared contract scenario.

---

## What Changes

- An agent schema in core; `agents/*.md` frontmatter and stop lines; `role-inventory.json`; lint.

## Capabilities

### New Capabilities

- `agent-contract`: what every agent declares and how it is checked.

### Modified Capabilities

- `role-inventory`, `subagent-dispatch`.

## Impact

All bundles with agents (core, building, architecture, sales, devops, legal).
