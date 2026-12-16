## ADDED Requirements

### Requirement: A success measure names its limits
Before hand-over, `epic-planning` SHALL ask whether each success measure of an EPIC names its inputs, its
baseline and what must not be used to reach it. Only the developer SHALL amend a measure after shaping.
An EPIC without a numeric measure needs no such entry.

#### Scenario: A measure without a baseline
- **WHEN** an EPIC says "the importer handles 95% of files" and names neither the files nor today's share
- **THEN** the planner asks the developer for both before it hands over
