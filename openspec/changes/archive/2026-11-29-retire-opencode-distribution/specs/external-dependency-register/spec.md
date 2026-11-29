## MODIFIED Requirements

### Requirement: The compatibility tables are rendered from the register

The dependency tables in `docs/environment/external-dependencies.md` and `mcp-setup.md` SHALL be
generated from `dependencies.yaml` between generated-section markers, and drift between the register
and the docs SHALL fail validation. The prose around the tables stays hand-written.

#### Scenario: A register edit without regeneration

- **WHEN** a contributor changes a dependency's `claude_install` and does not run `make skill-inventory`
- **THEN** validation fails and names the regeneration command
