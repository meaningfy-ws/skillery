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

A skill SHALL be a procedure, started only by a person typing its command, exactly when its
`SKILL.md` carries `disable-model-invocation: true`; every other skill is listed and fired by the
model. No other field SHALL say how a skill is started (`metadata.invocation` is retired,
`skill-types` DEC-2). No agent SHALL preload a procedure under `skills:`; `make lint` SHALL fail
otherwise (DEC-8, D-2).

#### Scenario: A procedure without the flag

- **WHEN** `rule-steward` loses `disable-model-invocation: true`
- **THEN** it is a listed skill: its description is capped by its type and counted in the sum

#### Scenario: A hidden skill that is not a procedure

- **WHEN** a skill typed `practice` carries `disable-model-invocation: true`
- **THEN** the lint treats it as a procedure: not capped, not summed, not preloadable, whatever its
  type

#### Scenario: An agent preloads a procedure

- **WHEN** an agent lists `session-retrospective` under `skills:`
- **THEN** `make lint` fails and names the agent and the skill

### Requirement: Descriptions fit the measured listing budget

A listed skill's description SHALL have at most 320 characters when typed `methodology` or
`practice`, 200 when `policy` or `template`; listed lines `- <bundle>:<name>: <description>` SHALL
sum to at most 19,000; procedures are neither capped nor counted. The check `description_caps` (SK-3,
blocking) SHALL fail above a cap and list procedures as exempt; the numbers stand once, in it (DEC-7,
D-1).

#### Scenario: An entry description at its cap

- **WHEN** a listed `practice` skill (formerly `entry`) has a description of 320 characters
- **THEN** `make lint` passes, and at 321 it fails and names the skill, its length and the cap

#### Scenario: A policy description over its cap

- **WHEN** a `policy` skill has a description of 201 characters
- **THEN** `make lint` fails and names the skill, its length and the cap 200

#### Scenario: The catalogue outgrows its share

- **WHEN** every description is within its cap and the listed skills together have 19,001 characters
- **THEN** `make lint` fails and prints the sum and the limit

#### Scenario: Entry skills stay visible

- **WHEN** a session starts on a model with a 1,000,000-token context, with the bundles and the other plugins of the measurement before the change
- **THEN** the skill listing shows the description of every installed listed skill

### Requirement: A caller of a procedure asks the person to type it
A skill, an agent or a hook text that needs a `procedure` skill SHALL ask the person to type its full
command, such as `/meaningfy-core:rule-steward`, and SHALL NOT tell the model to run it (D-3).

#### Scenario: A change is archived
- **WHEN** `epic-delivery` has archived a change and writes its closing message
- **THEN** the message asks the person to type `/meaningfy-building:session-retrospective`
