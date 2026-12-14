## MODIFIED Requirements

### Requirement: A subagent starts fresh from a brief
A subagent SHALL start from a written brief, not from a copy of the coordinator's conversation; a copy
(a fork, where the CLI offers one) SHALL be used only for a short task whose need is nuance from the
conversation that would cost more to write down (DEC-1), and its prompt SHALL state that need on a line
`fork-reason:`. The brief SHALL state the goal and why, the
inputs as paths rather than pasted content, what is already decided or ruled out — including
decisions made only in conversation — the scope and no-gos, and the report expected; where a written
artifact already holds the context, the brief SHALL point to it. A catalogue agent SHALL preload
one skill its role needs under `skills:` in its definition: builder `cosmic-python`, reviewer
`meaningfy-code-review`, verifier `stage-check`. This sentence applies in this change to the
delivery workers (`implementer`, `code-reviewer`, `verifier`); the other catalogue workers follow
once their floors are measured. Whether the agent lists the `Skill` tool, and
whether its MCP tools are named exactly or by wildcard, SHALL follow the variant task 1.4 selects,
the one measured under 40 k tokens at start (D-3); when the exact-name variant is selected, builder
and fixer name the six Serena essentials `serena.get_symbols_overview`, `find_symbol`,
`find_referencing_symbols`, `replace_symbol_body`, `insert_after_symbol`, `get_diagnostics_for_file` and
`ast-grep.find_code`;
reviewers the Serena read tools and `get_diagnostics_for_file` only. GitNexus tools SHALL be on the lead only. `ToolSearch` stays
for the rare tool outside the list. A read-only catalogue agent `verifier` (Read, Grep, Glob, Bash;
role `verifier`; `stage-check` preloaded), the agent `checker` renamed, SHALL check finished work;
this rename takes effect in stage 3 of `stage-sessions` (tasks 3.1 to 3.5), and until then the
agent `checker` runs the verifier's procedure (DEC-7, D-12). Builder and fixer briefs SHALL
use the builder card
`epic-delivery/assets/templates/builder-brief.md` (at most 2 KB: task, design anchor, scenario
file, gate command, worktree path, rules, report shape), cite `cosmic-python` principles by id, and
carry Serena's six essential tool names; a subagent SHALL NOT call `initial_instructions`. No
budget or turn limit SHALL be imposed, and no stop rule beyond the card's one stop line (no new
passing test after `fixer_max_red_runs` gate runs in a row); the task definition bounds the run
(DEC-3, DEC-5, DEC-13, D-3, D-15; `agent-runtime` D-10; `role-rules` DEC-7).

#### Scenario: A decision taken only in chat reaches the subagent
- **WHEN** the owner decided in conversation that a file is out of scope, and the task file does not
  say so
- **THEN** the brief states that decision

#### Scenario: Context already written down is pointed to
- **WHEN** the task, its design and its scenarios are in files
- **THEN** the brief names their paths and does not paste their content

#### Scenario: The implementer's definition
- **WHEN** `agents/implementer.md` is read
- **THEN** `skills:` lists `cosmic-python`; when 1.4 selected the no-Skill variant, `tools:` holds no `Skill`; when 1.4 selected exact names, `tools:` holds no `mcp__serena__*` and the six Serena essentials and `ast-grep.find_code` are named one by one

#### Scenario: A fixer brief
- **WHEN** the lead briefs a fixer for finding F-3
- **THEN** the brief follows the builder card, cites `PR-SRP` by id rather than the catalogue, names Serena's six essentials, and the fixer calls no `initial_instructions`

#### Scenario: The checker is read-only
- **WHEN** (stage 3) a `verifier` agent (the renamed `checker`) is dispatched on a finished task
- **THEN** it has Read, Grep, Glob and Bash only, preloads `stage-check` and edits no file

#### Scenario: A fork states its reason
- **WHEN** the lead forks itself for a short task
- **THEN** the fork's prompt holds a `fork-reason:` line that names the nuance the fork needs

### Requirement: The subagent's agent and model are the cheapest that fit
The coordinator SHALL use a catalogue agent when one fits the task (DEC-7). The model and, where one is
set, the effort per role SHALL be stated once, in `skills/guardrails/assets/role-inventory.json`, for the
roles `lead`, `planner`, `builder`, `fixer`, `reviewer-single`, `reviewer-merged`, `checker`,
`cold-reader`, `explorer`, `attack`, `gate-run-1`, `gate-run-2`, `spec-delta`,
`watch`, `proposal` and `sales`: planner, reviewer-merged, attack and gate-run-1 on the large model; lead,
builder, fixer, reviewer-single, checker, cold-reader, gate-run-2, spec-delta,
watch, proposal and sales on the mid model; explorer on the small model. (stage 3) In stage 3 of
`stage-sessions` (tasks 3.1 to 3.5) the roles `attacker` (agent `plan-attacker`: Read, Grep, Glob),
`gate-reader` (agent `gate-runner`: Read, Grep, Glob, Skill) and `verifier` (agent `verifier`: Read,
Grep, Glob, Bash) SHALL be spawned by name: `verifier` replaces the role `checker`, `attacker`
replaces the role `attack` and `gate-reader` replaces the role `gate-run-1`, the last two moving from
the large to the mid model (DEC-7 declares Sonnet, D-12). The effort SHALL be `low` for checker (from
stage 3 verifier) and watch and `medium` for builder and fixer. Every catalogue agent SHALL declare
`metadata.role`, and its `model:` and `effort:` SHALL equal the inventory's for that role; `make lint`
SHALL fail on a mismatch. A spawn of an agent whose row asks for a model SHALL pass it, and the brief of
an agent that takes another role than its own row's SHALL start with a line `role: <id>` and pass that
role's model. Workflow definitions and briefs SHALL name roles, not models; `model_rank` stays
for the "one model up" rule. The owner MAY override a model for a session (DEC-5, DEC-6, DEC-15,
D-2; lead-economy DEC-2).

#### Scenario: The implementer's model
- **WHEN** `agents/implementer.md` declares `metadata.role: builder`
- **THEN** its `model:` is the mid model the inventory names for `builder`, and its `effort:` is `medium`

#### Scenario: The team lead's model
- **WHEN** `agents/team-lead.md` declares `metadata.role: lead`
- **THEN** its `model:` is the mid model the inventory names for `lead`, and `agents/epic-planner.md` (role `planner`) keeps the large model

#### Scenario: A mismatch is caught
- **WHEN** (stage 3) an agent with role `verifier` declares the large model
- **THEN** `make lint` fails naming the agent, the role and the inventory's model

#### Scenario: A workflow names a role
- **WHEN** (stage 3) the epic-delivery workflow file states who runs the review, the check and the tests
- **THEN** it names the roles it declares (reviewer maps to `reviewer-single`, its `checker` key to `verifier`, tester to `builder`) and no model, and the workflow validator binds the `roles.matrix` keys to declared roles

#### Scenario: A reviewer takes the merged pass
- **WHEN** the lead spawns a `code-reviewer` for one merged review pass
- **THEN** the brief starts with `role: reviewer-merged` and the spawn passes the large model

#### Scenario: A mechanical search runs on a cheaper model
- **WHEN** the task is to list every file that mentions a term
- **THEN** the coordinator dispatches an `explorer` and passes the small model, which the inventory names

#### Scenario: An opponent is spawned by name (stage 3)
- **WHEN** the planner dispatches the plan attack and the lead dispatches gate run 1
- **THEN** they spawn `plan-attacker` and `gate-runner` by name on the mid model, with no general-purpose subagent
