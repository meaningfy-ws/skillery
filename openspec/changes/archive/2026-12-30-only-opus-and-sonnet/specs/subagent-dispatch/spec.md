## MODIFIED Requirements

### Requirement: The subagent's agent and model are the cheapest that fit
The coordinator SHALL use a catalogue agent when one fits the task (DEC-7).

#### Scenario: A mechanical search runs on a cheaper model
- **WHEN** the task is to list every file that mentions a term
- **THEN** the coordinator dispatches an `explorer` and passes the model the inventory gives that role

### Requirement: The role inventory puts each role on a model size
The model and, where one is set, the effort per role SHALL be stated once, in `skills/guardrails/assets/role-inventory.json`.
`planner` and `reviewer-merged` SHALL stand on the large model and every other role with a model on the mid model.
`make lint` SHALL fail when a role takes a model that the inventory's `models` does not list (rule P-0022).

#### Scenario: The team lead's model
- **WHEN** `agents/team-lead.md` declares `metadata.role: lead`
- **THEN** its `model:` is the mid model the inventory names for `lead`, and `agents/epic-planner.md` (role `planner`) declares the large model

#### Scenario: A role takes another model
- **WHEN** the inventory puts the role `explorer` on a model that the schemas accept and `models` does not list
- **THEN** `make lint` fails naming the role, that model and the models listed

### Requirement: The lead's model follows the appetite
`guardrails` §5 SHALL own the lead's model: the main session's model is chosen when it starts and
never switched mid-way; the model of role `planner` leads shaping and planning, at every appetite, a worker
started for either included; the model of role `lead` leads delivery; the model of run `hard-call`
leads any session started for a hard call.

#### Scenario: A shaping session's model
- **WHEN** a session, or a worker a lead starts, shapes an EPIC or derives its PLAN
- **THEN** it runs on the model of role `planner`

#### Scenario: A SMALL EPIC's hand-over
- **WHEN** the lead writes the hand-over note of a SMALL EPIC's stage
- **THEN** its Prompt starts with `Start on the model of role lead (guardrails §5).`

### Requirement: A mid-model lead spawns the large model for a hard call
A lead on the mid model that meets a hard call (a decision the PLAN gives no recommendation for, a possible re-shape, or a HIGH or CRITICAL impact result) SHALL spawn one subagent on the model of run `hard-call` with a
fresh brief for that judgement and SHALL record the decision itself.

#### Scenario: A hard call on the mid model
- **WHEN** a delivery lead meets a decision the PLAN gives no recommendation for
- **THEN** it spawns one subagent on the model of run `hard-call` with a fresh brief for that judgement, and the lead records the `D-n`
