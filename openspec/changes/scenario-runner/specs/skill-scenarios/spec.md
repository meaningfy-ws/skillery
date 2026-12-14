## ADDED Requirements

### Requirement: A skill change is compared with the previous version's baseline

A change to a methodology or to a practice that produces a deliverable SHALL run its affected mock
scenarios in fresh sessions with tracing on, and SHALL report score, decisions taken, sessions,
tokens and cost against the previous version's baseline; it SHALL NOT merge when a score drops or a
structural limit is broken, unless the change records that as an owner decision.

#### Scenario: A change raises cost without a decision

- **WHEN** a scenario's measured cost rises beyond the agreed margin over its baseline
- **THEN** the gate fails and names the scenario, the baseline and the measured figure

#### Scenario: No approval for the spend

- **WHEN** the runner is asked to start model runs without a dated approval of their estimate
- **THEN** it refuses and names the approval it needs
