## MODIFIED Requirements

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

`docs/skill-inventory.md` SHALL be generated from `bundles.yaml`, `facets.yaml` and the skill and agent
files: by bundle (requirements, edges, mods), a table per facet listing skills and agents per value,
a `type` table for skills, and the type work list. Mods declare no facets. The drift test SHALL fail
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
