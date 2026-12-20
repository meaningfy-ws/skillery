> Derives from: `architecture-records` EPIC (`proposal.md`)

## Records touched

None: Skillery keeps no architecture records of its own; this change defines the record kinds
(spec `architecture-records`).

## Context

The scaffold types drivers and decisions into `docs/modules/ROOT/pages/architecture/index.adoc` and
keeps ADR-0001 in `pages/adr/`; six ROOT pages and `nav.adoc` link both. Scaffolded projects pin
`linkml==1.12.1` in the dev group and fetch `quality/` at the release pin into `.quality/`
(`make quality-fetch`). The spike (`evidence/spike.md`) proved LinkML decides fields, enums,
patterns, dates and the planned rule, and not ids or references. CI installs no LinkML.

## Goals / Non-Goals

**Goals:** the source folder, seven record tables under one schema, one check, its tier row, the
moved templates, the skill sentences (DEC-1 to DEC-10, `proposal.md#key-decisions`).

**Non-Goals:** the EPIC's No-gos; a reader for the Markdown use cases; a generated page.

## Decisions

### D-1 The check validates in process
`check_records.py` reads each table with `csv.DictReader` (encoding `utf-8-sig`, so a spreadsheet's
byte-order mark is no column), drops empty cells, and validates each
row with `linkml.validator.Validator(schema, validation_plugins=[JsonschemaValidationPlugin(closed=True)])`
against the class of its table. Because: in process, the row index maps to the row's id and the
message to one field; `closed=True` rejects an unknown column. So: the field is the name after
`in /` in the message, or the quoted name before `is a required property`.

### D-2 Tables and classes
`drivers.csv` Driver, `use-cases.csv` UseCase, `contracts.csv` Contract, `components.csv`
Component, `decisions.csv` Decision, `risks.csv` Risk, `rules.csv` CrossCuttingRule. Any other file
in `examples/` is not read. So: two constants in the script, table to class and class to its
relation columns (D-3); the schema names no file.

