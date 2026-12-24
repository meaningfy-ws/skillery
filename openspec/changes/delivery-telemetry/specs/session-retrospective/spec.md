## ADDED Requirements

### Requirement: The EPIC report shows where time went and how each stage ended

`session-retrospective` SHALL report an EPIC from the shared trace server and the records in git:
per stage and role its model time, tool time, waiting time and other idle time, with each stage's
outcome. It SHALL show what it could not attribute as a line of its own.

#### Scenario: A turn cannot be attributed

- **WHEN** a turn in the window names no EPIC by branch, mark line or brief
- **THEN** the report counts its time as unattributed and keeps it in the totals
