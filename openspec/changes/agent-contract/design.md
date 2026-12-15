> Derives from: EPIC `agent-contract` (`proposal.md`, DEC-1 to DEC-15). X-n are the rows of
> `../economy-rules/inputs/cross-cutting-decisions.md`.

## Context

`agent_conformance` checks frontmatter (`_agent_frontmatter_errors`), body and feature;
`role_inventory` pins model, effort and tools per role; `role_inventory_report` notes the 8 roles no
catalogue agent declares. Every new check follows `../lint-contract/design.md#the-check-contract`
(X-4): registry row, `checks/<module>.py` function returning `CheckResult`, fixture
`tests/lint_fixtures/<id>.yaml`. Requirement ids from `requirements.yaml` (economy-rules D-2): SY-2,
C3, BU-5, BU-4. Impact: per task.

## Goals / Non-Goals

**Goals:** the five outcomes of the EPIC's outline in four stages, `make validate` green at every task.
**Non-Goals:** the EPIC's no-gos; the workflow schema (`workflow-contract`); moving the lint into core.

## Decisions

### D-1

**Schema (DEC-2, DEC-13; X-11).** `skills/guardrails/assets/schemas/agent.schema.yaml`, JSON Schema
draft 2020-12 written in YAML (`yaml.safe_load`), `$id` `agent.schema.yaml`, top level `additionalProperties: false`. Required `name`, `description`,
`type`, `model`, `skills`; optional `tools`, `disallowedTools`, `color`, `metadata`, `effort`
(stage 4: `omitClaudeMd`). `type` enum = `bundle_gen.AGENT_TYPES`; `model` enum = `MODEL_ALIASES`;
`effort` enum = lint `_EFFORTS`; `color` enum = `red`, `blue`, `green`, `yellow`, `purple`,
`orange`, `pink`, `cyan` (`CLAUDE_AGENT_COLORS`, `tools/repo_lint/lint.py`); list fields
`type: array` of strings, `skills` `minItems: 1`; `metadata` an object (facets are `facets.yaml`'s
check). The schema becomes the only holder of the key sets and colours (`AGENT_REQUIRED_FIELDS`,
`AGENT_OPTIONAL_FIELDS`, `CLAUDE_AGENT_COLORS` go in task 1.4); `tests/test_agent_schema.py` pins
the three enums still held in Python to the schema (INV-2), as X-2 pins navigator's type.

### D-2

**Validator (DEC-5, DEC-6).** The `jsonschema` package (`Draft202012Validator`), added to
`requirements-dev.txt` and to the `validate.yml` install line by whichever sibling lands first; the
check imports it inside the function, so a missing package gives one finding, not an import error.
Messages: `<json path>: <validator message>`, sorted. Task 1.1 is skipped (logged `D-n`) when
`workflow-contract` has landed it.

### D-3

**`agent_frontmatter` (DEC-7, DEC-12), SY-2, blocking.** `checks/agents.py`: per `agents/*.md`,
parse via `bundle_gen.agent_frontmatter` (a parse error is one finding), validate against the schema,
then the cross-field rules moved from `_agent_frontmatter_errors` with their messages: `name` = stem;
no `tools` needs `Agent` in `disallowedTools`; a lead grants `Agent`; "Use when" in `description`; no
`<example>`; a lead or scheduled agent says "Not for delegation"; stage 4 adds `omitClaudeMd` on a
non-delegated agent. A schema file missing or unparseable gives one finding on its path.
`agent_conformance` keeps body and feature; `_agent_frontmatter_errors` is removed in 1.4. Between
1.3 and 1.4 a broken agent is reported twice; accepted, the catalogue passes both.

### D-4

**Lead goals (DEC-3, DEC-4).** The dispatch contract gains `**Goal:**` first and `**Stop:**` last;
the Glue "Stop when …" step of a lead moves into `**Stop:**`. Ranges by recommendation (the one home
of the ranges; tasks point here):

| Lead | Workflow | Goal names (one session each) |
|---|---|---|
| `team-lead` | `epic-delivery` | one stage of `apply`; the close `accept` to `archive`, loading `spec-stewardship` |
| `epic-planner` | `epic-shaping` | shaping `explore` to `propose`; planning `design` to `revise` |
| `release-manager` | `release` | `branch` to `validate` (PR open for four eyes); after approval `merge` to `back-merge` |
| `technical-writer` | `documentation` | one document, `write` to `publish`; `inventory` for a new set |
| `devops-engineer` | `devops` | `read` to `card`; after consent `apply` to `record` |
| `system-architect` | `architecting` | `drivers` to `c4`; then `decide` to `domain` |
| `conceptual-modeller` | `modelling` | `elicit` to `model`; then `generate` to `validate` |
| `lawyer` | `contract` | one contract, `intake` to `align` (PR open); then one of `review`, `negotiate`, `sign`, `harvest` |

