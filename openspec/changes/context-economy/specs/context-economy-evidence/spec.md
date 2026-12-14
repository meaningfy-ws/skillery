## ADDED Requirements

### Requirement: Token-cost claims cite a recorded measurement

A claim about what a session start-up or a lever costs in tokens SHALL cite a file under
`openspec/changes/context-economy/evidence/` that states its method, its first-call totals
(`cache_creation + cache_read + input`) and what it did not prove.

#### Scenario: A lever is recommended

- **WHEN** a recommendation names a saving, such as connectors off or a path-scoped rule
- **THEN** it points to an evidence file that holds the measured totals and a "Not proven" list
