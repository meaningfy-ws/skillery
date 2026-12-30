# role-inventory Specification

## Purpose
One data file, `skills/guardrails/assets/role-inventory.json`, states per role what an agent may use:
model, effort, tools, rules activity and guard patterns. The lint holds each catalogue agent to its
row, the role and activity tables are rendered from it, hooks find a call's role from its agent type,
and one audit shows how subagents ran. Created by `agent-runtime`; the rules that act on spawns,
bypasses and kills are added by `role-rules`.

## Requirements

### Requirement: One data file states what each role may use
`skills/guardrails/assets/role-inventory.json` SHALL be the one source, per role, of the model, the
effort, the agents that have the role, the tools an agent may list, the rules activity, how a spawn
names it, the command families that may use the sandbox bypass and the commands that are denied. It
SHALL hold rows for the agents that are not ours: `general-purpose`, `Explore` and forks.

#### Scenario: The agents that are not ours have rows
- **WHEN** the inventory is read for `general-purpose`, `Explore` and forks
- **THEN** it holds rows for them

### Requirement: Another change may add to the inventory
Another change MAY add entries and rows; a new key SHALL be a logged change of this capability (DEC-12, DEC-17, D-6).

#### Scenario: Another change adds denied commands
- **WHEN** `delivery-economy` adds an entry with `id`, `match` and `message` to `roles.builder.deny_commands`
- **THEN** the schema check passes and no code changes

### Requirement: The role of a call comes from the agent type
A hook SHALL take a call with neither `agent_id` nor `agent_type` as the role `lead`. Otherwise it SHALL
look up `agent_type`, without the prefix of a bundle of this catalogue, in the `agents` lists, and SHALL
take an agent that no row names, or that another plugin provides, as `unlisted`. An agent name SHALL stand in the `agents` list of one role only. A builder SHALL be a
call that has an `agent_id` and the role `builder` (D-6, INV-1).

#### Scenario: An agent runs as the main session
- **WHEN** a session started with `--agent ops-watch` runs a command, so the call has an `agent_type` and no `agent_id`
- **THEN** its role is `watch`

#### Scenario: A builder is recognised
- **WHEN** a hook receives a call with an `agent_id` and the `agent_type` `meaningfy-building:implementer`
- **THEN** its role is `builder`

#### Scenario: The lead is recognised
- **WHEN** a hook receives a call with no `agent_id` and no `agent_type`
- **THEN** its role is `lead`

#### Scenario: Another plugin's agent with one of our names
- **WHEN** a hook receives a call with an `agent_id` and the `agent_type` `other-plugin:implementer`
- **THEN** its role is `unlisted`

#### Scenario: A project agent without a role
- **WHEN** a hook receives a call of the project's own agent `data-loader`, which no row names
- **THEN** its role is `unlisted`

### Requirement: The lint holds each catalogue agent to its row
`make lint` SHALL fail when the inventory breaks its schema, when an agent name stands in two `agents`
lists, or when a catalogue agent's `metadata.role`, `model`, `effort` or `tools` disagrees with its row; the
row's tools are the most an agent may list. It SHALL NOT check agents outside the catalogue (DEC-12,
DEC-13, D-7).

#### Scenario: A tool outside the row
- **WHEN** `agents/checker.md` lists `Edit` under `tools:`
- **THEN** `make lint` fails and names the agent, the role `checker` and the tool

#### Scenario: Effort differs
- **WHEN** the row `builder` has the effort `medium` and `agents/implementer.md` declares none
- **THEN** `make lint` fails and names the agent and the expected effort

### Requirement: The role and activity tables are rendered
`make skill-inventory` SHALL render the activity table of `activity-tools.md` and the role table of
`docs/modules/ROOT/pages/development/agent-roles.adoc` from the inventory, and `make validate` SHALL fail when a rendered table
differs from it (DEC-12, D-7).

#### Scenario: A table is edited by hand
- **WHEN** someone changes a cell of the activity table and not the inventory
- **THEN** `make validate` fails and names the file and the command that renders it

