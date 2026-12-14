## ADDED Requirements

### Requirement: Every catalogue check cites a requirement and is proven both ways

Each check of the catalogue lint SHALL declare the requirement id it enforces and its level
(blocking or advisory), SHALL have one fixture that passes and one that fails, and SHALL report its
result in machine-readable form naming the file, the rule and the fix.

#### Scenario: A check reports full coverage that does not exist

- **WHEN** a skill has no trigger probe and the coverage check runs on the failing fixture
- **THEN** the check fails and names the skill, the requirement id and the missing probe

#### Scenario: A check ships without a failing fixture

- **WHEN** a new check is registered with only a passing fixture
- **THEN** the lint's own test suite fails
