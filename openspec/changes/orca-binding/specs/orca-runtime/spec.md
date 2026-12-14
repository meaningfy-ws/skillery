## ADDED Requirements

### Requirement: A merged stage starts the next session from the repository

When a stage's PR merges and its committed hand-over note names a next stage, the runtime SHALL
start a fresh coordinator session from that note; when it names none, the runtime SHALL start
nothing; no session SHALL stay alive only to wait for this event.

#### Scenario: A stage merges with a next stage named

- **WHEN** the PR of stage 2 merges and `handover.md` names stage 3
- **THEN** a fresh coordinator starts with the goal "stage 3 merged" and reads only the note and the
  stage's tasks

#### Scenario: The last stage merges

- **WHEN** the PR merges and `handover.md` names no next stage
- **THEN** no session is started