### Requirement: One audit shows how subagents ran
`session-retrospective` SHALL hold one script that counts, per agent type, the models used, the writes by
Bash against those by Edit and Serena, the sandbox bypasses, whether the rules were present, and the
warnings of the role rules against the number of spawns, and that names each Opus run outside a role that
names Opus. A role other than the agent's own SHALL count only when the brief starts with its
`role: <id>` line.

#### Scenario: An Opus run outside its role
- **WHEN** a `checker` ran on Opus in the audited sessions
- **THEN** the audit lists it as an Opus run outside its role

#### Scenario: A general agent on Opus, with and without its role
- **WHEN** two `general-purpose` agents ran on Opus and only one brief starts with `role: attack`
- **THEN** the audit lists the other one as an Opus run outside its role

#### Scenario: The number for the switch
- **WHEN** an audited EPIC has 40 spawns and 1 warning
- **THEN** the last line reads `warnings 1 of 40 spawns (2.5 %)`

### Requirement: The audit prints counts and names only
Without the inventory the script SHALL print the other counts and say what it could not
judge. It SHALL print counts and names only, never prompt or command text (DEC-18, D-12).

#### Scenario: The audit runs without the inventory
- **WHEN** the script runs without the inventory
- **THEN** it prints the other counts and says what it could not judge, with no prompt or command text

### Requirement: A repository file adapts the inventory
A repository MAY hold `docs/navigator/role-inventory.json`; a list it gives SHALL replace the
catalogue's list of the same key. It SHALL NOT change a mode: the key `modes` in it SHALL be reported
to the calling model and ignored (DEC-12, DEC-17, D-6).

#### Scenario: A repository replaces a list
- **WHEN** `docs/navigator/role-inventory.json` gives `roles.builder.deny_commands` an empty list
- **THEN** a builder in that repository is held only to the commands denied to every subagent

#### Scenario: A repository tries to change a mode
- **WHEN** the repository's file holds the key `modes`
- **THEN** the key is reported to the calling model and ignored

### Requirement: Denied commands apply to subagents only
Denied commands SHALL apply only to a call that has an `agent_id`; a session started as an agent
(`--agent`) and the lead SHALL NOT be held to them. An `unlisted` subagent SHALL be held to the commands
denied to every subagent (D-6, INV-1).

#### Scenario: An agent runs as the main session
- **WHEN** a session started with `--agent ops-watch` runs a command, so the call has an `agent_type` and no `agent_id`
- **THEN** its role is `watch`, and the commands denied to every subagent are not denied to it

#### Scenario: A project agent without a role
- **WHEN** a hook receives a call of the project's own agent `data-loader`, which no row names
- **THEN** its role is `unlisted`, and the commands denied to every subagent are denied to it

### Requirement: A spawn names an agent with a model, or passes one
In the mode `warn`, the spawn rule SHALL let the spawn run and tell the caller when the agent's row asks
for a model, or no row names the agent, and the spawn passes none, and when a fork's prompt has no line
`fork-reason:`. In the mode `deny`, which the inventory ships, it SHALL refuse the same spawns; the loose
mode of the guard engine turns the refusal into a warning. Each message SHALL end in
`[role-rule: spawn-model]`.

#### Scenario: A general agent without a model
- **WHEN** the lead spawns `general-purpose` in a strict repository and passes no model
- **THEN** the spawn is refused and the lead reads that it must pass a model or name a catalogue agent

#### Scenario: A catalogue agent by name
- **WHEN** the lead spawns `meaningfy-building:implementer` and passes no model
- **THEN** the spawn runs without a warning

#### Scenario: A fork without a reason
- **WHEN** the lead forks itself in a strict repository and the prompt has no `fork-reason:` line
- **THEN** the fork is refused and the lead reads that a fork needs a stated reason

