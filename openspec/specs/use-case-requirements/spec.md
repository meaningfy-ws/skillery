# use-case-requirements Specification

## Purpose
Required behaviour is written once, as use cases in the architecture folder; the OpenSpec specs are the
generated copy that OpenSpec reads, and the catalogue names each use case.

## Requirements

### Requirement: A use case is written once, in the architecture folder
The `architecture` skill SHALL define the use case file as `architecture/use-cases/<white-name-kebab>/spec.md` in the OpenSpec compact form: one folder per White use case, a `## Purpose` for context, and one `### Requirement:` per use case whose first line is its guarantee as a SHALL statement, followed by `#### Scenario:` blocks.

#### Scenario: The use case file validates on the pin
- **GIVEN** the fixture project's use case file, and the White template with the Blue block appended
- **WHEN** each is projected and the pinned OpenSpec runs `validate --specs --strict`
- **THEN** each passes

#### Scenario: A requirement body stays within OpenSpec's length limit
- **WHEN** a template's requirement text before its first scenario is measured
- **THEN** it holds at most 500 characters and no `####` heading other than a scenario

### Requirement: OpenSpec reads the use cases through openspec/specs
In a project scaffolded with an `openspec/` folder, `make specs-project` SHALL write each use case file to `openspec/specs/<white-name-kebab>/spec.md`, its text unchanged under one marker line, and `make check-specs`, enforced at the Standard and Critical tiers and in a documentation-only project, SHALL fail when a copy is not the projection of its use case.

#### Scenario: The scaffold can project a use case
- **GIVEN** a project scaffolded at Standard, or as documentation only, with a use case file added under `architecture/use-cases/`
- **WHEN** `make specs-project` runs
- **THEN** `openspec/specs/` holds its copy, and `make check-specs` passes

#### Scenario: A hand-edited copy is reported
- **GIVEN** a fresh projection
- **WHEN** a file in `openspec/specs/` that is a copy is edited, removed, or left behind by a changed use case
- **THEN** `make check-specs` names the file and the command to run, and exits 1

### Requirement: The projection never loses text
No command SHALL overwrite or remove a copy that holds text that neither the use case nor the marker digest accounts for, except that `make specs-absorb` first writes such text of an archived change into the use case. Both writing commands SHALL write nothing for a use case whose file and copy both changed since the copy was generated, and SHALL leave a spec that no `use-cases.csv` row names as it is.

#### Scenario: Both sides changed
- **GIVEN** a use case file and its copy, each edited since the copy was generated
- **WHEN** either command runs
- **THEN** neither file changes, the command names the conflict and exits 1

#### Scenario: A merged change is not projected away
- **GIVEN** a copy into which an archive merged a change, not yet absorbed
- **WHEN** `make specs-project` runs
- **THEN** the copy keeps the change, and the command says to run `make specs-absorb` and exits 1

#### Scenario: A hand-written spec stays
- **GIVEN** `openspec/specs/legacy-billing/spec.md`, written by hand, that no row names, with or without `UC-` ids in its headers
- **WHEN** `make specs-project` or `make check-specs` runs, or a change that does not touch it is absorbed
- **THEN** the file is unchanged, and its presence alone fails nothing

### Requirement: A use case is a spec with a row
Each use case id, White and Blue, SHALL have a row in `use-cases.csv` whose `file` names the `spec.md` holding its requirement; a spec that no row names SHALL NOT be treated as a use case, whatever its headers say.

#### Scenario: Every use case of the fixture project has its row
- **GIVEN** the fixture project `tests/fixtures/sample-project/`, before an archive, and after each archive once its rows are updated
- **WHEN** its `use-cases.csv` and its use case files are read
- **THEN** every requirement's use case id has a row naming its `spec.md`, and every present row's file holds that id's requirement

#### Scenario: An archived use case has no row
- **GIVEN** an archived change that created a spec with a `UC-` id in a header, and no row naming it
- **WHEN** `make specs-absorb CHANGE=<id>` runs
- **THEN** it names the spec and the missing row, writes no use case, and exits 1

### Requirement: Every scenario carries a stable identifier
Each use case scenario SHALL be named `<UC id>.<key> <name>`, where the key is `MS`, `A<n>` or `E<step><letter>` and the use case id equals the one leading its requirement header; an identifier SHALL NOT be reused.

#### Scenario: Identifiers are unique and match their use case
- **GIVEN** the fixture project's use case files after each archive
- **WHEN** every scenario name is read
- **THEN** each starts with an identifier of the form, prefixed by its requirement's use case id, and none appears twice

#### Scenario: An inserted step does not renumber
- **WHEN** a step is inserted between steps 2 and 3 of a use case with an extension `E3a`
- **THEN** the new step takes the next unused number and `E3a` keeps its identifier

