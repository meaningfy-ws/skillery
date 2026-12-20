# roadmap Specification

## Purpose

How the roadmap is kept: one hand-edited file lists the EPICs, their groups and what each starts
after; each EPIC's position is read from its change folder, never typed; one command writes the
status page, and a test fails when the page is stale.

## Requirements

### Requirement: The roadmap is one hand-edited file with a schema
The repository SHALL keep its roadmap in `openspec/roadmap.yaml`: initiatives, each with an id, a
title, optional `branch` and `notes`, and its EPICs; each EPIC with an id, a one-line `summary`,
`starts_after` (EPIC ids) and optional `appetite` and `branch`. The file SHALL meet
`openspec/schemas/roadmap-schema.yaml`, a JSON Schema written in YAML and checked with
`jsonschema` (X-11), which allows no other key, so no position, score or date can be typed. Ids SHALL
be unique, every `starts_after` id SHALL name an EPIC of the file, and the graph SHALL be acyclic
(DEC-2, DEC-3, DEC-6; design D-1).

#### Scenario: A typed position
- **WHEN** an EPIC entry carries `state: gated`
- **THEN** the roadmap check reports a schema error naming the entry and `make test` fails

#### Scenario: A cycle
- **WHEN** EPIC A starts after B and B starts after A
- **THEN** the roadmap check reports the cycle path `A → B → A`

### Requirement: Each EPIC's position is derived from its change folder
`tools/roadmap/derive.py` SHALL derive each EPIC's position from its change folder, first match wins:
`archived <date>` (a folder `openspec/changes/archive/<date>-<id>/`), `delivered`, `delivering stage
<k> of <m>` (task boxes under the numbered sections of `tasks.md`), `gated <score>` (the last run
line of `evidence/clarity-gate.md`), `planned`, `shaped` (a `## No-gos` heading), `sliced`,
`candidate` (no folder). It SHALL never guess a score: a gate log without a run line gives `planned`
with the note `gate log unread` (design D-3).

#### Scenario: A gated PLAN
- **WHEN** a change's last gate run line reads `run 2, 2026-12-15, 9.3/10 …, pass` and no task box is checked
- **THEN** its position is `gated 9.3`

#### Scenario: A stage in delivery
- **WHEN** task 1.1 of a three-stage `tasks.md` is checked and 1.2 is not
- **THEN** its position is `delivering stage 1 of 3`

### Requirement: The appetite has one source
An EPIC whose proposal states a size under `## Appetite` SHALL take its appetite from the proposal,
and a yaml `appetite` beside it SHALL be an error. Otherwise the yaml `appetite` SHALL be used; with
none, the page SHALL show `—` (DEC-5; design D-4).

#### Scenario: Appetite typed twice
- **WHEN** a proposal says `**MEDIUM.**` and its yaml entry has `appetite: SMALL`
- **THEN** the roadmap check reports an error whose fix is to remove the yaml appetite

### Requirement: The proposal's Starts-after line agrees with the roadmap
`openspec/roadmap.yaml` SHALL be the order of record. Where a proposal has a `**Starts after:**`
line, the backticked ids followed by `archived` SHALL equal the entry's `starts_after`; a proposal
without the line SHALL not be checked (DEC-2; design D-5).

#### Scenario: A mismatch
- **WHEN** a proposal starts after `lint-contract` and its entry starts after `economy-rules`
- **THEN** the roadmap check reports both sets, naming the proposal

### Requirement: Every open change is on the roadmap
Every folder `openspec/changes/<id>/` holding a `proposal.md` SHALL have exactly one entry; a folder
without `proposal.md` SHALL not count (design D-2).

#### Scenario: A new change without an entry
- **WHEN** a planner creates `openspec/changes/new-epic/proposal.md` and adds no entry
- **THEN** the roadmap check reports the folder with the fix "add an entry to openspec/roadmap.yaml"

### Requirement: The roadmap page is generated and kept fresh
`make roadmap` SHALL write `docs/development/roadmap.md` from the file and the change folders: per
initiative a table of wave, EPIC, appetite, starts after, position, branch and summary; one Mermaid
dependency graph; one Mermaid Gantt-style view whose bars are relative appetite units ordered by
dependency, with no date. Waves SHALL be derived. The generator SHALL read no git, clock or network
and SHALL give the same bytes for the same tree; `make test` SHALL fail when the committed page
differs from a fresh run (DEC-4, DEC-5, DEC-8, DEC-10; design D-6, D-7).

#### Scenario: A stale page
- **WHEN** the last task of a stage is checked and `make roadmap` is not run
- **THEN** `make test` fails with the fix `make roadmap`

#### Scenario: No invented dates
- **WHEN** the page is generated
- **THEN** the Gantt view shows units, not dates, and states that bars show order and relative appetite, not time

#### Scenario: @manual The views render on GitHub
- **WHEN** the owner opens `docs/development/roadmap.md` on the stage 2 pull request
- **THEN** the dependency graph and the Gantt-style view render as diagrams, or the owner says which does not and the RISK-1 fallback is taken

### Requirement: A next command prints what may start
`python -m tools.roadmap next [--json] [--repo PATH]` SHALL print one line per startable item,
`<id> <stage> <task> <kind>`, in group order and then yaml order. `ready` SHALL mean stage 1 of a
gated EPIC outside `deferred-epics` with every `starts_after` id archived, not merely delivered;
`next` SHALL mean a `delivering` EPIC whose `## Next` names an unchecked task, or, for a gated one
with no hand-over yet (a task ticked at planning, such as a spike), its first unchecked task. It SHALL write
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

#### Scenario: A gated EPIC started at planning
- **WHEN** a gated EPIC has task 1.1 ticked, 1.2 unchecked and no hand-over note
- **THEN** `next` prints `<id> 1 1.2 next`

### Requirement: The next command prints the close of a delivered EPIC
`next` SHALL print `<id> close - close` for an EPIC whose position is `delivered` and that is not
archived, whatever its `## Next` says (D-3, #750).

#### Scenario: A delivered EPIC awaits its next step
- **WHEN** `demo` is `delivered` and its `## Next` reads "The archive follows"
- **THEN** `next` prints `demo close - close`

### Requirement: The next command has a JSON form
`next --json` SHALL print `{"startable": [...], "delivering": [ids]}`, where `delivering` lists every
EPIC whose position kind is `delivering` (D-3).

#### Scenario: JSON output
- **WHEN** `next --json` runs with one startable item and two delivering EPICs
- **THEN** the object holds one `startable` entry and both ids under `delivering`
