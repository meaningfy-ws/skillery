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
SHALL hold rows for the agents that are not ours: `general-purpose`, `Explore` and forks. Another change
MAY add entries and rows; a new key SHALL be a logged change of this capability (DEC-12, DEC-17, D-6).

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
`docs/development/agent-roles.md` from the inventory, and `make validate` SHALL fail when a rendered table
differs from it (DEC-12, D-7).

#### Scenario: A table is edited by hand
- **WHEN** someone changes a cell of the activity table and not the inventory
- **THEN** `make validate` fails and names the file and the command that renders it

### Requirement: One audit shows how subagents ran
`session-retrospective` SHALL hold one script that counts, per agent type, the models used, the writes by
Bash against those by Edit and Serena, the sandbox bypasses, whether the rules were present, and the
warnings of the role rules against the number of spawns, and that names each Opus run outside a role that
names Opus. A role other than the agent's own SHALL count only when the brief starts with its
`role: <id>` line. Without the inventory the script SHALL print the other counts and say what it could not
judge. It SHALL print counts and names only, never prompt or command text (DEC-18, D-12).

#### Scenario: An Opus run outside its role
- **WHEN** a `checker` ran on Opus in the audited sessions
- **THEN** the audit lists it as an Opus run outside its role

#### Scenario: A general agent on Opus, with and without its role
- **WHEN** two `general-purpose` agents ran on Opus and only one brief starts with `role: attack`
- **THEN** the audit lists the other one as an Opus run outside its role

#### Scenario: The number for the switch
- **WHEN** an audited EPIC has 40 spawns and 1 warning
- **THEN** the last line reads `warnings 1 of 40 spawns (2.5 %)`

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
`fork-reason:`. In the mode `deny` it SHALL refuse the same spawns. Each warning SHALL end in
`[role-rule: spawn-model]`. The mode SHALL change to `deny` only with the audit of one delivered EPIC of
at least 20 spawns in which the warnings of the spawn and bypass rules stayed under 5 % of the spawns
(DEC-14, D-10).

#### Scenario: A general agent without a model
- **WHEN** the lead spawns `general-purpose` and passes no model
- **THEN** the spawn runs and the lead reads that it must pass a model or name a catalogue agent

#### Scenario: A catalogue agent by name
- **WHEN** the lead spawns `meaningfy-building:implementer` and passes no model
- **THEN** the spawn runs without a warning

#### Scenario: A fork without a reason
- **WHEN** the lead forks itself and the prompt has no `fork-reason:` line
- **THEN** the fork runs and the lead reads that a fork needs a stated reason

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
