## MODIFIED Requirements

### Requirement: A hand-over's Open lists blockers only
A hand-over note's *Open* SHALL list only what blocks the next stage, or "none"; checks the owner
makes after the fact SHALL stay in `tasks.md` *Open todos* and not be listed under *Open*, because
an unattended start of the next stage reads *Open* (initiative-flow DEC-18).

#### Scenario: A check after the fact that does not block
- **WHEN** a stage ends with an owner's `@manual` feature run still to do and nothing else pending
- **THEN** *Open* reads "none" and the run stays an unticked item in `tasks.md` *Open todos*

#### Scenario: A question that blocks
- **WHEN** the next stage needs the owner's choice between two libraries
- **THEN** *Open* names the question with its options and recommendation, and the next stage does not start
