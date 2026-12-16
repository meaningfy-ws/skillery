## ADDED Requirements

### Requirement: A next command prints what may start
`python -m tools.roadmap next [--json] [--repo PATH]` SHALL print one line per startable item,
`<id> <stage> <task> <kind>`, in group order and then yaml order. `ready` SHALL mean stage 1 of a
gated EPIC outside `deferred-epics` with every `starts_after` id archived, not merely delivered;
`next` SHALL mean a `delivering` EPIC whose `## Next` names an unchecked task. It SHALL write
nothing and exit 0 (items or not), 1 on a source error, 2 on a bad call (DEC-5, D-3, INV-1).

#### Scenario: A waiting and a deferred EPIC
- **WHEN** `b` has `starts_after: [demo]` with `demo` delivered but not archived, and `c` is gated in `deferred-epics`
- **THEN** `next` prints no line for `b` or `c`

#### Scenario: A ready EPIC
- **WHEN** `demo` is listed in an active group, gated, with `starts_after: []`
- **THEN** `next` prints `demo 1 1.1 ready`

#### Scenario: A delivering EPIC
- **WHEN** the note of a delivering EPIC names `task 2.1`, unchecked
- **THEN** `next` prints `<id> 2 2.1 next`

### Requirement: The next command prints the close of a delivered EPIC
`next` SHALL print `<id> close - close` for an EPIC whose position is `delivered` and whose `## Next`
starts with `Accept` (D-3).

#### Scenario: A delivered EPIC awaits acceptance
- **WHEN** `demo` is `delivered` and its `## Next` starts with `Accept`
- **THEN** `next` prints `demo close - close`

### Requirement: The next command has a JSON form
`next --json` SHALL print `{"startable": [...], "delivering": [ids]}`, where `delivering` lists every
EPIC whose position kind is `delivering` (D-3).

#### Scenario: JSON output
- **WHEN** `next --json` runs with one startable item and two delivering EPICs
- **THEN** the object holds one `startable` entry and both ids under `delivering`
