## ADDED Requirements

### Requirement: The setup manifest describes each release
`quality/setup-manifest.json` SHALL be written by `make bundles` from scaffold runs per archetype and
tier, holding the toolkit version, the pins, the standard files and the hash of each scaffolded
`scripts/quality/` file. A test SHALL fail when it differs from a fresh one, and one when the three
OpenSpec pin values differ.

#### Scenario: The OpenSpec pin raised in one place
- **WHEN** `openspec/openspec-version.txt` is raised and the template's `OPENSPEC_VERSION` is not
- **THEN** the one-value test fails naming the values

#### Scenario: A template changed without regenerating
- **WHEN** a file under `project-setup/assets/templates/quality/` changes and `make bundles` was not run
- **THEN** the freshness test fails naming the manifest
