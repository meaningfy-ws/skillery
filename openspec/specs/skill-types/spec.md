# skill-types Specification

## Purpose

Every skill declares one type (methodology, practice, policy or template) in `metadata.type`; the type
sets the description cap and the checks that apply, and replaces the retired `invocation` and `posture`.
Created by archiving change skill-types.

## Requirements

### Requirement: Every skill declares exactly one type

Every `skills/<name>/SKILL.md` SHALL declare `metadata.type` as one string listed under
`skill_facets.type` in `facets.yaml` (`methodology`, `practice`, `policy`, `template`), names equal to
those defined in `requirements.yaml`. Agents SHALL NOT declare it. The check `skill_type_declared`
(SK-1, blocking once the migration is done) SHALL report a missing or unknown value and an agent's
`metadata.type`, naming file and fix; a list is reported once, by the metadata-strings rule (DEC-8).

#### Scenario: An untyped skill

- **WHEN** a new skill has no `metadata.type`
- **THEN** `make lint` fails, naming its `SKILL.md` and the four allowed values

#### Scenario: Two types at once

- **WHEN** a skill declares `type: [practice, template]`
- **THEN** `make lint` fails with one finding, from the metadata-strings rule, and
  `skill_type_declared` lists the skill as exempt

#### Scenario: An agent given a skill type

- **WHEN** an agent declares `metadata.type: practice`
- **THEN** `make lint` fails, naming the agent file and its top-level `type:` as the place for its kind

#### Scenario: A fifth name in one file only

- **WHEN** `facets.yaml` lists `evidence` under `skill_facets.type` and `requirements.yaml` does not
- **THEN** `make test` fails on the two lists of type names

### Requirement: A skill that owns a workflow file is a methodology

A skill that holds `assets/workflows/*.workflow.json` SHALL be typed `methodology`;
`skill_type_declared` SHALL fail otherwise. A methodology without a workflow file SHALL NOT fail the
check; it SHALL appear in the catalogue map's type work list (DEC-8).

#### Scenario: A practice gains a workflow

- **WHEN** `bdd-gherkin`, typed `practice`, gains `assets/workflows/scenarios.workflow.json`
- **THEN** `make lint` fails, naming the skill, the workflow file and its type

#### Scenario: A governance methodology without a workflow

- **WHEN** `rulebook` is typed `methodology` and holds no workflow file
- **THEN** `make lint` passes and the map's type work list names `rulebook`

### Requirement: Retired keys stay retired

No skill and no agent SHALL carry `metadata.invocation` or `metadata.posture`; `skill_type_declared`
SHALL report each one with the fix "remove it". A skill is a procedure, hidden from the listing,
exactly when it carries `disable-model-invocation: true` (DEC-2, DEC-3).

#### Scenario: An old template copied

- **WHEN** a contributor copies an old skill with `posture: precise` and `invocation: entry`
- **THEN** `make lint` fails with one finding per retired key

### Requirement: The catalogue map lists the type work list

`architecture/modules/architecture/pages/catalogue-map.adoc` SHALL hold a generated `## Type work list` with two tables: the mixed skills
(a skill not typed `template` that holds a `templates/` or `assets/templates/` folder) with their
type, and the methodologies with no workflow file. The work list SHALL NOT fail any check; the
existing drift test SHALL keep it current (DEC-6, DEC-7).

#### Scenario: The mixed skills at the end of the migration

- **WHEN** the migration is complete and the map is regenerated
- **THEN** the mixed table lists 13 skills, among them `epic-delivery` as `methodology` and
  `infrastructure-security` as `policy`

#### Scenario: A template folder added

- **WHEN** a practice gains `assets/templates/` and the map is not regenerated
- **THEN** the drift test fails
