# catalogue-model Specification

## Purpose
How the catalogue describes itself: the facets every skill and agent declares from one vocabulary
file, the bundles each bundle requires, the generated catalogue map, and the documentation register.

## Requirements

### Requirement: Every skill and agent declares its facets

Every `skills/<name>/SKILL.md` and every `agents/<name>.md` SHALL declare five facets as string values
under frontmatter `metadata`: `purpose`, `area`, `subject`, `stage` and `maturity`. Each skill SHALL
also declare the skill-only facet `type` (capability `skill-types`). Each value SHALL be one of the
values listed for that facet in `facets.yaml` at the repository root. A facet SHALL hold exactly one
value. Validation SHALL fail for a missing facet, a list, or a value outside the vocabulary.

#### Scenario: A value outside the vocabulary

- **WHEN** a skill declares `metadata.stage: deploy` and `facets.yaml` lists no `deploy` under `stage`
- **THEN** validation fails, naming the skill, the facet and the allowed values

#### Scenario: An agent without facets

- **WHEN** an agent file has no `metadata.stage`
- **THEN** validation fails for that agent

#### Scenario: An agent needs no skill type

- **WHEN** an agent declares the five facets and `type: delegated`, and no `metadata.type`
- **THEN** validation passes for that agent

### Requirement: Facet vocabularies live in one file

`facets.yaml` SHALL be the only place where facet values and their one-line explanations are defined:
the facets of skills and agents under `facets:`, the skill-only facets under `skill_facets:`. The
inventory generator and the validator SHALL read it, and no other file SHALL hold a list of purposes
or categories. The skill type names SHALL equal those defined in `requirements.yaml`. The generator
SHALL fail on an unknown `type` and not on a missing one, whose presence the lint checks.

#### Scenario: A new value is needed

- **WHEN** a contributor needs a new `subject` value
- **THEN** they add one line to `facets.yaml`, and no change to the generator or the validator is
  needed

#### Scenario: The map during the migration

- **WHEN** some skills have no `metadata.type` yet and `make skill-inventory` runs
- **THEN** it writes the map, showing `—` in their `type` cell

### Requirement: The catalogue map is generated and covers skills and agents

The catalogue map SHALL be a page of the site's architecture section, generated from `bundles.yaml`,
`facets.yaml` and the skill and agent files: by bundle (requirements, edges, mods) with one diagram per
bundle, a table per facet listing skills and agents per value, a `type` table for skills, and the type
work list. No diagram SHALL have more than 40 edges. Mods declare no facets. The drift test SHALL fail
when the file differs from what the generator produces.

#### Scenario: An agent's facet changes

- **WHEN** an agent's `metadata.stage` changes and the map is not regenerated
- **THEN** the drift test fails

#### Scenario: Looking up the reusable skills

- **WHEN** a reader looks for skills by kind after `posture` retired
- **THEN** the map has no `posture` table, and its `type` table's `policy` row lists every skill
  declaring `type: policy`, and no agent

#### Scenario: The navigator bundle in the map

- **WHEN** a reader opens the map's by-bundle view
- **THEN** `meaningfy-navigator` lists the mod `navigator` and no facet table lists it

#### Scenario: The diagrams of the map

- **WHEN** the map is generated
- **THEN** it holds one diagram per bundle, none has more than 40 edges, and no diagram draws every
  bundle's skills and agents at once

### Requirement: The documentation register covers every documentation view

`docs/modules/ROOT/pages/development/index.adoc` §8 SHALL hold the documentation register. Each row
SHALL name a view (a path or a glob), its kind (generated or hand-written), its source or the one topic
it owns, and the make target that renders it when it is generated. Every `docs/**/*.adoc` and
`docs/**/*.md` file, and `README.md`, `AGENTS.md` and `CLAUDE.md`, SHALL match a row. Validation SHALL
fail for a file that matches none.

#### Scenario: A new doc without a register row

- **WHEN** a contributor adds `docs/modules/ROOT/pages/environment/new-guide.adoc` and no register row
  matches it
- **THEN** validation fails, naming the file

#### Scenario: A generated view

- **WHEN** a reader looks up the catalogue map in the register
- **THEN** its row says it is generated, from which sources, by `make skill-inventory`

### Requirement: The purpose facet names Meaningfy's activities

The values of the `purpose` facet in `facets.yaml` SHALL be Meaningfy's activities (software
development, modelling, client delivery, advising, content, offers, proposals, CRM, devops and
personal knowledge, as approved by the owner), and a new value SHALL be added only with the owner's
approval. A bundle's skills and agents SHALL each declare the activity they serve.

#### Scenario: A skill tagged with a retired purpose

- **WHEN** a skill declares `metadata.purpose: quality` after the vocabulary change
- **THEN** validation fails, naming the skill and listing the activity values
