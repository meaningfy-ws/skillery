## ADDED Requirements

### Requirement: The lead's model follows the appetite
`guardrails` §5 SHALL own the lead's model: the main session's model is chosen when it starts and
never switched mid-way; the mid model leads TINY, SMALL and MEDIUM work, shaping and delivery alike;
the large model leads LARGE-and-up planning and any session started for a hard call. A lead on the
mid model that meets a hard call (a decision the PLAN gives no recommendation for, a possible
re-shape, or a HIGH or CRITICAL impact result) SHALL spawn one subagent on the large model with a
fresh brief for that judgement and SHALL record the decision itself. `epic-delivery` SHALL point to
§5 and not restate the rule, and the hand-over note's Prompt SHALL name the model the next session
starts on (lead-economy DEC-1, DEC-4, DEC-5).

#### Scenario: A SMALL EPIC's hand-over
- **WHEN** the lead writes the hand-over note of a SMALL EPIC's stage
- **THEN** its Prompt starts with `Start on sonnet (guardrails §5).`

#### Scenario: A hard call on the mid model
- **WHEN** a sonnet lead meets a decision the PLAN gives no recommendation for
- **THEN** it spawns one opus subagent with a fresh brief for that judgement, and the lead records the `D-n`

#### Scenario: One owner
- **WHEN** a contributor reads `epic-delivery` *The team*
- **THEN** it points to guardrails §5 for the lead's model and states no model per appetite itself

## MODIFIED Requirements

### Requirement: The subagent's agent and model are the cheapest that fit
The coordinator SHALL use a catalogue agent when one fits the task (DEC-7). The model and, where one is
set, the effort per role SHALL be stated once, in `skills/guardrails/assets/role-inventory.json`, for the
roles `lead`, `planner`, `builder`, `fixer`, `reviewer-single`, `reviewer-merged`, `checker`,
`cold-reader`, `explorer`, `attack`, `gate-run-1`, `gate-run-2`, `spec-delta`, `watch`, `proposal` and
`sales`: planner, reviewer-merged, attack and gate-run-1 on the large model; lead, builder, fixer,
reviewer-single, checker, cold-reader, gate-run-2, spec-delta, watch, proposal and sales on the mid
model; explorer on the small model. The effort SHALL be `low` for checker and watch and `medium` for
builder and fixer. Every catalogue agent SHALL declare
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
- **WHEN** an agent with role `checker` declares the large model
- **THEN** `make lint` fails naming the agent, the role and the inventory's model

#### Scenario: A workflow names a role
- **WHEN** the epic-delivery workflow file states who runs the review, the check and the tests
- **THEN** it names the roles it declares (reviewer maps to `reviewer-single`, checker to `checker`, tester to `builder`) and no model, and the workflow validator binds the `roles.matrix` keys to declared roles

#### Scenario: A reviewer takes the merged pass
- **WHEN** the lead spawns a `code-reviewer` for one merged review pass
- **THEN** the brief starts with `role: reviewer-merged` and the spawn passes the large model

#### Scenario: A mechanical search runs on a cheaper model
- **WHEN** the task is to list every file that mentions a term
- **THEN** the coordinator dispatches an `explorer` and passes the small model, which the inventory names

### Requirement: Dispatch and hygiene thresholds are data
The thresholds that make the subagent and session-hygiene rules checkable SHALL be stated once, as
data, in `skills/guardrails/assets/session-thresholds.json`: `fresh_offer_min_tokens` (90000),
`compact_offer_tokens` (100000) and `context_warn_tokens` (250000) in absolute tokens, with the
`*_percent` keys kept as the fallback when the CLI reports no token count; the idle time that makes
a free reset, the longest base report, the most tool calls a spawn may make and still count as a
lookup, the order of models from cheapest, and which events make a safe point, a task boundary and
a free idle reset. The navigator SHALL read `usage.context.tokens` first, the percent second, and
SHALL print the number it used. `guardrails` session hygiene SHALL name each key and point to the
file; no other file SHALL hold the numbers (D-1; lead-economy DEC-3).

#### Scenario: A tool reads a threshold
- **WHEN** navigator decides whether to offer a compaction
- **THEN** it reads `compact_offer_tokens` from the guardrails data file and holds no number of its own

#### Scenario: A compaction offer in tokens
- **WHEN** the CLI reports a main-thread context of 110000 tokens
- **THEN** navigator offers a compaction at the next safe point, printing 110000 against `compact_offer_tokens`

#### Scenario: No token count
- **WHEN** the CLI reports no `usage.context.tokens`
- **THEN** navigator falls back to the percent key and its warning says that it did

#### Scenario: One file holds the numbers
- **WHEN** a contributor searches the skills for `100000`
- **THEN** it occurs in `session-thresholds.json` only
