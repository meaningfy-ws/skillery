## ADDED Requirements

### Requirement: A PLAN cites a model invariant instead of restating it
When the project's model states an invariant with an id, a PLAN's `## Invariants` row SHALL cite it
as `<schema name> INV-n`, the schema name being the `name` of the schema file that holds it, and
SHALL NOT restate the rule's text (`model-behaviour` DEC-4).

#### Scenario: A PLAN touches a modelled invariant
- **WHEN** a PLAN's change can break the invariant the `library` schema states as `INV-2`
- **THEN** its invariant row reads `library INV-2` with the paths that can break it, and does not copy the rule
