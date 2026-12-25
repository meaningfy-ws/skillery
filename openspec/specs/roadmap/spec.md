# roadmap Specification

## Purpose

How the roadmap is kept: one hand-edited file lists the EPICs, their groups and what each starts
after; each EPIC's position is read from its change folder, never typed; one command writes the
status page, and a test fails when the page is stale.
## Requirements
### Requirement: The roadmap is one hand-edited file with a schema
The repository SHALL keep its roadmap in `openspec/roadmap.yaml`: an optional `repository`, the
shared priority `groups`, optional `issues`, and initiatives, each with an id, a title, optional
`group`, `branch` and `notes`, and its EPICs; each EPIC with an id, `starts_after` (EPIC ids) and
optional `group`, `appetite` and `summary`. An EPIC whose proposal has no `# EPIC:` title SHALL have a
`summary`.

#### Scenario: An EPIC without any text
- **WHEN** a candidate has no `summary` and no change folder
- **THEN** the roadmap check reports the entry and the generator writes nothing

### Requirement: The roadmap file meets its schema and its graph holds
The file SHALL meet `openspec/schemas/roadmap-schema.yaml`, a JSON Schema written in YAML and
checked with `jsonschema` (X-11), which allows no other key, so no position, score, date or EPIC branch
can be typed. Ids SHALL be unique, every `starts_after` id SHALL name an EPIC of the file, and the graph
SHALL be acyclic (DEC-2, DEC-3, DEC-6; design D-1; `roadmap-dates` DEC-5, DEC-6).

#### Scenario: A typed position
- **WHEN** an EPIC entry carries `state: gated`
- **THEN** the roadmap check reports a schema error naming the entry and `make test` fails

#### Scenario: A cycle
- **WHEN** EPIC A starts after B and B starts after A
- **THEN** the roadmap check reports the cycle path `A → B → A`

#### Scenario: A typed branch
- **WHEN** an EPIC entry carries `branch: feature/x`
- **THEN** the roadmap check reports a schema error naming the entry

### Requirement: Each EPIC's position is derived from its change folder
`tools/roadmap/derive.py` SHALL derive each EPIC's position from its change folder, first match wins:
`archived <date>` (a folder `openspec/changes/archive/<date>-<id>/`), `delivered`, `delivering stage
<k> of <m>` (task boxes under the numbered sections of `tasks.md`), `gated <score>` (the last run
line of `evidence/clarity-gate.md`), `planned`, `shaped` (a `## No-gos` heading), `sliced`,
`candidate` (no folder).

#### Scenario: A gated PLAN
- **WHEN** a change's last gate run line reads `run 2, 2026-12-15, 9.3/10 …, pass` and no task box is checked
- **THEN** its position is `gated 9.3`

#### Scenario: A stage in delivery
- **WHEN** task 1.1 of a three-stage `tasks.md` is checked and 1.2 is not
- **THEN** its position is `delivering stage 1 of 3`