### Requirement: A caller always has one spawn that is accepted
When the caller's model cannot be ranked, so that every explicit model is refused, the spawn rule SHALL
let a spawn without a model run with a warning, in the mode `deny` too.

#### Scenario: A caller whose model cannot be ranked
- **WHEN** the lead spawns `general-purpose` in a strict repository while the thresholds file is missing or the caller's model is not known yet
- **THEN** the spawn with a model is refused and the lead reads to pass none, and the spawn without a model runs with a warning

### Requirement: The spawn mode changes to deny only on audit evidence
The mode SHALL change to `deny` only with the audit of one delivered EPIC of
at least 20 spawns in which the warnings of the spawn and bypass rules stayed under 5 % of the spawns
(DEC-14, D-10).

#### Scenario: Too many warnings in the audit
- **WHEN** the audit of a delivered EPIC of at least 20 spawns shows warnings of the spawn and bypass rules at 5 % of the spawns or more
- **THEN** the mode does not change to `deny`

### Requirement: The sandbox bypass stays inside the role's command families
In the mode `warn`, the bypass rule SHALL tell the caller, with the marker `[role-rule: sandbox-bypass]`,
when a Bash call bypasses the sandbox and a part of the command is neither harmless nor in a command family
of the role; in the mode `deny` it SHALL refuse the call (DEC-14, D-10).

#### Scenario: A test run with the bypass
- **WHEN** a builder bypasses the sandbox for `cd /w && uv run pytest tests/a.py`
- **THEN** the call runs without a warning

#### Scenario: A command outside the families
- **WHEN** a builder bypasses the sandbox for `uv run pytest tests/a.py && rm -rf build`
- **THEN** the call runs and the builder reads that `rm -rf build` may not use the bypass

### Requirement: A subagent does not kill processes by pattern
Every subagent's `pkill -f` and `killall` SHALL be denied, bare or inside a wrapper such as `timeout` or
`bash -c`, with the advice to kill the process id it started. The denial SHALL hold when the inventory is
missing or broken. The lead's SHALL NOT be denied. When the person has set the guard engine to its loose
mode, the denial SHALL become a warning (DEC-17, D-9, D-10, INV-2).

#### Scenario: A wrapped kill
- **WHEN** a builder runs `timeout 60 bash -c 'pkill -f pytest'`
- **THEN** the call is denied and names the way to stop only its own process

#### Scenario: The inventory is broken
- **WHEN** the inventory is not valid JSON and a subagent runs `killall node`
- **THEN** the call is denied and the reason says that the inventory cannot be read

#### Scenario: The engine is in its loose mode
- **WHEN** the person has set the loose mode and a subagent runs `pkill -f pytest`
- **THEN** the call runs and the subagent reads the advice to kill only the process it started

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

### Requirement: A role with no catalogue agent records why
A role row SHALL carry a non-empty `no_agent_reason` when no `agents/*.md` declares it as its
`metadata.role` (rows of `skills/guardrails/assets/role-inventory.json`), and the lint check
`role_agent_or_reason` (BU-4) SHALL report a row without one; it replaces the advisory
`role_inventory_report`.

#### Scenario: A new role without an agent or a reason
- **WHEN** a row `tester` is added that no agent declares and that has no `no_agent_reason`
- **THEN** `role_agent_or_reason` fails, naming the row and the fix "add the reason"

#### Scenario: The last agent of a role is removed
- **WHEN** the only agent declaring a role is deleted and the row carries no reason
- **THEN** `role_agent_or_reason` fails, naming the row

### Requirement: The merged reviewer and the gap check have set players
The `reviewer-merged` role SHALL be played by `code-reviewer`; the
`gap-check` row SHALL keep general-purpose with `spawn: model` and the reason "run inline by the
planner" (agent-contract DEC-1, DEC-9).

#### Scenario: The gap check has no catalogue agent
- **WHEN** the lint runs on the `gap-check` row, which no agent declares
- **THEN** `role_agent_or_reason` passes on the reason "run inline by the planner"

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
