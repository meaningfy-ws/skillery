## RENAMED Requirements

- FROM: `### Requirement: Dual-CLI parity and deferred scope`
- TO: `### Requirement: Single-source shipping and deferred scope`

## MODIFIED Requirements

### Requirement: Single-source shipping and deferred scope

The skill SHALL ship to Claude Code from its single source in `skills/` (installed from there, with
no committed per-CLI copy), and its body SHALL stay CLI-agnostic. This
skill SHALL NOT introduce a model2owl configuration/transformation skill, an ontology/semantic-modelling
skill, or a greenfield LinkML workflow. Custom generator code IS in scope for the
skill — tested, projectable scripts shipped in its `scripts/linkml_neo4j/` (see the generators
requirement above); the prior blanket deferral of "new tooling or CLI" applied to the skill's
original, documentation-only scope and does not extend to this narrower, tested-and-projected class of
scripts.

#### Scenario: The catalogue is validated

- **WHEN** `make validate` runs over the change
- **THEN** `linkml-engineering` resolves under `meaningfy-architecture` in `bundles.yaml`, the bundle
  renderings are in sync, the version-sync gate passes, and no deferred artefact (model2owl skill,
  ontology skill, new tooling) is present

#### Scenario: A new custom generator is proposed

- **WHEN** a change proposes adding a custom generator as tested code with a `project-setup`
  projection path
- **THEN** it is in scope for `linkml-engineering`, distinguishing it from the general "new tooling or
  CLI" deferral, and its code lives in the skill's `scripts/`
