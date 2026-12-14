## ADDED Requirements

### Requirement: The navigator offers a fresh session at a stage merge and a phase exit
The `navigator` mod SHALL read the events at which it offers a fresh session from the data key
`fresh_offer_at` of `skills/guardrails/assets/session-thresholds.json`. At those events (a stage
merge and a phase exit) the offer SHALL be `fresh`, with no token floor. `pr-merged` SHALL count
only when a change is open with an unticked task, so that the last stage's merge and any other
merge keep today's rule; `phase-left` SHALL count only when the working tree is clean, that is,
after a commit. One offer SHALL be made per boundary. This supersedes DD-44, under which a stage
merge was a compaction (DEC-2, D-3).

#### Scenario: A stage merges inside an open EPIC
- **WHEN** a stage's pull request merges while tasks of the EPIC remain unticked and the context stands at 40 000 tokens
- **THEN** the navigator offers a fresh session, not a compaction, and the offer does not wait for `fresh_offer_min_tokens`

#### Scenario: A non-stage merge
- **WHEN** a pull request merges and no change is open with an unticked task
- **THEN** the navigator offers nothing new, and today's rule applies

#### Scenario: A phase exit after a commit
- **WHEN** the session leaves a phase right after a commit, with a clean tree
- **THEN** the navigator offers a fresh session

#### Scenario: A phase exit with uncommitted work
- **WHEN** the session leaves a phase with uncommitted changes
- **THEN** the navigator offers nothing for that exit

#### Scenario: A merge then an archive in one turn
- **WHEN** one turn holds a stage merge and then a phase exit by archive
- **THEN** the navigator offers a fresh session once

#### Scenario: The events are data
- **WHEN** `fresh_offer_at` lists only `pr-merged`
- **THEN** a phase exit after a commit raises no fresh offer
