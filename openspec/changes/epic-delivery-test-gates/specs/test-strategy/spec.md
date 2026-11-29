## ADDED Requirements

### Requirement: A check runs only when its result is uncertain
`test-strategy` SHALL state, once, that a test run whose result is already known is not run, and
that the next gate which runs that test anyway is its evidence. A non-test check (lint, types,
architecture, docs) MAY be re-run, because it is cheap. Its *Before you hand over* rows SHALL
re-run only the checks whose result is now uncertain. `epic-delivery` SHALL apply the principle
and cite it, never restate it (epic-delivery-test-gates DEC-2).

#### Scenario: A certain result
- **WHEN** a check's last run was green and nothing it reads has changed in a way that could change the outcome
- **THEN** it is not re-run, and the next scheduled gate is its evidence

#### Scenario: A cheap non-test check
- **WHEN** a formatting fix follows a green lint run
- **THEN** lint may be re-run, and no test is
