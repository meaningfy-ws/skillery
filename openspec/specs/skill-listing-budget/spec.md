# skill-listing-budget Specification

## Purpose
Keep the catalogue's entry skills visible in Claude Code's skill listing: every skill declares how it
is started (`metadata.invocation`), procedures are hidden from model invocation and started by a
person, and descriptions stay within caps measured from the listing budget. Created by
`agent-runtime`. Known gap: with superpowers installed, 16 entry skills still show a name only
(`changes/archive/2026-12-13-agent-runtime/deviations.md`, DV-2; issue #445); a follow-up EPIC cuts
further.
## Requirements
### Requirement: Every skill declares how it is started
Every `skills/<name>/SKILL.md` SHALL declare `metadata.invocation` with one of three values:
`entry` (a person's words or the start of an activity fires it), `reference` (another skill or agent
names it) or `procedure` (a person types its command). Agents SHALL NOT need it. A skill SHALL carry
`disable-model-invocation: true` if and only if it is a `procedure`, and no agent SHALL preload a
`procedure` under `skills:`. `make lint` SHALL fail otherwise (DEC-8, D-2).

#### Scenario: A procedure without the flag
- **WHEN** `rule-steward` declares `invocation: procedure` and has no `disable-model-invocation: true`
- **THEN** `make lint` fails and names the skill and the missing key

#### Scenario: A hidden skill that is not a procedure
- **WHEN** a skill declares `invocation: entry` and has `disable-model-invocation: true`
- **THEN** `make lint` fails and names the skill

#### Scenario: An agent preloads a procedure
- **WHEN** an agent lists `session-retrospective` under `skills:`
- **THEN** `make lint` fails and names the agent and the skill

### Requirement: Descriptions fit the measured listing budget
The description of an `entry` skill SHALL have at most 320 characters and that of a `reference` skill at
most 200. The listed skills together, each counted as `- <bundle>:<name>: <description>`, SHALL have at
most 19,000 characters; `procedure` skills are not counted. `make lint` SHALL fail above a cap. The
three numbers SHALL stand once, in the lint, with the measurement they come from (DEC-7, D-1).

#### Scenario: An entry description at its cap
- **WHEN** an `entry` skill has a description of 320 characters
- **THEN** `make lint` passes, and at 321 it fails and names the skill, its length and the cap

#### Scenario: The catalogue outgrows its share
- **WHEN** every description is within its cap and the listed skills together have 19,001 characters
- **THEN** `make lint` fails and prints the sum and the limit

#### Scenario: Entry skills stay visible
- **WHEN** a session starts on a model with a 1,000,000-token context, with the bundles and the other plugins of the measurement before the change
- **THEN** the skill listing shows the description of every installed `entry` skill

### Requirement: A caller of a procedure asks the person to type it
A skill, an agent or a hook text that needs a `procedure` skill SHALL ask the person to type its full
command, such as `/meaningfy-core:rule-steward`, and SHALL NOT tell the model to run it (D-3).

#### Scenario: The weekly review reaches its rules step
- **WHEN** `vault-planning` reaches the rules step of the weekly review
- **THEN** it asks the owner to type `/meaningfy-core:rule-steward`

