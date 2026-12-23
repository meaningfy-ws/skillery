## ADDED Requirements

### Requirement: Each invariant names its kind and its home
Each row of a PLAN's `## Invariants` section SHALL carry a *Kind* cell, `state` or `history`, and a
*Home* cell: the aggregate the invariant belongs to, and the model validator, contract or test that
carries it. How a home is chosen SHALL be `design-by-contract`'s rule, which `epic-planning` cites
and does not restate. Both `design.md` template copies, the `project-setup` one and the repository's
own spine schema, SHALL hold the two cells and stay identical. `clarity-gate`'s item on placed test
cases SHALL fail a row without both cells. The edit to `epic-planning` SHALL NOT make its prose
larger (contracts-in-code DEC-8; owner decision 10).

#### Scenario: An invariant that spans two aggregates
- **WHEN** `epic-planning` derives a PLAN whose invariant keeps one label the same in two stores
- **THEN** its Home cell names a service postcondition or an event, not a model validator, and its Kind cell reads `state`

#### Scenario: A status that only moves forward
- **WHEN** a PLAN holds an invariant that an order's status never moves back
- **THEN** its Kind cell reads `history`, and its Home cell names a postcondition over the old value and a stateful property

#### Scenario: A row without a home
- **WHEN** the gate scores a PLAN whose invariant row has no Home cell
- **THEN** the item on placed test cases fails and the PLAN does not pass
