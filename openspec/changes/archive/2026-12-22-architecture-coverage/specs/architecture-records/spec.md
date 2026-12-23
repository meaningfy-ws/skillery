## MODIFIED Requirements

### Requirement: Records are instances of the schema, kept as one table per kind
Each record SHALL be an instance of a class of the record schema, kept as one row of its kind's CSV
table (`architecture-records` DEC-2): `drivers.csv`, `use-cases.csv`, `contracts.csv`,
`components.csv`, `decisions.csv`, `risks.csv`, `rules.csv`, `nodes.csv` or `stakeholders.csv`. An
ADR file SHALL hold prose only, its typed fields being its row in `decisions.csv`. A use case's row
SHALL name its file by `file`, relative to the repository root and under `architecture/use-cases/`.
A node's row SHALL name its `environment`, not blank; a stakeholder's title SHALL be the role, its row
MAY hold an `expectation` and SHALL hold no contact.

#### Scenario: The index page shows the tables as written
- **WHEN** the scaffolded `index.adoc` is read
- **THEN** its drivers and decisions sections are AsciiDoc CSV tables that include
  `example$drivers.csv` and `example$decisions.csv`, with no row typed into the page

#### Scenario: A use case row points outside the use cases folder
- **WHEN** a `use-cases.csv` row's `file` is `docs/use-cases/x.md`
- **THEN** the check prints one line naming that use case and `file`, and exits 1

#### Scenario: A node with no environment
- **WHEN** node `DN-1` has an empty `environment`
- **THEN** the check prints one line naming `DN-1` and `environment`, and exits 1

### Requirement: Ids and relations
A record's id SHALL match its kind's pattern (`architecture-records` DEC-3): `DR-<n>`, `UC-W<n>` or
`UC-B<n>.<m>`, `CT-<n>`, `C-<n>`, `ADR-<nnnn>`, `RK-<n>`, `XC-<n>`, `DN-<n>`, `SH-<n>`. A relation
SHALL be a multivalued slot whose range is its target class, or `Record` with a pattern naming the
allowed kinds, kept as one cell of space-separated ids: `shapes` (driver to decision), `owned_by`
(driver to stakeholder), `depends_on` (component to component), `runs_on` (component to node),
`guarded_by` (contract to cross-cutting rule), `concerns` (risk to component or decision),
`mitigated_by` (risk to cross-cutting rule, decision or contract), `supersedes` (decision to
decision), `refines` (Blue use case to White use case; only a Blue row carries it). An empty relation
cell SHALL pass. Per id there SHALL be at most one present row and at most one row that is not
present; a reference SHALL resolve when any row of its target class carries the id
(`architecture-records` DEC-14).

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

#### Scenario: A new relation cites a missing record
- **WHEN** one of these cells cites an id no row carries: C-1's `runs_on`, CT-1's `guarded_by`, DR-5's
  `owned_by`, RK-1's `concerns`, RK-1's `mitigated_by`
- **THEN** the check prints one line naming that table, record and cell, and exits 1

#### Scenario: A risk concerns a rule
- **WHEN** RK-1's `concerns` cell holds `XC-1`
- **THEN** the check prints one line naming RK-1 and `concerns`, and exits 1

## ADDED Requirements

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
