## ADDED Requirements

### Requirement: Every workflow phase states its iteration contract

Every phase of a workflow file SHALL state its goal, what it loads, its done condition, its
proponent, its opponent, the model expected to run it and its next trigger, and the file SHALL
validate against the one workflow schema defined in core.

#### Scenario: A phase without an opponent

- **WHEN** the lint runs on a workflow file in which one phase names no opponent
- **THEN** the lint fails, naming the file, the phase and the requirement

#### Scenario: A session reaches the phase's done condition

- **WHEN** the phase's done condition is met and the hand-over note is committed
- **THEN** navigator offers the next session with the goal and trigger the phase's `next` states