### Requirement: A task ticked at planning is not delivery
A gated EPIC with no `handover.md` has merged no stage: with some boxes ticked it SHALL stay
`gated <score>` (#748).

#### Scenario: A spike ticked at planning
- **WHEN** a gated EPIC has task 1.1 ticked, 1.2 unchecked and no hand-over note
- **THEN** its position is `gated <score>`, not `delivering`

### Requirement: The derivation in derive.py never guesses a score
It SHALL never guess a score: a gate log without a run line gives `planned`
with the note `gate log unread` (design D-3).

#### Scenario: A gate log without a run line
- **WHEN** a change's `evidence/clarity-gate.md` holds no run line
- **THEN** its position is `planned` with the note `gate log unread`

### Requirement: The appetite has one source
An EPIC SHALL take its appetite from its proposal when that states a size under `## Appetite`, as the first
word after any comment, bold or not, or else at the start of the first bold text, and a yaml `appetite` beside it SHALL be an error. Otherwise the yaml `appetite` SHALL be
used; with none, the page SHALL show no size (DEC-5; design D-4; `roadmap-dates` D-11).

#### Scenario: Appetite typed twice
- **WHEN** a proposal says `**MEDIUM.**` and its yaml entry has `appetite: SMALL`
- **THEN** the roadmap check reports an error whose fix is to remove the yaml appetite

#### Scenario: A size without bold
- **WHEN** a proposal's appetite starts with `LARGE` in backticks and the yaml has none
- **THEN** the page shows `LARGE` for the EPIC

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

### Requirement: A next command prints what may start
`python -m tools.roadmap next [--json] [--repo PATH]` SHALL print one line per startable item,
`<id> <stage> <task> <kind>`, `next` and `close` items before `ready` ones, each part in group order and then yaml order. It SHALL write
nothing and exit 0 (items or not), 1 on a source error, 2 on a bad call (DEC-5, D-3, INV-1).

#### Scenario: A ready EPIC
- **WHEN** `demo` is listed in an active group, gated, with `starts_after: []`
- **THEN** `next` prints `demo 1 1.1 ready`

### Requirement: The kinds ready and next have fixed meanings
`ready` SHALL mean the first unchecked task, from stage 1 on, of a
gated EPIC outside `deferred-epics` with every `starts_after` id archived, not merely delivered;
`next` SHALL mean a `delivering` EPIC whose `## Next` names an unchecked task.

#### Scenario: A waiting and a deferred EPIC
- **WHEN** `b` has `starts_after: [demo]` with `demo` delivered but not archived, and `c` is gated in `deferred-epics`
- **THEN** `next` prints no line for `b` or `c`

#### Scenario: A delivering EPIC
- **WHEN** the note of a delivering EPIC names `task 2.1`, unchecked
- **THEN** `next` prints `<id> 2 2.1 next`

#### Scenario: A gated EPIC started at planning
- **WHEN** a gated EPIC has task 1.1 ticked, 1.2 unchecked and no hand-over note
- **THEN** `next` prints `<id> 1 1.2 ready`

### Requirement: The next command prints the close of a delivered EPIC
`next` SHALL print `<id> close - close` for an EPIC whose position is `delivered` and that is not
archived, whatever its `## Next` says (D-3, #750).

#### Scenario: A delivered EPIC awaits its next step
- **WHEN** `demo` is `delivered` and its `## Next` reads "The archive follows"
- **THEN** `next` prints `demo close - close`

### Requirement: A built EPIC with an open box is closed
`next` SHALL print `<id> close - close` for a `delivering` EPIC whose `## Next` names no unchecked task
and starts with a step after the build (the acceptance, the docs stage, the spec sync, the archive or
the close), when each stage with an open box has a ticked one, is headed as the close or the acceptance,
or its open boxes name such a step (#765).

#### Scenario: A stage not built
- **WHEN** no box of stage 2 is ticked, 2.1 is build work, and `## Next` reads "Accept the stage 1 demo"
- **THEN** `next` prints no line for the EPIC

#### Scenario: A box left open for the archive
- **WHEN** `demo` is `delivering`, only task 2.5 "... and archive the change" is unchecked, and its `## Next` reads "Accept the EPIC"
- **THEN** `next` prints `demo close - close`

### Requirement: The next command has a JSON form
`next --json` SHALL print `{"startable": [...], "delivering": [ids]}`, where `delivering` lists every
EPIC whose position kind is `delivering` (D-3).

#### Scenario: JSON output
- **WHEN** `next --json` runs with one startable item and two delivering EPICs
- **THEN** the object holds one `startable` entry and both ids under `delivering`

### Requirement: The roadmap is one generated page, kept fresh
`make roadmap` SHALL write one page, `docs/development/roadmap.html`, from the file and the change
folders. Per initiative it SHALL show the notes as readable text and the EPICs under the shared priority
groups, each with its wave, position, appetite, `starts_after`, derived branch and text. It SHALL hold one
Mermaid dependency graph and one Mermaid Gantt over all initiatives, and the archive log.

#### Scenario: One page
- **WHEN** `make roadmap` runs in a repository without a roadmap page
- **THEN** it writes `docs/development/roadmap.html` and no `docs/development/roadmap.md`

#### Scenario: @manual The diagrams are drawn in a browser
- **WHEN** the owner opens `docs/development/roadmap.html` from a checkout in a browser with a network
- **THEN** the dependency graph and the Gantt are drawn as diagrams

### Requirement: The page derives each EPIC's branch, text and wave
The branch SHALL
be `feature/<id>` for an EPIC that is not archived, with a link to the repository's pull-request search
when the file names a `repository`; an archived EPIC SHALL show none. The text SHALL be the proposal's
`# EPIC:` title, and the yaml `summary` where there is none. Waves SHALL be derived.

#### Scenario: A derived branch
- **WHEN** the EPIC `x` has an open change folder
- **THEN** its row shows `feature/x` with a link to the pull requests whose head is `feature/x`

#### Scenario: The title of a shaped EPIC
- **WHEN** the proposal of `x` starts `# EPIC: One title` and the yaml summary says another text
- **THEN** the row shows `One title`

### Requirement: The page loads one pinned resource and is reproducible
The page SHALL load
one external resource, Mermaid at a pinned version checked by its integrity hash, and SHALL show the
Mermaid text when it does not load. The generator SHALL read no git, clock or network and SHALL give the
same bytes for the same tree; `make test` SHALL fail when the committed page differs from a fresh run
(DEC-4, DEC-8, DEC-10; design D-6, D-7; `roadmap-dates` DEC-4 to DEC-6, DEC-9, DEC-10).

#### Scenario: A stale page
- **WHEN** the last task of a stage is checked and `make roadmap` is not run
- **THEN** `make test` fails with the fix `make roadmap`

#### Scenario: The same page a day later
- **WHEN** `make roadmap` runs twice on the same commit, a day apart
- **THEN** both runs write the same bytes

### Requirement: The Gantt is sized by appetite and stages
Each EPIC of the file SHALL have one bar in its initiative's section of the Gantt. Its length SHALL be its
appetite units (TINY 1, SMALL 2, MEDIUM 3, LARGE 5, VERY LARGE 8, HUGE 13, none 1) plus its number of stages,
done ones included; every numbered section of `tasks.md` counts as a stage, a section 0 and a section
without tasks included. A bar SHALL start where the last of the EPICs in its `starts_after` ends, and at unit
1 without one.

#### Scenario: A planned EPIC and its dependent
- **WHEN** `a` is MEDIUM with three stages, and `b`, SMALL with two stages, starts after `a`
- **THEN** the bar of `a` fills units 1 to 6 and the bar of `b` units 7 to 10

#### Scenario: Two dependencies of unequal length
- **WHEN** `d` starts after `a`, MEDIUM with three stages, and `e`, LARGE with five
- **THEN** the bar of `d` starts at unit 11

#### Scenario: An EPIC without stages
- **WHEN** a candidate is LARGE and has no dependency
- **THEN** its bar fills units 1 to 5

#### Scenario: An EPIC without appetite or stages
- **WHEN** a candidate has no appetite and no dependency
- **THEN** its bar fills unit 1 only

#### Scenario: A section without tasks
- **WHEN** a SMALL EPIC's `tasks.md` has the sections 0, 1 and 2, and section 2 has no task yet
- **THEN** its bar is 5 units long

#### Scenario: A stage is finished
- **WHEN** the last task of a stage is ticked and the page is generated again
- **THEN** no bar changes its start or its length

### Requirement: The Gantt axis and labels show order and size
The axis SHALL show no date and SHALL number every unit up to 28 units, and every seventh unit
(1, 8, 15) on a longer chart. The bar of an EPIC in the group `deferred-epics` SHALL say that it is deferred.
The page SHALL say how long a bar is and that bars show order and size, not time (`roadmap-dates` DEC-4,
DEC-8, INV-4, INV-6).

#### Scenario: A deferred candidate
- **WHEN** a candidate is in the group `deferred-epics`
- **THEN** its bar reads `candidate, deferred`

