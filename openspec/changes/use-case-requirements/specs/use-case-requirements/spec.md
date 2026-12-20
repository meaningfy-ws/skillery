## ADDED Requirements

### Requirement: A use case is written once, as the OpenSpec spec file
The `architecture` skill SHALL define the use case file as the OpenSpec spec file `openspec/specs/<white-name-kebab>/spec.md` in the compact form: one folder per White use case, a `## Purpose` for context, and one `### Requirement:` per use case whose first line is its guarantee as a SHALL statement, followed by `#### Scenario:` blocks.

#### Scenario: The White and Blue templates validate on the pin
- **GIVEN** a use case file filled in from the White and Blue templates under `openspec/specs/`
- **WHEN** the pinned OpenSpec runs `validate --specs --strict`
- **THEN** the file passes

#### Scenario: A requirement body stays within OpenSpec's length limit
- **WHEN** a template's requirement text before its first scenario is measured
- **THEN** it holds at most 500 characters and no `####` heading other than a scenario

### Requirement: A use case is a spec with a row
Each use case id, White and Blue, SHALL have a row in `use-cases.csv` whose `file` names the `spec.md` holding its requirement; a spec that no row names SHALL NOT be treated as a use case.

#### Scenario: Every use case of the fixture project has its row
- **GIVEN** the fixture project of `architecture-records` task 1.2, before and after each archive
- **WHEN** its `use-cases.csv` and its spec files are read
- **THEN** every requirement's use case id has a row naming its `spec.md`, and every present row's file holds that id's requirement

### Requirement: Every scenario carries a stable identifier
Each use case scenario SHALL be named `<UC id>.<key> <name>`, where the key is `MS`, `A<n>` or `E<step><letter>` and the use case id equals the one leading its requirement header; an identifier SHALL NOT be reused.

#### Scenario: Identifiers are unique and match their use case
- **GIVEN** the fixture project's use case files after each archive
- **WHEN** every scenario name is read
- **THEN** each starts with an identifier of the form, prefixed by its requirement's use case id, and none appears twice

#### Scenario: An inserted step does not renumber
- **WHEN** a step is inserted between steps 2 and 3 of a use case with an extension `E3a`
- **THEN** the new step takes the next unused number and `E3a` keeps its identifier

### Requirement: The archive merges a change into the use case file
A change's spec delta against a use case SHALL be merged by the pinned `openspec archive` into its file under `openspec/specs/`.

#### Scenario: An added extension reaches the use case file
- **GIVEN** a change whose delta modifies `UC-W1` to add `UC-W1.E1a` and adds `UC-B1.2`
- **WHEN** the change is archived with the pinned OpenSpec
- **THEN** the use case file holds `UC-W1.E1a` and `UC-B1.2`

### Requirement: The requirements page does not repeat the use cases
The scaffold's `requirements/index.adoc` SHALL hold no functional requirements table and no use case skeleton, and SHALL point to the use cases in `openspec/specs/`.

#### Scenario: The scaffolded page has one pointer
- **WHEN** the requirements page template is read
- **THEN** it has no `FR-` row and no use case flow, keeps the non-functional table, and names `openspec/specs/` and `use-cases.csv`

### Requirement: Stewardship names the use cases among the specs
`spec-stewardship` SHALL state that a spec a `use-cases.csv` row names is a use case, and that a change adding a use case adds its planned row, and its archive replaces OpenSpec's placeholder title and Purpose.

#### Scenario: The skill states the row rule
- **WHEN** `spec-stewardship` is read
- **THEN** it names `use-cases.csv` as what makes a spec a use case, the planned row a change adds with a use case, and the placeholder grooming at archive

### Requirement: Gherkin scenarios cite the scenario identifier
`bdd-gherkin` SHALL require each feature scenario projected from a use case to carry the use case scenario's identifier as a tag.

#### Scenario: A projected scenario is tagged
- **WHEN** a feature scenario is written from extension `UC-W1.E2a`
- **THEN** its tag is `@UC-W1.E2a`