### D-3 Slots beyond DEC-10
Driver `source`, `shapes`; Decision `level`, `file`, `supersedes`; UseCase `file`, `refines`;
Contract `file`; Component `package`, `depends_on`. Decision `file` is relative to `pages/`
(`decisions/adr-0001-record-architecture-decisions.adoc`); UseCase `file` is relative to the
repository root (`architecture/use-cases/...`). Each relation is a string whose pattern allows
space-separated ids of its target kind (`evidence/spike.md#form-r-tables-validated-by-linkml`); `realised_by` is kebab-case `^[a-z0-9]+(-[a-z0-9]+)*$`.
Two class rules (spike's form): planned makes `realised_by`, `read_by`, `read_on` required;
present makes `read_by`, `read_on` required. An ADR file keeps no status table: its status, reader
and date are its `decisions.csv` row.

### D-4 Output and exit
One line per failure, `<table>: <record>: <field>: <message>`, where record is the id, or
`row <n>` (data rows from 1) when the id is missing; exit 1. Nothing and exit 0 when all pass.
Exit 2 with one line for a setup error (Error matrix). Read only: safe to rerun.

### D-5 Arguments and target
`check_records.py <tables-dir> <schema>`. `make check-records: quality-fetch` runs
`uv run python scripts/quality/check_records.py architecture/modules/architecture/examples
$(QUALITY_DIR)/architecture-records/records.yaml`; `uv run`, unlike the stdlib-only quality
scripts' `python3`, because LinkML sits in the project's dev group. The scaffold renders the
script wherever `CODE=1`, as the other quality scripts.

### D-6 The folder renders where the pages did
`scaffold.sh` renders `assets/templates/architecture/` into `architecture/` under `WITH_DOCS=1`,
every tier. Because: the ROOT pages link it, and a pure move changes no project's pillars. So: at
Script the folder exists and its check is off (DEC-7).

### D-7 Shipped tables
Only `drivers.csv` (one draft row, `DR-1`) and `decisions.csv` (`ADR-0001`, present) ship; the
index page includes both with `[%header,format=csv]` and `include::example$<t>.csv[]`, and loses
its status line. `DR-1` is draft with no reader; `ADR-0001` is present, read by `project
maintainers` on `<<YEAR>>-01-01`, which the scaffold renders as it rendered the old ADR's date.
The architect creates the other five when the first record of a kind exists.

### D-8 Links
ROOT xrefs become `xref:architecture:index.adoc[...]` and
`xref:architecture:decisions/adr-0001-record-architecture-decisions.adoc[...]`; the moved index
page's `xref:requirements/index.adoc` becomes `xref:ROOT:requirements/index.adoc`. Both playbooks list
`start_paths: [docs, architecture]`; the docs workflow filter adds `architecture/**`.

### D-9 Tests skip without LinkML
In `tests/test_check_records.py`, each test needing LinkML is marked `skipif` LinkML is absent; the
LinkML-missing test is marked `skipif` it is present, so CI (no LinkML) runs it; the schema-missing
and one-schema tests run everywhere. Tests assert table, record, field and exit code, never message
text, so `requirements-dev.txt`'s `linkml>=1.11` passes; the acceptance runs them at 1.12.1. The one fixture, `tests/fixtures/architecture-records/`, is a valid
set of all seven tables; each invalid case is a copy in `tmp_path` with one row changed.

## Algorithm / approach

1. No `<tables-dir>`: exit 0. Schema missing: one line, exit 2. Then import LinkML; not
   importable: one line, exit 2.
2. For each known table present: each row, empty cells dropped, through D-1; each result one line.
3. Collect `(id, table)`; a repeated id is one line on its second row, field `id`.
4. For each relation cell that passed step 2, each space-separated id not collected: one line,
   that field. A cell that failed its pattern gives no second line.

Worked example: `drivers.csv` row `DR-9,...,shapes=ADR-0099` and no such decision prints
`drivers.csv: DR-9: shapes: cites ADR-0099, which no record defines`, exit 1. The row
`DR-4,...,status=done` prints `drivers.csv: DR-4: status: 'done' is not one of ['draft', 'planned', 'present']`.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Check fields in Python | Leave fields, enums, patterns to the schema | Two rule sources drift (`proposal.md#risks` RISK-1) |
| Copy the schema into a skill | Read it from `.quality/` | Bundles install apart (DEC-9) |
| Fail on a missing table | Validate what exists | Records are not a full-set demand (RISK-6) |
| Know the fixture ids in code | Read ids from the rows | `proposal.md#success-measure` forbids it |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | No id is defined twice across a project's tables | `DR-1` once; `DR-1` in two rows | create, update, bulk or import (pasted rows); replace, delete, internal none | `test_duplicate_id_fails` (the check reads final file state, one test covers every path) |
| INV-2 | Every id in a relation names a defined record | `shapes=ADR-0001` with ADR-0001 present; `ADR-0099` | create, update, delete (target row removed), replace (table replaced), bulk or import; internal none | `test_dangling_reference_fails`, `test_deleted_target_fails` |
| INV-3 | A planned row has `realised_by`; a planned or present row has `read_by` and `read_on` | planned with `realised_by`; planned without | create, update (status flipped), bulk or import; replace, delete, internal none | `test_planned_without_change_fails`, `test_present_without_reader_fails` |
| INV-4 | Each shipped table's header equals its class's slots, in schema order | header `id,title,...`; a renamed slot | update (schema slot renamed), create (new template); internal, replace, delete, bulk none | `test_template_headers_match_schema` |
| INV-5 | The schema exists in one tracked file, `quality/architecture-records/records.yaml` | one file; a copy under `skills/` | create (a copy), import; update, replace, delete, internal none | `test_one_schema_file` (`git ls-files '*records.yaml'`, so worktrees and `.quality/` are not seen) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| LinkML not installed | `ImportError` | `check-records: LinkML missing; run uv sync`, exit 2 |
| Schema absent (pin predates it) | path test | `check-records: no schema at <path>; raise QUALITY_VERSION`, exit 2 |
| Row with more cells than the header | `None` key from `DictReader` | `<table>: row <n>: cells: <k> cells, header has <m>`, exit 1 |
| Unknown column | closed jsonschema | one line naming the column, exit 1 |
| Each of the six invalid cases | D-1, steps 3 and 4 | one line each, exit 1 |
| No folder, or header-only table | step 1, no rows | silent, exit 0 |

## Risks / Trade-offs

RISK-1 to RISK-6 as in `proposal.md#risks`. Trade-off: a release's scaffold pins `QUALITY_VERSION` to that
release (`make bundles`, `releasing.md`), so installed scaffolds get the schema; only a scaffold run
from unreleased `develop` meets exit 2 until the pin rises, as for any new `quality/` file.

## Open Questions

None for delivery. DEC-1 and DEC-4 are listed for the owner at the close.
