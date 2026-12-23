## MODIFIED Requirements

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
