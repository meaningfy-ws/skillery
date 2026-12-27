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

#### Scenario: A Standard-tier scaffold has the source folder
- **WHEN** `scaffold.sh` scaffolds a product at the Standard tier
- **THEN** `architecture/antora.yml`, `architecture/modules/architecture/pages/index.adoc`,
  `pages/decisions/adr-0001-record-architecture-decisions.adoc`, `examples/drivers.csv` and
  `examples/decisions.csv` exist, and no architecture or ADR page exists under `docs/modules/ROOT/pages/`

#### Scenario: The site reads the source folder as a second start path
- **WHEN** the scaffolded playbooks are read
- **THEN** both list `start_paths: [docs, architecture]`, and the docs workflow's path filter lists
  `architecture/**`

### Requirement: The records folder is also the home of use cases and the model
The same folder SHALL be the home of the use cases, `architecture/use-cases/`, and of the model,
`architecture/model/` (`openspec/changes/architecture-records/proposal.md#key-decisions`, DEC-1).

#### Scenario: Where use cases and the model are kept
- **WHEN** a project's use cases and model are looked for
- **THEN** they are under `architecture/use-cases/` and `architecture/model/`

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
table (`architecture-records` DEC-2): `drivers.csv`, `use-cases.csv`, `contracts.csv`,
`components.csv`, `decisions.csv`, `risks.csv`, `rules.csv`, `nodes.csv`, `stakeholders.csv` or
`screens.csv`. An ADR file SHALL hold prose only, its typed fields being its row in `decisions.csv`.
A use case's row SHALL name its file by `file`, relative to the repository root and under
`architecture/use-cases/`.

#### Scenario: The index page shows the tables as written
- **WHEN** the scaffolded `index.adoc` is read
- **THEN** its drivers and decisions sections are AsciiDoc CSV tables that include
  `example$drivers.csv` and `example$decisions.csv`, with no row typed into the page

#### Scenario: A use case row points outside the use cases folder
- **WHEN** a `use-cases.csv` row's `file` is `docs/use-cases/x.md`
- **THEN** the check prints one line naming that use case and `file`, and exits 1

### Requirement: What node and stakeholder rows hold
A node's row SHALL name its `environment`, not blank; a stakeholder's title
SHALL be the role, its row MAY hold an `expectation` and SHALL hold no contact.

#### Scenario: A node with no environment
- **WHEN** node `DN-1` has an empty `environment`
- **THEN** the check prints one line naming `DN-1` and `environment`, and exits 1

### Requirement: Ids and relations
A record's id SHALL match its kind's pattern (`architecture-records` DEC-3): `DR-<n>`, `UC-W<n>` or
`UC-B<n>.<m>`, `CT-<n>`, `C-<n>`, `ADR-<nnnn>`, `RK-<n>`, `XC-<n>`, `DN-<n>`, `SH-<n>`, `SC-<n>`.

#### Scenario: An id follows its kind's pattern
- **WHEN** a driver record and a decision record are given ids
- **THEN** the ids have the forms `DR-<n>` and `ADR-<nnnn>`

### Requirement: Relations between records
A relation SHALL be a multivalued slot whose range is its target class, or `Record` with a pattern naming
the allowed kinds, kept as one cell of space-separated ids; six of all ten relations are: `shapes`
(driver to decision), `owned_by` (driver to stakeholder), `depends_on` (component to component),
`runs_on` (component to node), `guarded_by` (contract to cross-cutting rule), `concerns` (risk to
component or decision).

#### Scenario: A relation names the wrong kind
- **WHEN** DR-2's `shapes` cell holds `C-1`
- **THEN** the check prints one line naming that driver and `shapes`, and exits 1

### Requirement: Relations of risks, decisions, use cases and screens
A relation SHALL be a multivalued slot whose range is its target class, or `Record` with a pattern naming
the allowed kinds, kept as one cell of space-separated ids; the other four of all ten relations are:
`mitigated_by` (risk to cross-cutting rule, decision or contract), `supersedes` (decision to
decision), `refines` (Blue use case to White use case; only a Blue row carries it), `serves` (screen to
use case; every screen row carries at least one).

