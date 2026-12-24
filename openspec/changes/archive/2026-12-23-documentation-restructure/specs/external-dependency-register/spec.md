## ADDED Requirements

### Requirement: Bundle pages group dependencies by who installs them
A bundle page SHALL list the register entries of its bundle: those with its `bundle` key, and, for an
entry without that key, those whose `used_by` names the bundle or one of its skills or agents. It SHALL
group them as required, optional (`optional` key) and installed by a project's own commands
(`per_project` key), and SHALL list the external skills of the bundles it requires.

#### Scenario: An optional dependency
- **WHEN** a register entry of a bundle has `optional: true`
- **THEN** that bundle's page lists it under Optional

## MODIFIED Requirements

### Requirement: The compatibility tables are rendered from the register

The dependency tables in `docs/development/external-dependencies.md` and `mcp-setup.md` SHALL be
generated from `dependencies.yaml` between generated-section markers, and drift between the register
and the docs SHALL fail validation. The prose around the tables stays hand-written.

#### Scenario: A register edit without regeneration

- **WHEN** a contributor changes a dependency's `claude_install` and does not run `make skill-inventory`
- **THEN** validation fails and names the regeneration command

### Requirement: The per-bundle install table is generated from the register
The register SHALL generate a table of external skills per bundle, with their Claude Code install
commands, from the entries that have a `bundle` key, between generated-section markers, in
`docs/environment/setup.md`. Drift between the register and that document SHALL fail
validation. Nothing SHALL install these skills automatically (D-7; Claude Code only, D-28).

#### Scenario: A register edit without regeneration
- **WHEN** a contributor adds a skill to a `bundle` entry and does not run `make skill-inventory`
- **THEN** validation fails and names the regeneration command

#### Scenario: A reader sets up a bundle
- **WHEN** a reader follows the Claude Code setup document for a bundle with external skills
- **THEN** the document lists those skills and the command that installs them