### Requirement: The archive merges a change into the use case file
A change's spec delta against a use case SHALL end, after the pinned `openspec archive` and `make specs-absorb CHANGE=<id>`, in its file under `architecture/use-cases/`. The absorb SHALL refuse a change that is not archived, SHALL touch only the specs that change names, and SHALL print each scenario identifier a use case loses.

#### Scenario: An added extension reaches the use case file
- **GIVEN** a change whose delta modifies `UC-W1` to add `UC-W1.E1a` and adds `UC-B1.2`
- **WHEN** the change is archived with the pinned OpenSpec and absorbed
- **THEN** `architecture/use-cases/process-request/spec.md` holds `UC-W1.E1a` and `UC-B1.2`, and the copies are fresh

#### Scenario: A new use case reaches the use case folder
- **GIVEN** a change whose delta adds `UC-W2` in a new capability, and its planned row
- **WHEN** the change is archived and absorbed, and its title and Purpose are written
- **THEN** the capability's folder under `architecture/use-cases/` holds `UC-W2` in the form of a use case file

#### Scenario: An aborted archive is not taken for a merge
- **GIVEN** a change whose archive OpenSpec aborts with exit 0, so that the change is still open
- **WHEN** `make specs-absorb CHANGE=<id>` runs
- **THEN** it says that the change is not archived, writes nothing and exits 1

#### Scenario: A scenario dropped by a stale delta is named
- **GIVEN** an archived change whose MODIFIED block lacks `UC-W1.E1a`, which the use case holds
- **WHEN** the change is absorbed
- **THEN** the output names `UC-W1.E1a` as removed

### Requirement: The requirements page does not repeat the use cases
The scaffold's `requirements/index.adoc` SHALL hold no functional requirements table and no use case skeleton, and SHALL point to the use cases in `architecture/use-cases/`; no scaffolded page SHALL cite the removed `UC-1`.

#### Scenario: The scaffolded page has one pointer
- **WHEN** the requirements page template is read
- **THEN** it has no `FR-` row and no use case flow, keeps the non-functional table, and names `architecture/use-cases/` and `use-cases.csv`

#### Scenario: The architecture index page cites a use case id
- **WHEN** the scaffolded architecture index page template is read
- **THEN** its Services row cites an id of the form `UC-W<n>`, and `UC-1` appears in no scaffold template

### Requirement: The scaffold names the use cases as the truth
No scaffold template SHALL call `openspec/specs/` alone the durable truth or let it win over a use case; where a template names the truth, it SHALL name the use cases in `architecture/use-cases/`, and `openspec/specs/` for a spec that no `use-cases.csv` row names.

#### Scenario: An agent reads which text wins
- **WHEN** the templates of `AGENTS.md`, `MEMORY.md`, `openspec/config.yaml`, `openspec/changes/README.md` and `openspec/specs/README.md` are read
- **THEN** each names `architecture/use-cases/` as the truth for use cases, and none says that `openspec/specs/` wins over them

### Requirement: Stewardship names the use cases among the specs
`spec-stewardship` SHALL state that a project's use cases live in `architecture/use-cases/` and `openspec/specs/` holds their projection, that a spec a `use-cases.csv` row names is a use case, that a change adding a use case adds its planned row, how an archive starts, is confirmed and absorbed, that `make records-flip CHANGE=<id>` makes the change's planned rows present, what it leaves to write by hand, and how a use case file is retired.

#### Scenario: The skill states the row rule and the archive steps
- **WHEN** `spec-stewardship` is read
- **THEN** it names `architecture/use-cases/`, `use-cases.csv` as what makes a spec a use case, and the planned row a change adds with a use case
- **AND** before an archive `make check-specs`, and after it `make specs-absorb CHANGE=<id>`, which refuses a change that was not archived, and the reading of each `removed` line
- **AND** by hand: the placeholder title and Purpose, a Blue use case moved to its White one's file, the row of a removed use case removed
- **AND** `make records-flip CHANGE=<id>`, which makes planned rows present, before `make specs-project`
- **AND** that a whole use case file is retired by deleting its folder and rows, then `make specs-project`

### Requirement: Gherkin scenarios cite the scenario identifier
`bdd-gherkin` SHALL require each feature scenario projected from a use case to carry the use case scenario's identifier as a tag, or, in a project whose test configuration does not accept such a tag, at the start of the scenario's name. The scaffold's test configuration SHALL accept the tag under strict markers.

#### Scenario: A projected scenario is tagged
- **WHEN** a feature scenario is written from extension `UC-W1.E2a`
- **THEN** its tag is `@UC-W1.E2a`

#### Scenario: The tag needs no registered marker
- **GIVEN** the scaffold's `tests/conftest.py`
- **WHEN** pytest-bdd applies the tag `UC-W1.E2a`, and then the tag `manual`
- **THEN** the first is handled as a citation, and the second still becomes a marker