#### Scenario: Only a Blue use case refines, and only a White one
- **WHEN** a White row `UC-W2` carries `refines`, or Blue `UC-B1.1`'s `refines` names `UC-B1.1`
- **THEN** the check prints one line naming that use case and `refines`, and exits 1

#### Scenario: A new relation cites a missing record
- **WHEN** one of these cells cites an id no row carries: C-1's `runs_on`, CT-1's `guarded_by`, DR-5's
  `owned_by`, RK-1's `concerns`, RK-1's `mitigated_by`
- **THEN** the check prints one line naming that table, record and cell, and exits 1

#### Scenario: A risk concerns a rule
- **WHEN** RK-1's `concerns` cell holds `XC-1`
- **THEN** the check prints one line naming RK-1 and `concerns`, and exits 1

### Requirement: Empty relation cells and rows per id
An empty relation cell SHALL pass, a screen's
`serves` excepted. Per id there SHALL be at most one present row and at most one row that is not
present; a reference SHALL resolve when any row of its target class carries the id
(`architecture-records` DEC-14).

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

### Requirement: One table holds risks, debts and threats
A row of `risks.csv` SHALL have a `kind`: `risk`, `debt` or `threat`. A planned or present row SHALL
have a `priority`, a positive integer with 1 the highest, and a `measure`, what is done about it or why
it is accepted; a draft row MAY have neither. The page SHALL show the rows in the order of the table.

#### Scenario: A present risk with no measure
- **WHEN** present RK-1 has a priority and an empty `measure`
- **THEN** the check prints one line naming RK-1 and `measure`, and exits 1

#### Scenario: A draft threat
- **WHEN** a draft row of kind `threat` has no priority and no measure
- **THEN** the check passes it

#### Scenario: A kind outside the three
- **WHEN** RK-1's `kind` is `issue`
- **THEN** the check prints one line naming RK-1 and `kind`, and exits 1

### Requirement: The page shows deployment, risks and stakeholders by include
The scaffolded architecture page SHALL show the stakeholders, the deployment (nodes and components) and
the risks (with the contracts) and the cross-cutting rules by including their tables, and the scaffold SHALL ship
every table the page includes. A table with no sample SHALL hold its header only.

#### Scenario: Every included table is shipped
- **WHEN** the scaffolded `index.adoc` is read
- **THEN** it includes `stakeholders.csv`, `drivers.csv`, `nodes.csv`, `components.csv`,
  `decisions.csv`, `risks.csv`, `contracts.csv` and `rules.csv`, and each exists in the `examples` folder

#### Scenario: A fresh scaffold passes the check
- **WHEN** the check runs on a fresh Standard-tier scaffold
- **THEN** it prints nothing and exits 0

### Requirement: The skill says when the rows are written
`architecture` SHALL say that stakeholders, owners and priorities are written with the drivers, nodes
and `runs_on` when the design is verified, threats and `guarded_by` at the walkthrough's access-check
question, and that a PLAN's `RISK-n` that outlives the archive is written as an `RK` row, then its only home,
by a follow-up change after the archive, since a development change does not edit `risks.csv`.

#### Scenario: A risk outlives its change
- **WHEN** `architecture` is read for where a change's risk goes after the archive
- **THEN** it names a row of `risks.csv`, written by a follow-up change, as its only home

### Requirement: The file a row names exists
`make check-records` SHALL fail with one line, naming the table, the record and `file`, when the file
that a present row or a planned decision names does not exist or lies outside the project: a decision's
relative to the architecture pages, any other's relative to the project's root.

#### Scenario: A decision page is deleted
- **WHEN** ADR-0001 is present and its page is deleted
- **THEN** the check prints one line naming `decisions.csv`, `ADR-0001` and `file`, and exits 1

### Requirement: Rows that pass without their file
A draft row, an empty cell, a contract's `https://` address, and a planned row of another kind, whose file is written by the change that builds it, SHALL pass;
so SHALL a present row whose file is at the path that a planned row of the same id names.

#### Scenario: A planned contract is not built yet
- **WHEN** CT-2 is planned and the contract file it names does not exist yet
- **THEN** the check passes the row, and fails it once CT-2 is present and the file is still missing

