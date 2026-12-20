## MODIFIED Requirements

### Requirement: The folder renders where the pages did
The scaffold SHALL write `architecture/` wherever it wrote the architecture pages before, at every
tier, and SHALL NOT write `docs/modules/ROOT/pages/architecture/` or `docs/modules/ROOT/pages/adr/`.
With `--no-docs` it SHALL write only `architecture/use-cases/`, the target of the `openspec/specs`
link.

#### Scenario: A scaffold without docs has only the use case folder
- **WHEN** `scaffold.sh` runs with `--no-docs`
- **THEN** `architecture/use-cases/` is the only entry under `architecture/`, and `check_records.py`
  prints nothing and exits 0

### Requirement: Records are rows of one table per kind
Each record SHALL be one row of its kind's CSV table (DEC-2): `drivers.csv`, `use-cases.csv`,
`contracts.csv`, `components.csv`, `decisions.csv`, `risks.csv` or `rules.csv`. An ADR file SHALL
hold prose only, its typed fields being its row in `decisions.csv`. A use case file SHALL hold each
use case's level, primary actor and, for a Blue use case, the White use case it refines;
`use-cases.csv` SHALL hold one row per use case id, White and Blue, with its standing and `file`, the
path of the White use case folder's `spec.md`, and no `refines` column.

#### Scenario: The index page shows the tables as written
- **WHEN** the scaffolded `index.adoc` is read
- **THEN** its drivers and decisions sections are AsciiDoc CSV tables that include
  `example$drivers.csv` and `example$decisions.csv`, with no row typed into the page

#### Scenario: A use case row carries no refines
- **WHEN** a `use-cases.csv` row with a `refines` column is validated against the schema
- **THEN** validation fails on that column

### Requirement: Ids and relations
A record's id SHALL match its kind's pattern (DEC-3): `DR-<n>`, `UC-W<n>` or `UC-B<n>.<m>`,
`CT-<n>`, `C-<n>`, `ADR-<nnnn>`, `RK-<n>`, `XC-<n>`. A relation SHALL be one cell of space-separated
ids: `shapes` (driver to decision), `depends_on` (component to component), `supersedes` (decision to
decision). A Blue use case's White use case SHALL be named in its use case file, not in a cell.

#### Scenario: A relation names the wrong kind
- **WHEN** DR-2's `shapes` cell holds `C-1`
- **THEN** the check prints one line naming that driver and `shapes`, and exits 1
