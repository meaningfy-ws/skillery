# architecture-records Specification

## Purpose

A scaffolded project keeps its architecture records in one source folder, as prose pages and
typed tables, so a person reads them and a check validates them and renders them as RDF.

## Requirements

### Requirement: One source folder for architecture records
A scaffolded project SHALL keep its architecture records in `architecture/` at the repository
root, a second Antora start path of the docs component, with prose records in
`architecture/modules/architecture/pages/` (ADRs under `pages/decisions/`), tables in
`architecture/modules/architecture/examples/` and the readers list in `architecture/readers.txt`.
The same folder SHALL be the home of the use cases, `architecture/use-cases/`, and of the model,
`architecture/model/` (`openspec/changes/architecture-records/proposal.md#key-decisions`, DEC-1).

#### Scenario: A Standard-tier scaffold has the source folder
- **WHEN** `scaffold.sh` scaffolds a product at the Standard tier
- **THEN** `architecture/antora.yml`, `architecture/modules/architecture/pages/index.adoc`,
  `pages/decisions/adr-0001-record-architecture-decisions.adoc`, `examples/drivers.csv` and
  `examples/decisions.csv` exist, and no architecture or ADR page exists under `docs/modules/ROOT/pages/`

#### Scenario: The site reads the source folder as a second start path
- **WHEN** the scaffolded playbooks are read
- **THEN** both list `start_paths: [docs, architecture]`, and the docs workflow's path filter lists
  `architecture/**`

### Requirement: Where the folder renders
The scaffold SHALL write `architecture/` at the Standard and Critical tiers with or without docs,
and at the Script tier only with docs, and SHALL NOT write `docs/modules/ROOT/pages/architecture/`
or `docs/modules/ROOT/pages/adr/`.

#### Scenario: A Standard scaffold without docs has the source folder
- **WHEN** `scaffold.sh` runs at the Standard tier with `--no-docs`
- **THEN** `architecture/modules/architecture/examples/drivers.csv` exists

#### Scenario: A Script scaffold without docs has no source folder
- **WHEN** `scaffold.sh` runs at the Script tier with `--no-docs`
- **THEN** no `architecture/` folder exists, and `check_records.py` prints nothing and exits 0

### Requirement: Records are instances of the schema, kept as one table per kind
Each record SHALL be an instance of a class of the record schema, kept as one row of its kind's CSV
table (DEC-2): `drivers.csv`, `use-cases.csv`, `contracts.csv`, `components.csv`, `decisions.csv`,
`risks.csv` or `rules.csv`. An ADR file SHALL hold prose only, its typed fields being its row in
`decisions.csv`. A use case's row SHALL name its file by `file`, relative to the repository root
and under `architecture/use-cases/`.

#### Scenario: The index page shows the tables as written
- **WHEN** the scaffolded `index.adoc` is read
- **THEN** its drivers and decisions sections are AsciiDoc CSV tables that include
  `example$drivers.csv` and `example$decisions.csv`, with no row typed into the page

#### Scenario: A use case row points outside the use cases folder
- **WHEN** a `use-cases.csv` row's `file` is `docs/use-cases/x.md`
- **THEN** the check prints one line naming that use case and `file`, and exits 1

### Requirement: Ids and relations
A record's id SHALL match its kind's pattern (DEC-3): `DR-<n>`, `UC-W<n>` or `UC-B<n>.<m>`,
`CT-<n>`, `C-<n>`, `ADR-<nnnn>`, `RK-<n>`, `XC-<n>`. A relation SHALL be a multivalued slot whose
range is its target class, kept as one cell of space-separated ids: `shapes` (driver to decision),
`depends_on` (component to component), `supersedes` (decision to decision), `refines` (Blue use
case to White use case; only a Blue row carries it). Per id there SHALL be at most one present row and at most one row that is
not present; a reference SHALL resolve when any row of its target class carries the id (DEC-14).

#### Scenario: A relation names the wrong kind
- **WHEN** DR-2's `shapes` cell holds `C-1`
- **THEN** the check prints one line naming that driver and `shapes`, and exits 1

#### Scenario: Only a Blue use case refines, and only a White one
- **WHEN** a White row `UC-W2` carries `refines`, or Blue `UC-B1.1`'s `refines` names `UC-B1.1`
- **THEN** the check prints one line naming that use case and `refines`, and exits 1

#### Scenario: A planned row sits beside its present row
- **WHEN** `drivers.csv` holds `DR-7` present and `DR-7` planned
- **THEN** the check passes both rows