A delegated agent's goal is its one run (today's **Input** unit); a scheduled agent's is one run per
trigger.

### D-5

**`agent_iteration_contract`, C3, advisory then blocking.** `checks/agents.py`. Findings: no
`**Goal:**` or no `**Stop:**` in `## Dispatch contract`; Goal without `done when`; for a lead, the
workflow is `skills/<primary>/assets/workflows/*.workflow.json` (primary = first `skills:` entry
without `:`), phase ids are its `phases[].id` in order. Extraction: every match of
``` `([a-z0-9-]+)` to `([a-z0-9-]+)` ``` is a range; every other backticked token equal to a phase id
is a single phase. Findings: no range end and no single is a phase id; a range whose start is the
first phase and whose end is the last (`goal spans the whole workflow <id>`). A goal of several
ranges is checked range by range; a single phase, even the first or the last alone, passes
(`team-lead`'s `apply`). Exempt: a scheduled agent (`scheduled: one run per trigger`); a lead whose
primary skill has no workflow file (`no workflow file`). Advisory rows carry `owner: team-lead` and
`due` = the start date of the stage that adds them, written in that stage's hand-over before its
first commit; overdue only marks them (lint-contract DEC-8). Task 2.15 turns this check blocking.

### D-6

**`agent_mcp_deferred` (DEC-8), BU-5, advisory.** `checks/agents.py`: a `tools` entry starting
`mcp__` without `ToolSearch` in `tools` is a finding (fix: add `ToolSearch`, which keeps the
definitions as names, `docs/development/agent-template.md`). Exempt: an agent without `tools`
(inherits; D-3 rule); an agent in the module constant `SAFETY_ALLOWLISTS` (`lawyer`: "read-only
Overleaf allowlist; ToolSearch would fetch the write tools"). `sales-agent` gains `ToolSearch`, its
`disallowedTools` still deny; the `sales` role `tools.allow` gains `ToolSearch`. Blocking when OQ-3
shows deferral: with `ToolSearch`, the first call's input tokens are lower than without it, same
prompt and agent.

### D-7

**Roles (DEC-1, DEC-9).** `role-inventory.json` row key `no_agent_reason` (string), added to
`_INV_ROLE_OPTIONAL`. Rows: `fixer` "played by implementer: same card and tools"; `reviewer-merged`
"played by code-reviewer; general-purpose only for the UX designer (epic-delivery)"; `gate-run-2`
unchanged (general-purpose, `spawn: model`), "run inline by the planner"; `spec-delta` "a proponent
writer at LARGE and above, not an opponent"; `explorer`, `general`, `utility`, `fork` "built-in
agent". `role_agent_or_reason` (BU-4, `checks/roles.py`): a row that no `agents/*.md` declares as
`metadata.role` and that lacks a non-empty `no_agent_reason` is a finding. It replaces
`role_inventory_report`, which is removed with its tests (the legacy set shrinks).

### D-8

**`omitClaudeMd` (DEC-10).** Schema property, boolean; D-3 rule: only on `type: delegated`. Gate
(task 4.1, `@manual` scenario in `tests/features/agent-contract.feature`): on `plan-attacker`, same
prompt, with and without the key; pass when the input tokens of the first call with the key are
lower than without it, both numbers recorded in the stage report and `evidence/omit-claude-md.md`,
and the `Rules (rules-first)` block is present. No model spend for now (X-12): 4.1 stays blocked until the owner accepts a lead's spend proposal.
Pass: `true` on `plan-attacker`, `gate-runner`, `verifier`, `adversarial-reader`; *Field adoption*
row "adopted". Fail or still blocked at the close: no agent sets it; row "recorded, not adopted" with
the reason; 4.3 and 4.4 are skipped as a logged `D-n`.

### D-9

**Gherkin (DEC-11), the one home of the merges.** Every lead of D-4 except `team-lead` gains an
Examples row "ends the session at <phase>" in its feature; `team-lead` a row for the close loading
`spec-stewardship`. Body cap (RISK-3): `implementer` merges lines 36-37 and joins 39-40 to the
paragraph at 42; `code-reviewer` merges lines 31-32 and 47-48; `lawyer` moves Glue step 2 into Stop.
`tests/features/agent-contract.feature`: the 4.1 `@manual` scenario and one Scenario Outline, a row
per `omitClaudeMd` agent.

### DEC-15

**Spec deltas (deviation).** Written by the planner, not a `spec-delta` subagent.

## Algorithm / approach

`contract.run` → registry rows → `agent_frontmatter`, `agent_iteration_contract`,
`agent_mcp_deferred`, `role_agent_or_reason` → findings, exempt → text and JSON.

**Example 1, `release-manager` today.** No Goal: `agent_iteration_contract [C3]: agents/release-manager.md:
None: dispatch contract has no '**Goal:**' — fix: add a Goal naming the phases of release one session
covers`. After task 2.2: `**Goal:** `branch` to `validate` of `release`, done when the release PR is
open for the four-eyes review; or `merge` to `back-merge` after approval, done when published and
back-merged.` → no finding; `**Goal:** `branch` to `back-merge` …` → `goal spans the whole workflow
release`.

**Example 2, `sales-agent`.** `agent_mcp_deferred [BU-5]: agents/sales-agent.md: None: lists
mcp__odoo__* without ToolSearch — fix: add ToolSearch to tools`; task 3.2 adds it. `lawyer` is
listed as exempt (`SAFETY_ALLOWLISTS`).

**Example 3, role.** `role_agent_or_reason [BU-4]: skills/guardrails/assets/role-inventory.json: None:
role 'spec-delta' has no catalogue agent and no no_agent_reason — fix: add the reason`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Put Goal or Stop in frontmatter | Body dispatch contract lines | The agent reads its body (DEC-3) |
| Write a lead goal as "the whole release" | Name the phase ids one session covers | Deterministic check (DEC-4) |
| Drop an MCP tool to save tokens | Add `ToolSearch`; drop only on audit evidence | Living requirement (DEC-8) |
| Add `ToolSearch` to an agent whose tools are a safety allowlist | Exempt it in `SAFETY_ALLOWLISTS` | `ToolSearch` lifts the list (D-6) |
| Rewrite an agent to fit 40 lines | Merge the lines named in D-9 | A rewrite changes behaviour and needs its own failure case |
| Edit `workflow.schema.yaml` here | Read phase ids only | DEC-6 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Every agent's frontmatter validates against the schema and the cross-field rules | Holds: shipped catalogue. Breaks: `model: gpt` | create: new agent; update: field edited; replace: file renamed (`name` ≠ stem); delete: none, a deleted agent has no frontmatter (`agent_bundle_membership` owns the dangling bundle entry); bulk: `make bundles` writes symlinks only, none; internal: schema edited | `agent_frontmatter.yaml` fail tree, one `expect` each: create (no `model`), update (`effort: huge`), replace (`name` ≠ stem), internal (unknown key `maxTurns`); delete and bulk: none with reason; the real-repo run in `test_lint_fixtures.py` |
| INV-2 | The schema's `type`, `model` and `effort` enums equal the Python constants that also enforce them | Holds: aliases equal. Breaks: `fable` added to `MODEL_ALIASES` only | create: alias added; update: enum edited; replace: alias renamed, a remove plus an add; delete: alias removed; bulk: none, no generator writes the constants or the schema; internal: none, both are hand-edited only | `test_agent_schema.py`: one property per enum (set equality) covers create, update, replace, delete; one example for add and for remove |
| INV-3 | Every agent has Goal (with "done when") and Stop; a lead's goal names its workflow's phases and no first-to-last range | Holds: D-4 table. Breaks: `` `branch` to `back-merge` `` | create: agent without Goal; update: Goal edited; replace: a phase renamed in the workflow; delete: a phase or the workflow file removed (exempt, reported); bulk: `workflow-contract` migrating 9 files; internal: `skills:` reordered (new primary) | `agent_iteration_contract.yaml`: one `expect` per path (create, update, replace, delete as exempt entry, internal); bulk: the real-repo run after rebase (RISK-1) |
| INV-4 | An agent listing an MCP tool lists `ToolSearch`, or is a listed safety allowlist | Holds: `implementer`. Breaks: `sales-agent` today | create: agent with MCP tool; update: `ToolSearch` removed or MCP tool added; replace: file renamed, a create under the new name; delete: none, a deleted agent lists no tools; bulk: none, `make bundles` writes symlinks only; internal: an agent removed from `SAFETY_ALLOWLISTS` | `agent_mcp_deferred.yaml`: create (covers replace), update and internal (allowlist without `lawyer`) `expect`s; `lawyer` in the pass tree, listed exempt |
| INV-5 | Every role no catalogue agent declares carries `no_agent_reason` | Holds: D-7 rows. Breaks: new row `tester` without reason | create: new row; update: `metadata.role` of its last agent changed; replace: role renamed; delete: its last agent deleted; bulk: none, no generator writes `role-inventory.json`; internal: `no_agent_reason` emptied | `role_agent_or_reason.yaml`: one `expect` per path but bulk (internal: an empty string) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Schema file missing or not YAML | `agent_frontmatter` | one finding on the schema path; no agent checked |
| `jsonschema` not installed | import inside the check | one finding "install requirements-dev.txt" |
| Schema itself invalid | `Draft202012Validator.check_schema` in `test_agent_schema.py` | `make test` fails |
| Agent frontmatter not YAML | `bundle_gen.agent_frontmatter` | one finding on the agent |
| Workflow file not JSON or no `phases` | `agent_iteration_contract` | finding on the workflow path, the lead not checked |
| Lead with several workflow files | same | the first in name order; exempt entry names the others |
| `role-inventory.json` invalid | `_role_inventory` errors | `role_agent_or_reason` returns no finding; `role_inventory` reports |
| Body over 40 lines after Goal and Stop | legacy `agent_conformance` | reflow in the same task (RISK-3) |
| `workflow-contract` renamed a phase | `agent_iteration_contract` | the second to land fixes the Goal (RISK-1) |
| Navigator rejects `no_agent_reason` | navigator tests in `make validate` | task 3.3 fails; move the reason into `describe` (RISK-6) |

## Risks / Trade-offs

- **RISK-1 `workflow-contract` changes phase ids** (medium, small) → the check names the stale id;
  the second EPIC to land rebases and fixes the Goals.
- **RISK-2 `lint-contract`'s legacy snapshot holds agent frontmatter lines** (medium, small) → task 1.4
  re-takes the snapshot from the empty-registry run and logs a `D-n`.
- **RISK-3 Bodies at the 40-line cap** (`implementer` 40, `code-reviewer` 39, `lawyer` 39) (high,
  small) → the merges named in D-9; each task re-measures after `economy-rules`' edits; no cap change.
- **RISK-4 `ToolSearch` does not defer plugin-agent MCP definitions** (A-2, low, medium) → accepted;
  `scenario-runner` measures; a later EPIC drops tools on audit evidence.
- **RISK-5 An opponent with `omitClaudeMd` misses a project rule** (medium, small; one scratch run so
  far) → gated on the 4.1 verification; briefs name the rules by path (`guardrails` §5); revert per agent.
- **RISK-6 Navigator reads role rows strictly** (low, small) → fallback in the error matrix.
- **RISK-7 The owner rejects a D-4 range** (medium, small) → one Goal line and one feature row per lead.
- **RISK-8 `ToolSearch` lifts a tool allowlist** (medium, high for `lawyer`) → `SAFETY_ALLOWLISTS`
  exemption (D-6); `sales-agent`'s denials hold through `disallowedTools`.

Assumptions: **A-1** the body is the agent's prompt and frontmatter its runtime configuration;
**A-2** `ToolSearch` keeps listed MCP tools as names until used (`docs/development/agent-template.md`,
unmeasured).

Tests moved: `test_agent_contract_accepts_the_five_efforts` and the frontmatter cases of
`test_repo_lint_negative.py` become `agent_frontmatter.yaml` entries; the three advisory-report tests
named in task 3.5 become `role_agent_or_reason.yaml` entries; `make test` still proves them.

## Open Questions

OQ-1 to OQ-7: the open todos of `tasks.md`, one home.

## Delivery decisions

- **D-10 (stage 1, by recommendation)** One builder ran tasks 1.1 to 1.4 in order, not one per task: they share `lint.py` and `agents.py` and each depends on the last. Undo: none needed.
- **D-11 (stage 1)** Task 1.1 skipped: `jsonschema` is already in `requirements-dev.txt` and `validate.yml` (landed by another EPIC), as 1.1 and DEC-6 allow.
- **D-12 (stage 1)** Task 1.4's fallback was not needed: the `lint-contract` legacy snapshot holds function names only. Two removed edge tests moved into `agent_frontmatter.yaml` as extra expects.
- **D-13 (stage 1)** A broken agent file is reported twice (`agent_frontmatter` and `agent_conformance`) until stage 2 removes the legacy parse; the design accepts it.
- **D-14 (stage 1)** No review run: small stage (112 added lines outside tests and docs, not the last stage, no recorded risk, security surface no). The verifier passed with no unmet item.
- DEC-2 to DEC-14 of `proposal.md` remain by recommendation and wait for the owner's validation.
