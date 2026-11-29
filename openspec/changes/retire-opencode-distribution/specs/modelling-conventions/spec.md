## RENAMED Requirements

- FROM: `### Requirement: Dual-CLI parity`
- TO: `### Requirement: Single-source shipping`

## MODIFIED Requirements

### Requirement: Single-source shipping

The skill SHALL ship to Claude Code from its single source in `skills/` (installed from there, with
no committed per-CLI copy), and its body SHALL stay CLI-agnostic.

#### Scenario: The catalogue is validated

- **WHEN** `make validate` runs over the change
- **THEN** `modelling-conventions` resolves under `meaningfy-architecture` in `bundles.yaml`, the
  bundle renderings are in sync, and the body-agnosticism gate passes
