## MODIFIED Requirements

### Requirement: Each EPIC's position is derived from its change folder
`tools/roadmap/derive.py` SHALL derive each EPIC's position from its change folder, first match wins:
`archived <date>`, `delivered`, `deferred, stage <k> of <m>`, `waiting for <ids>, stage <k> of <m>`,
`delivering stage <k> of <m>`, `gated <score>`, `planned`, `shaped`, `sliced`, `candidate`. The
middle three apply when a task box is checked and not all are. It SHALL never guess a score: a gate
log without a run line gives `planned` with the note `gate log unread` (design D-3).

#### Scenario: A gated PLAN
- **WHEN** a change's last gate run line reads `run 2, 2026-12-15, 9.3/10 …, pass` and no task box is checked
- **THEN** its position is `gated 9.3`

#### Scenario: A stage in delivery
- **WHEN** task 1.1 of a three-stage `tasks.md` is checked and 1.2 is not
- **THEN** its position is `delivering stage 1 of 3`

#### Scenario: A deferred EPIC with a checked task
- **WHEN** an EPIC in the group `deferred-epics` has task 1.1 of a five-stage `tasks.md` checked and 1.2 not
- **THEN** its position is `deferred, stage 1 of 5`

#### Scenario: An EPIC behind an unarchived predecessor
- **WHEN** an EPIC that starts after `scenario-runner`, not yet archived, has task 3.1 of a five-stage `tasks.md` checked and 3.2 not
- **THEN** its position is `waiting for scenario-runner, stage 3 of 5`, naming each predecessor not archived

#### Scenario: The order of the reasons
- **WHEN** an EPIC is both in `deferred-epics` and behind an unarchived predecessor
- **THEN** its position reads `deferred`, and an archived EPIC reads `archived <date>` whatever its group

## ADDED Requirements

### Requirement: Only a delivering EPIC is shown as being built
The roadmap SHALL give a stage chip the state `build` and a Gantt bar the tag `active` only for an
EPIC whose position is `delivering`, never by a prefix of the position's text.

#### Scenario: A deferred EPIC builds nothing
- **WHEN** an EPIC reads `deferred, stage 1 of 5`
- **THEN** no stage chip is `build` and its Gantt bar is not `active`
