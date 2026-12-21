## ADDED Requirements

### Requirement: The setup manifest describes each release
`quality/setup-manifest.json` SHALL be written by `make bundles` from scaffold runs per code
archetype and tier, and SHALL hold the toolkit version, `QUALITY_VERSION`, the `AGENTS.md` template
version, the OpenSpec check pin, the standard files per archetype and tier, and the hash of every
file the scaffold writes under `scripts/quality/`. A test SHALL fail when the committed manifest
differs from a fresh one, and one when `openspec/openspec-version.txt`, the scaffolder's
`OPENSPEC_PIN` and the template's `OPENSPEC_VERSION` differ.

#### Scenario: The OpenSpec pin raised in one place
- **WHEN** `openspec/openspec-version.txt` is raised and the template's `OPENSPEC_VERSION` is not
- **THEN** the one-value test fails naming the values

#### Scenario: A template changed without regenerating
- **WHEN** a file under `project-setup/assets/templates/quality/` changes and `make bundles` was not run
- **THEN** the freshness test fails naming the manifest