#### Scenario: A second present row is a duplicate
- **WHEN** a third `DR-7` row, present, is appended
- **THEN** the check prints one line naming `DR-7` and `id`, and exits 1

### Requirement: Every record carries its standing
Every row SHALL carry `id`, `title`, `status` (draft, planned or present, as `living-specification`
defines them), `confirmation_strength` (generated, checked or reviewed) and `confirmation` (the
command or test, or the reason when reviewed). `realised_by`, a change id, SHALL be present when
planned; `read_by` and `read_on`, a date, when planned or present (DEC-10).

#### Scenario: A draft needs no reader
- **WHEN** a decision row has status draft and no `read_by`
- **THEN** the check passes it

### Requirement: A reader is a person on the project's list
Each `read_by` SHALL be a line of `architecture/readers.txt`, one person's name per line; it names a
person who read the record back, never an agent. An absent list SHALL be read as empty (DEC-15).

#### Scenario: An agent is named as reader
- **WHEN** DR-3's `read_by` is `epic-planner`, which is not on the list
- **THEN** the check prints one line naming DR-3 and `read_by`, and exits 1

#### Scenario: No readers list
- **WHEN** `readers.txt` is absent
- **THEN** the check prints one line for each row that carries a `read_by`, and exits 1

### Requirement: One schema file
The record schema SHALL live only in `quality/architecture-records/records.yaml`, owned by
`architecture`, and reach a project by `make quality-fetch` (DEC-9).

#### Scenario: No copy of the schema
- **WHEN** the repository is searched for a `records.yaml` defining `Driver`
- **THEN** only `quality/architecture-records/records.yaml` is found

### Requirement: One check validates the records
`scripts/quality/check_records.py`, run by `make check-records`, SHALL validate each table in
`architecture/modules/architecture/examples/` against the schema with LinkML, then check the
uniqueness of ids, that every id in a relation is carried by a row and that every reader is on the
list. It SHALL print one line per failure naming the table, the record (or its row number) and the
field, and exit 1.

#### Scenario: Each invalid record fails with one line
- **WHEN** the check runs on the sample project with one `drivers.csv` change of seven: no title
  (DR-3), status `done` (DR-4), an appended DR-9 whose `shapes` cites `ADR-0099`, an appended draft
  row with id `DR-1`, planned with no `realised_by` (DR-5), reviewed with no `confirmation` (DR-6),
  DR-3 read by `epic-planner`
- **THEN** each run prints exactly one line, `drivers.csv: <record>: <field>: <message>`, naming
  that record and the field `title`, `status`, `shapes`, `id`, `realised_by`, `confirmation` or
  `read_by`, and exits 1

### Requirement: The check validates what exists
The check SHALL print nothing and exit 0 when every record passes, when the folder is missing and
when a table has a header and no rows (DEC-7).

#### Scenario: The valid set passes silently
- **WHEN** the check runs on `tests/fixtures/sample-project/architecture`
- **THEN** it prints nothing and exits 0

#### Scenario: No records yet
- **WHEN** the check runs on a project with no `architecture/` folder
- **THEN** it prints nothing and exits 0

### Requirement: The check is off at the Script tier
`assurance-profile`'s `tiers.tsv` SHALL hold the row `records make check-records off enforced
enforced` (DEC-7), and `Makefile.tmpl` SHALL define `check-records`.

#### Scenario: Script leaves it out of the gate
- **WHEN** a project is scaffolded at the Script tier, and another at the Standard tier
- **THEN** `check-records` is in neither `CHECKS` nor `ADVISORY` of the first, and in `CHECKS` of
  the second

### Requirement: The records render as RDF
`render_records.py`, run by `make records-rdf`, SHALL write the records that pass the check as
Turtle, one subject per id (its present row when there is one), each id the IRI of the project's
base IRI plus the id, each relation a triple to the target's IRI; on records that fail the check it
SHALL write nothing and exit 1 (DEC-16).

#### Scenario: A walkthrough question as a query
- **WHEN** the sample project's records are rendered and a SPARQL query asks for the drivers that
  shape no decision
- **THEN** it returns exactly the drivers whose `shapes` cell is empty, `DR-7` once

### Requirement: Text records are the source
`architecture` SHALL name the records in `architecture/` as the source of a project's architecture
and an Enterprise Architect model as a view drawn from them (DEC-4).

#### Scenario: The skill names the source
- **WHEN** `architecture` is read
- **THEN** it names the record tables checked by `make check-records` and an Enterprise Architect
  model as a view of them
