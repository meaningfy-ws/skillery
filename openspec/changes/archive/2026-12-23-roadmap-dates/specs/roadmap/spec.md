## MODIFIED Requirements

### Requirement: The roadmap is one hand-edited file with a schema
The repository SHALL keep its roadmap in `openspec/roadmap.yaml`: an optional `repository`, the
shared priority `groups`, optional `issues`, and initiatives, each with an id, a title, optional
`group`, `branch` and `notes`, and its EPICs; each EPIC with an id, `starts_after` (EPIC ids) and
optional `group`, `appetite` and `summary`. An EPIC whose proposal has no `# EPIC:` title SHALL have a
`summary`. The file SHALL meet `openspec/schemas/roadmap-schema.yaml`, a JSON Schema written in YAML and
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

#### Scenario: An EPIC without any text
- **WHEN** a candidate has no `summary` and no change folder
- **THEN** the roadmap check reports the entry and the generator writes nothing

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

## REMOVED Requirements

### Requirement: The roadmap page is generated and kept fresh
**Reason**: the Markdown page and its two scenarios about a Gantt on GitHub are gone (`roadmap-dates` DEC-9).
**Migration**: replaced by "The roadmap is one generated page, kept fresh".

## ADDED Requirements

### Requirement: The roadmap is one generated page, kept fresh
`make roadmap` SHALL write one page, `docs/development/roadmap.html`, from the file and the change
folders. Per initiative it SHALL show the notes as readable text and the EPICs under the shared priority
groups, each with its wave, position, appetite, `starts_after`, derived branch and text. It SHALL hold one
Mermaid dependency graph and one Mermaid Gantt over all initiatives, and the archive log. The branch SHALL
be `feature/<id>` for an EPIC that is not archived, with a link to the repository's pull-request search
when the file names a `repository`; an archived EPIC SHALL show none. The text SHALL be the proposal's
`# EPIC:` title, and the yaml `summary` where there is none. Waves SHALL be derived. The page SHALL load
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

#### Scenario: One page
- **WHEN** `make roadmap` runs in a repository without a roadmap page
- **THEN** it writes `docs/development/roadmap.html` and no `docs/development/roadmap.md`

#### Scenario: A derived branch
- **WHEN** the EPIC `x` has an open change folder
- **THEN** its row shows `feature/x` with a link to the pull requests whose head is `feature/x`

#### Scenario: The title of a shaped EPIC
- **WHEN** the proposal of `x` starts `# EPIC: One title` and the yaml summary says another text
- **THEN** the row shows `One title`

#### Scenario: @manual The diagrams are drawn in a browser
- **WHEN** the owner opens `docs/development/roadmap.html` from a checkout in a browser with a network
- **THEN** the dependency graph and the Gantt are drawn as diagrams

### Requirement: The Gantt is sized by appetite and stages
Each EPIC of the file SHALL have one bar in its initiative's section of the Gantt. Its length SHALL be its
appetite units (TINY 1, SMALL 2, MEDIUM 3, LARGE 5, VERY LARGE 8, HUGE 13, none 1) plus its number of stages,
done ones included; every numbered section of `tasks.md` counts as a stage, a section 0 and a section
without tasks included. A bar SHALL start where the last of the EPICs in its `starts_after` ends, and at unit
1 without one. The axis SHALL show no date and SHALL number every unit up to 28 units, and every seventh unit
(1, 8, 15) on a longer chart. The bar of an EPIC in the group `deferred-epics` SHALL say that it is deferred.
The page SHALL say how long a bar is and that bars show order and size, not time (`roadmap-dates` DEC-4,
DEC-8, INV-4, INV-6).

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

#### Scenario: A deferred candidate
- **WHEN** a candidate is in the group `deferred-epics`
- **THEN** its bar reads `candidate, deferred`

#### Scenario: A stage is finished
- **WHEN** the last task of a stage is ticked and the page is generated again
- **THEN** no bar changes its start or its length
