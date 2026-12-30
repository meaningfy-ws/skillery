## ADDED Requirements

### Requirement: The inventory alone states the models
`role-inventory.json` SHALL be the one file that states a model: `models` lists the allowed ones with their
pinned ids, each role names one, and `runs` gives one to work that is no role. A skill, an agent's text, a page, a
template or a workflow SHALL name the role or the run instead; `make lint` SHALL fail on a model named there (rule P-0022).

#### Scenario: A skill names a model
- **WHEN** a `SKILL.md` says that a subagent runs on a model by its name
- **THEN** `make lint` fails with the file, the line and `SK-12`, and points to the inventory

### Requirement: A copy of a model is written from the inventory
Where a program reads a model only in its own file (an agent's `model:`, a script's default, a CI input),
`make bundles` SHALL write that copy from the inventory, and `make lint` SHALL fail when it differs.

#### Scenario: A role changes its model
- **WHEN** the model of role `builder` changes in the inventory and `make bundles` runs
- **THEN** `agents/implementer.md` declares the new model, with no other edit

#### Scenario: A copy is edited by hand
- **WHEN** the default model of a script differs from its run in the inventory
- **THEN** `make lint` fails naming the script and the model the inventory states

## MODIFIED Requirements

### Requirement: Opponent roles have named agents (stage 3)
`skills/guardrails/assets/role-inventory.json` SHALL hold a row for each opponent role, each with the
model of role `lead`, `spawn: named` and the tools listed here: `attacker` with the agent `plan-attacker`
(Read, Grep, Glob), `gate-reader` with the agent `gate-runner` (Read, Grep, Glob, Skill) and
`verifier` with the agent `verifier` (Read, Grep, Glob, Bash), the agent `verifier` being the
agent `checker` renamed, so that `checker` stands in no `agents` list.

#### Scenario: The verifier replaces the checker
- **WHEN** `make lint` reads the inventory after the rename
- **THEN** the agent `verifier` stands in the `verifier` row, `checker` stands in no list, and an `Edit` tool in `agents/verifier.md` fails the lint

### Requirement: Opponent roles are dispatched by name (stage 3)
A plan attack, a gate run and a verification SHALL be dispatched by these names
and not as general-purpose subagents (DEC-7, D-12).

#### Scenario: A plan attack is dispatched
- **WHEN** the planner dispatches the attack on a PLAN
- **THEN** it spawns `plan-attacker`, whose row names its model and the tools Read, Grep and Glob

#### Scenario: A gate run is dispatched
- **WHEN** the lead dispatches gate run 1
- **THEN** it spawns `gate-runner` and not a general-purpose subagent
