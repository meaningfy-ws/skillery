## ADDED Requirements

### Requirement: A use case is written once, as the OpenSpec spec file
The `architecture` skill SHALL define the use case file as an OpenSpec spec file in the compact form: one folder per White use case holding `spec.md`, a `## Purpose` for context, and one `### Requirement:` per use case whose first line is its guarantee as a SHALL statement, followed by `#### Scenario:` blocks.

#### Scenario: The White and Blue templates validate on the pin
- **GIVEN** a use case file filled in from the White and Blue templates
- **WHEN** the pinned OpenSpec runs `validate --specs --strict` through the `openspec/specs` link
- **THEN** the file passes

#### Scenario: A requirement body stays within OpenSpec's length limit
- **WHEN** a template's requirement text before its first scenario is measured
- **THEN** it holds at most 500 characters and no `####` heading other than a scenario

### Requirement: Every scenario carries a stable identifier
Each use case scenario SHALL be named `<UC id>.<key> <name>`, where the key is `MS`, `A<n>` or `E<step><letter>` and the use case id equals the one leading its requirement header; an identifier SHALL NOT be reused.

#### Scenario: Identifiers are unique and match their use case
- **GIVEN** the fixture's use case folder after each archive
- **WHEN** every scenario name is read
- **THEN** each starts with an identifier of the form, prefixed by its requirement's use case id, and none appears twice

#### Scenario: An inserted step does not renumber
- **WHEN** a step is inserted between steps 2 and 3 of a use case with an extension `E3a`
- **THEN** the new step takes the next unused number and `E3a` keeps its identifier

### Requirement: The archive merges a change into the use case file
A change's spec delta against a use case SHALL be merged by the pinned `openspec archive` into the file in the use case folder, through the link, leaving the link in place.

#### Scenario: An added extension reaches the use case file
- **GIVEN** a change whose delta modifies `UC-W1` to add `UC-W1.E1a` and adds `UC-B1.1`
- **WHEN** the change is archived with the pinned OpenSpec
- **THEN** the use case file holds `UC-W1.E1a` and `UC-B1.1`, and `openspec/specs` is still a link

### Requirement: A scaffolded project links its specs to the use case folder
`scaffold.sh` SHALL create `openspec/specs` as a relative link to the use case folder when `openspec/specs` is absent, and SHALL leave an existing directory in place with a note.

#### Scenario: A new project gets the link
- **WHEN** the scaffold writes a project with `openspec/`
- **THEN** `openspec/specs` is a link that resolves to the use case folder

#### Scenario: An existing specs directory is kept
- **GIVEN** a project whose `openspec/specs` is a directory holding a spec
- **WHEN** the scaffold runs again
- **THEN** the directory and its spec are unchanged and the output names the manual move

#### Scenario: A re-run keeps the link
- **GIVEN** a scaffolded project whose `openspec/specs` is the link
- **WHEN** the scaffold runs again with `--skip-existing` or with `--force`
- **THEN** `openspec/specs` is still the link to the use case folder

#### Scenario: A dry run creates no link
- **WHEN** the scaffold runs with `--dry-run`
- **THEN** it prints the link it would make and creates nothing

### Requirement: The integrity guard watches the use case files
`check_test_integrity.py` SHALL treat a change to a file under the target of an `openspec/specs` link inside the repository as a scenario or spec change.

#### Scenario: A direct edit of a use case file is found
- **GIVEN** a repository whose `openspec/specs` links to the use case folder
- **WHEN** a use case file changes with no decision line naming it
- **THEN** the guard prints the file with "scenario or spec changed" and exits 1

#### Scenario: A decision line lifts it
- **WHEN** an open change's `design.md` holds a line with a decision id and that file's path
- **THEN** the guard prints the finding as lifted and exits 0

#### Scenario: A link that leaves the repository adds nothing
- **WHEN** `openspec/specs` links outside the repository
- **THEN** the guard watches no extra path and reports nothing for it

#### Scenario: A retargeted link is found
- **WHEN** a branch changes where `openspec/specs` points, with no decision line naming it
- **THEN** the guard reports `openspec/specs` as a spec change and exits 1

#### Scenario: A README in the use case folder is not a spec
- **WHEN** only the use case folder's `README.md` changes
- **THEN** the guard reports nothing

### Requirement: The requirements page does not repeat the use cases
The scaffold's `requirements/index.adoc` SHALL hold no functional requirements table and no use case skeleton, and SHALL point to the use case folder.

#### Scenario: The scaffolded page has one pointer
- **WHEN** the requirements page template is read
- **THEN** it has no `FR-` row and no use case flow, keeps the non-functional table, and names the use case folder

### Requirement: Stewardship names the use case files as the truth where linked
`spec-stewardship` SHALL state that where `openspec/specs` links to the use case folder the use case files are the durable truth the archive merges into, and that elsewhere `openspec/specs/` holds it.

#### Scenario: The skill states both cases
- **WHEN** `spec-stewardship` is read
- **THEN** it names the use case files as the truth behind the link and `openspec/specs/` as the truth without one

### Requirement: Gherkin scenarios cite the scenario identifier
`bdd-gherkin` SHALL require each feature scenario projected from a use case to carry the use case scenario's identifier as a tag.

#### Scenario: A projected scenario is tagged
- **WHEN** a feature scenario is written from extension `UC-W1.E2a`
- **THEN** its tag is `@UC-W1.E2a`
