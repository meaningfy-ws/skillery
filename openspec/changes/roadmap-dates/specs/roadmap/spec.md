## MODIFIED Requirements

### Requirement: The roadmap is one hand-edited file with a schema
The repository SHALL keep its roadmap in `openspec/roadmap.yaml`: an optional `repository`, the
shared priority `groups`, optional `issues`, and initiatives, each with an id, a
title, optional `group` and `notes`, and its EPICs; each EPIC with an id, `starts_after` (EPIC ids)
and optional `group`, `appetite`, `target` (a `YYYY-MM-DD` date, quoted or not) and `summary`; an EPIC
with no proposal title SHALL have a `summary`. The file SHALL meet `openspec/schemas/roadmap-schema.yaml`, a JSON Schema written in YAML and checked
with `jsonschema` (X-11), which allows no other key, so no position, score, branch or actual date
can be typed; `target` is the one date the file may hold, typed by the owner (roadmap-dates DEC-2,
DEC-5, DEC-7). Ids SHALL be unique, every `starts_after` id SHALL name an EPIC of the file, and the
graph SHALL be acyclic (DEC-2, DEC-3, DEC-6; design D-1).

#### Scenario: A typed position
- **WHEN** an EPIC entry carries `state: gated`
- **THEN** the roadmap check reports a schema error naming the entry and `make test` fails

#### Scenario: A cycle
- **WHEN** EPIC A starts after B and B starts after A
- **THEN** the roadmap check reports the cycle path `A → B → A`

#### Scenario: A typed branch
- **WHEN** an EPIC entry carries `branch: feature/x`
- **THEN** the roadmap check reports a schema error naming the entry

#### Scenario: A typed actual date
- **WHEN** an EPIC entry carries `started: 2026-12-01`
- **THEN** the roadmap check reports a schema error; only `target` is allowed

### Requirement: The roadmap page is generated and kept fresh
`make roadmap` SHALL write `docs/development/roadmap.md` from the file and the change folders: per
initiative, a lane, a table of wave, EPIC, appetite, starts after, position, branch and summary,
grouped by the shared priority groups; one Mermaid dependency graph; one Mermaid Gantt view whose
sections are the lanes and whose bars carry the dates of the `roadmap-dates` capability. The branch
SHALL be derived, `feature/<id>` for an EPIC that is not archived and `—` otherwise, with a link to
the repository's pull-request search for that branch. The summary SHALL be the proposal's `# EPIC:`
title once a proposal exists, and the yaml `summary` otherwise. Waves SHALL be derived. The generator
SHALL read no git, clock or network and SHALL give the same bytes for the same tree; `make test`
SHALL fail when the committed page differs from a fresh run (DEC-4, DEC-8, DEC-10; roadmap-dates
DEC-4 to DEC-6; design D-6, D-7).

#### Scenario: A stale page
- **WHEN** the last task of a stage is checked and `make roadmap` is not run
- **THEN** `make test` fails with the fix `make roadmap`

#### Scenario: The same page a day later
- **WHEN** `make roadmap` runs twice on the same commit, a day apart
- **THEN** both runs write the same bytes

#### Scenario: A derived branch
- **WHEN** the EPIC `x` has an open change folder
- **THEN** its row shows `feature/x` with a link to the pull requests whose head is `feature/x`

#### Scenario: The title of a shaped EPIC
- **WHEN** the proposal of `x` starts `# EPIC: x — one title` and the yaml summary says another text
- **THEN** the row shows `x — one title`

#### Scenario: @manual The views render on GitHub
- **WHEN** the owner opens `docs/development/roadmap.md` on the pull request that delivers the dated Gantt
- **THEN** the dependency graph and the Gantt view render as diagrams, or the owner says which does
  not and the fallback of the PLAN is taken
