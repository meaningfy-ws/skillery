## ADDED Requirements

### Requirement: One table recommends the Claude Code tools for each activity
The catalogue SHALL hold one table, in `guardrails`, that names the recommended tools for each
activity and a fallback for each. It SHALL name a tool only by a name the CLI exposes to the agent.
Agents, delivery briefs and the instruction template SHALL point to the table and SHALL NOT carry
their own tool rules (proposal DEC-8). A worker's side-effect limit, such as the reviewer's
read-only use of a code tool, is not a tool rule and stays in the agent (D-29).

#### Scenario: An agent looks up the tools for code work
- **WHEN** an agent starts a task that reads or changes code
- **THEN** the table gives it the recommended tools for that activity under names it can call, and the fallback when one is absent

#### Scenario: The table names a tool an agent cannot call
- **WHEN** a row's Claude Code cell names a tool that an agent named in that row's Agents cell does not carry in its `tools:` list, globs included
- **THEN** the lint check `activity_tools_table` fails and names the row and the agent

#### Scenario: The lead row
- **WHEN** a row's Agents cell says `lead`
- **THEN** the check maps it to the agent `team-lead` and compares that agent's `tools:` list

#### Scenario: The Fallback column is not checked
- **WHEN** a row's Fallback cell names a tool no agent carries
- **THEN** the lint check `activity_tools_table` does not fail on it

## REMOVED Requirements

### Requirement: One table recommends the tools for each activity
**Reason**: its scenario *The opencode column is not checked* names a column the table no longer has, and a MODIFIED delta cannot drop a scenario.
**Migration**: replaced by *One table recommends the Claude Code tools for each activity* (ADDED above), the same text with the Fallback column in place of the opencode one.
