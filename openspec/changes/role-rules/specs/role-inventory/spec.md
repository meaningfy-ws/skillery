## ADDED Requirements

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