#### Scenario: A file outside the project
- **WHEN** a present contract names `../other-project/api.yaml`
- **THEN** the check prints one line saying that the file is outside the project, and exits 1

### Requirement: A use case file is named by a row and well formed
`make check-specs` SHALL fail with one line per problem, naming the use case file, when no row of
`use-cases.csv` names the file, when a scenario has no scenario id, has one of another use case or
repeats one, when no row names the file for one of its requirements, and when a present row's id is not
in its file.

#### Scenario: A use case folder that no row names
- **WHEN** `architecture/use-cases/refund/spec.md` exists and no row names it
- **THEN** the check prints one line naming that file, and exits 1

#### Scenario: A scenario id repeated
- **WHEN** a use case file holds two scenarios with the id `UC-W1.E2a`
- **THEN** the check prints one line naming the file and `UC-W1.E2a`, and exits 1

### Requirement: The catalogue repository keeps its own records
The catalogue repository SHALL keep its own architecture records in `architecture/`, in the scaffold's
layout and under the same checks. Its make targets SHALL run the scaffold's check scripts where they
are, in `skills/project-setup/assets/templates/quality/`, with the schema
`quality/architecture-records/records.yaml`, and the repository SHALL hold no second copy of either. A
record SHALL stay `draft` until a person on `architecture/readers.txt` has read it back.

#### Scenario: A driver cites a decision that does not exist
- **WHEN** a row of the catalogue's `drivers.csv` names `ADR-0099` and no decision has that id
- **THEN** `make check-records` exits 1 with one line naming the table, the row and the field

#### Scenario: What the gate runs
- **WHEN** `make validate` or the CI workflow `validate.yml` runs
- **THEN** `make check-records` and `make check-specs` run, and `make page-read`, the owner's own act,
  does not

#### Scenario: No copy of the check scripts
- **WHEN** a reader looks for the check scripts of the catalogue repository
- **THEN** there is no `scripts/quality/` folder, and the make targets name the scaffold's files

#### Scenario: A record that nobody has read
- **WHEN** delivery writes a row and no listed person has read it back
- **THEN** its `status` is `draft`

#### Scenario: A present record with a reader who is not listed
- **WHEN** a `present` row names a reader who is not on `architecture/readers.txt`
- **THEN** `make check-records` exits 1

### Requirement: The catalogue's records cover its code
The `package` cell of a row of the catalogue's `components.csv` SHALL hold the paths of the code it
describes, separated by spaces. Every Python file under `tools/` and `skills/` SHALL lie under the
paths of exactly one row, every named path SHALL exist, and none SHALL be a whole root. A test of
the suite SHALL fail with one line per fault, naming the file or the row.

#### Scenario: A new script with no row
- **WHEN** `tools/newthing/run.py` is added and no row's paths hold it
- **THEN** the test fails with the line `tools/newthing/run.py: no component row names it`

#### Scenario: A file under two rows
- **WHEN** `tools/newthing` is added to the `package` cells of C-22 and of C-26
- **THEN** the test fails with one line naming `tools/newthing/run.py`, C-22 and C-26

#### Scenario: A row names a path that is gone
- **WHEN** a row's `package` cell names `tools/gone` and no such path exists
- **THEN** the test fails with one line naming the row, `package` and `tools/gone`

#### Scenario: A row takes a whole root
- **WHEN** a row's `package` cell is `tools`
- **THEN** the test fails with one line naming the row, `package` and `tools`

### Requirement: Every code component of the catalogue names who runs it
Every component of the catalogue that names paths in `package` SHALL name at least one node in
`runs_on`, and every node SHALL be named by a component. The same test SHALL fail with one line
naming the component or the node.

#### Scenario: A code component names no node
- **WHEN** the row of C-11 has an empty `runs_on`
- **THEN** the test fails with the line `C-11: runs_on: names no node`

#### Scenario: A node nobody runs on
- **WHEN** `nodes.csv` holds DN-5 and no component names it
- **THEN** the test fails with the line `DN-5: no component runs on it`

#### Scenario: A bundle row names no node
- **WHEN** the row of C-1 has an empty `package` and an empty `runs_on`
- **THEN** the test passes it
