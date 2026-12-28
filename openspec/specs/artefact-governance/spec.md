# artefact-governance Specification

## Purpose
A project's architecture artefacts are listed in one registry, with who writes each, what derives it and which check guards it; the model's derived files are kept current, the architecture page has a checked read-back, and the scaffolded CI runs the enforced checks.
## Requirements
### Requirement: One registry of a project's architecture artefacts
The scaffold SHALL write `architecture/modules/architecture/examples/artefacts.csv`, one row per
artefact: its path, its owner skill and the ids of the tier rows that check it, or the reason there is
none; for a source, the workflow phase in which a person acts and how a person's reading is recorded; for
a derived artefact, the rows it is made from and the Makefile target that makes it. The registry SHALL
NOT hold a tier level, the name or role of a confirmer, or a field of a record.

#### Scenario: A source and a derived artefact
- **WHEN** the registry is read
- **THEN** `drivers` has a phase, a way of reading back and no command, and `model-files` is derived from
  `model` by `generate-models`

### Requirement: The registry is proved both ways
The catalogue's tests SHALL fail, with one line naming the row or file, when a row cites a tier row,
phase, command, owner or row that does not exist, or a source's path that no scaffold or sample project
holds; and when a table of the records schema has no registry row, or a `make` row of the tier registry is
neither cited nor listed as no artefact check.

#### Scenario: A stale row
- **WHEN** the row `drivers` cites the check `record`, which `tiers.tsv` does not hold
- **THEN** the lint names `drivers`, `checks` and `record`

#### Scenario: A new table without a row
- **WHEN** a table is added to the record check and no registry row names its file
- **THEN** the lint names that table

#### Scenario: A check loses its last citation
- **WHEN** `model` is removed from the `checks` of every row
- **THEN** the lint names `model`

### Requirement: The overview is generated
`make artefact-overview` SHALL write the catalogue's overview page from the registry, with each tier
level resolved from its own file and, for each source, the person who confirms it; it SHALL NOT name an
agent's role as the one who confirms. On a registry problem it SHALL write nothing and exit 1. A
scaffolded project SHALL include the registry in a page of its docs site and SHALL hold no typed row there.

#### Scenario: The page is typed into
- **WHEN** a cell of the published overview is edited by hand
- **THEN** the freshness test fails

#### Scenario: Who confirms the use cases
- **WHEN** the overview is read for `use-cases`, whose workflow phase has an agent as its opponent
- **THEN** it names the person in the record's `read_by`, not the agent

#### Scenario: A project's page
- **WHEN** a scaffolded project's artefacts page is read
- **THEN** it includes `example$artefacts.csv`, and the site's navigation links it

### Requirement: The model's derived files are generated and checked
`make generate-models` SHALL write the Pydantic, JSON Schema, OWL and SHACL files of the model, and the
output of the generators a project adds, to `generated/` in the model's folder, and SHALL leave the
earlier files when a generator fails. `make check-models` SHALL fail when a file there differs from what
these generators give, is missing or is extra, or when the schema is gone, and SHALL pass when there is no
`generated/` folder.

#### Scenario: The model is edited and not regenerated
- **WHEN** a class is added to the schema and `make check-models` runs
- **THEN** it names each file that differs, says to run `make generate-models` and fails

#### Scenario: A generated file is edited by hand
- **WHEN** a line is added to `generated/model.py`
- **THEN** `make check-models` names that file and fails

#### Scenario: A project's own generator
- **WHEN** a project adds a generator of `neo4j/constraints.cypher` and runs `make generate-models`
- **THEN** the file is in `generated/`, `make check-models` passes, and it fails once that file is edited

### Requirement: The architecture page has a checked read-back
A project SHALL keep one read-back record of its architecture page, outside `architecture/`: the reader,
the date and the state of each record table the page was read against. `make check-records` SHALL fail
when a planned or present record exists and the page or the record is missing, the record is malformed,
names a reader who is not on `architecture/readers.txt`, or holds another state than the current one. The
failure SHALL name the tables that differ and ask for a person.

#### Scenario: A record changes after the reading
- **WHEN** Ana's reading is recorded and the title of DR-1, a present driver, is then edited
- **THEN** `make check-records` names `drivers.csv`, says that a person must read the page again, and fails

#### Scenario: The page is deleted
- **WHEN** DR-1 is present and the architecture page is deleted
- **THEN** `make check-records` says that the page is missing, and fails

#### Scenario: Only drafts
- **WHEN** a fresh scaffold holds draft rows and no read-back record
- **THEN** the check is silent

### Requirement: What leaves the read-back state unchanged
A draft row, the order of rows, an empty column and the change of a planned row to present SHALL NOT change the state.
The check SHALL NOT judge the page's prose.

#### Scenario: A planned record becomes present
- **WHEN** the page was read with DR-1 planned and its change is archived
- **THEN** the reading still holds

### Requirement: A person records the reading
`make page-read READER="<name>"` SHALL write that record with the current date and states and change no
other file; it SHALL refuse a name that is not on `architecture/readers.txt`.

#### Scenario: An agent's name
- **WHEN** `make page-read READER="epic-planner"` runs and the list does not hold that name
- **THEN** it prints one line, exits with a failure and writes nothing

### Requirement: The scaffolded CI runs the enforced architecture checks
The CI workflow scaffolded with `--public` SHALL have a job of its own that, on each pull request to the default branch, runs every check that
the project's `CHECKS` holds and a registry row cites, and no other, against the pull request's target
branch. It SHALL fail when the list cannot be made. The workflow SHALL name none of these checks itself.
Without `--public` the workflow SHALL hold no such job, because a private repository runs no tests or
heavy jobs on CI.

#### Scenario: A private repository
- **WHEN** a product or library project is scaffolded without `--public`
- **THEN** its CI workflow holds the job `lint` and no other

#### Scenario: A broken record
- **WHEN** a pull request of a Standard project holds a driver row with the id `DR-x`
- **THEN** the job fails and its log names `drivers.csv` and `DR-x`

#### Scenario: The Script tier
- **WHEN** the job runs in a project whose `CHECKS` holds no check the registry cites
- **THEN** it prints that there is none and passes

### Requirement: A decision has one status
`architecture` SHALL use draft, planned and present for a decision's status and SHALL say once how the
words proposed and accepted map to them; an ADR page SHALL carry no status of its own. A superseded
decision SHALL keep its row and be named by its successor's `supersedes`.

#### Scenario: The skill is searched for the old words
- **WHEN** `architecture` and its index page reference are searched, in any case, for accepted and
  proposed as a status
- **THEN** none is found outside the one passage that maps them, in the reference

