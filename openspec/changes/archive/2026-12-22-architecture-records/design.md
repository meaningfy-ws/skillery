> Derives from: `architecture-records` EPIC (`proposal.md`)

## Records touched

None: Skillery keeps no architecture records of its own; this change defines the record kinds
(spec `architecture-records`).

## Context

The scaffold types drivers and decisions into `docs/modules/ROOT/pages/architecture/index.adoc` and
keeps ADR-0001 in `pages/adr/`; `nav.adoc` and four ROOT pages (home, requirements, tutorial,
how-to: tasks 3.4, 3.5) link them, and the index page links the ADR. Scaffolded projects pin
`linkml==1.12.1` in the dev group and fetch `quality/` at the release pin into `.quality/`
(`make quality-fetch`). The spike (`evidence/spike.md`) proved LinkML decides fields, enums,
patterns, dates and the planned rule, and not ids or references; its CSV loader rejects a
multivalued cell, so `linkml-validate` on a CSV is used nowhere. Converting records to Turtle is
untried (spike 0.1). This repository's CI does not yet install LinkML (D-10); locally
`requirements-dev.txt` holds `linkml>=1.11`.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-7 and DEC-9 to DEC-16 (`proposal.md#key-decisions`).

**Non-Goals:** the EPIC's No-gos; reading the use case files (`use-case-requirements`); a generated
page.

## Decisions

### D-1 The check validates in process
`check_records.py` reads each table with `csv.DictReader` (encoding `utf-8-sig`, so a spreadsheet's
byte-order mark is no column), drops empty cells, splits each relation cell (D-3) on spaces into a
list (`load_rows`, shared with D-13), and validates each row with `linkml.validator.Validator(schema, validation_plugins=[JsonschemaValidationPlugin(closed=True)])`
against the class of its table. Because: in process, the row index maps to the row's id and the
message to one field; `closed=True` rejects an unknown column. So: the field is the name after
`in /` with a trailing `/<n>` stripped (`in /refines/1` is `refines`), or the quoted name before
`is a required property`, or the name in `should not be valid under {'required': ['<name>']}`
(a class rule that forbids a slot), or, for
`Additional properties are not allowed ('colour', 'size' were unexpected) in /`, each quoted name
in the parentheses, one line each; else field `?`, which fails the tests' field assertions if
LinkML's format changes. Messages and the reference behaviour:
`evidence/spike.md#messages-seen-2026-12-21`.

### D-2 Tables and classes
`drivers.csv` Driver, `use-cases.csv` UseCase, `contracts.csv` Contract, `components.csv`
Component, `decisions.csv` Decision, `risks.csv` Risk, `rules.csv` CrossCuttingRule. Any other file
in `examples/` is not read. So: two constants in the script, table to class and class to its
relations (D-3); the schema names no file.

### D-3 Slots beyond DEC-10
All optional but UseCase `file`: Driver `source`, `shapes`; Decision `level`, `file`, `supersedes`; UseCase `file`, `refines`; Contract `file`;
Component `package`, `depends_on`. A table's header is `id`, `title`, the DEC-10 slots in DEC-10's
order, then its D-3 slots in this order. No pattern: `title`, `confirmation`, `read_by`,
Driver `source`, Component `package`, Decision `file` (relative to `pages/`), Contract `file`
(relative to the repository root). Decision `level` is one of `L1`, `L2`, `L3`, `L4` (the C4 level). UseCase `file`: repository root, pattern
`^architecture/use-cases/[a-z0-9]+(-[a-z0-9]+)*/spec\.md$`. `read_on` is a date. Relations, each
multivalued with its target class as range (ids are `identifier` slots): `shapes` Decision,
`depends_on` Component, `supersedes` Decision, `refines` UseCase. LinkML does not apply the
target's id pattern to a reference, so the target's kind is checked by algorithm step 4.
`refines` is Blue to White (DEC-2): its item pattern `^UC-W[0-9]+$`, and a UseCase class rule
whose precondition is `id` matching `^UC-W[0-9]+$` and whose postcondition is `refines` absent;
a Blue row may leave it empty (assumed: no source makes it required). `realised_by` is kebab-case `^[a-z0-9]+(-[a-z0-9]+)*$`.
Id patterns (DEC-3): Driver `^DR-[0-9]+$`, UseCase `^UC-(W[0-9]+|B[0-9]+\.[0-9]+)$`, Contract
`^CT-[0-9]+$`, Component `^C-[0-9]+$`, Decision `^ADR-[0-9]{4}$`, Risk `^RK-[0-9]+$`,
CrossCuttingRule `^XC-[0-9]+$`. Two class rules (as the spike's class rule,
`evidence/spike.md#form-r-tables-validated-by-linkml`): planned
makes `realised_by`, `read_by`, `read_on` required; present makes `read_by`, `read_on` required. An
ADR file keeps no status table.

### D-4 Output and exit
One line per failure, `<table>: <record>: <field>: <message>`, where record is the id, or
`row <n>` (data rows from 1) when the id is missing or the cells outnumber the header, or
`header` for a header cell (`<table>: header: <cell>: <message>`); exit 1. Nothing and exit 0 when all pass.
Exit 2 with one line for a setup error (Error matrix). Read only: safe to rerun.

### D-5 Arguments and target
`check_records.py <architecture-dir> <schema>`; tables are read from
`<architecture-dir>/modules/architecture/examples/`, readers from `<architecture-dir>/readers.txt`.
`make check-records: quality-fetch` runs `uv run python scripts/quality/check_records.py
architecture $(QUALITY_DIR)/architecture-records/records.yaml`; `uv run` because LinkML sits in
the dev group. The scaffold renders the
script wherever `CODE=1`, as the other quality scripts.

### D-6 Where the folder renders
`scaffold.sh` renders `assets/templates/architecture/` into `architecture/` by DEC-1's tier rule,
at Script under `WITH_DOCS=1` only. So: at Script its check is off (DEC-7).

### D-7 Shipped tables
Only `drivers.csv` (`DR-1`) and `decisions.csv` (`ADR-0001`) ship, both draft with no reader: the
scaffold knows no person, so it ships no `readers.txt` (D-12). Cells beyond `id` and `status`,
taken from the index page and ADR-0001 they replace; the two marked * are assumed (no template
holds a Confirmation):

| Row | `title` | D-3 slots | `confirmation_strength`* | `confirmation`* |
|---|---|---|---|---|
| DR-1 | `A quality, constraint or goal the design must meet.` | `source` `who or what said so`; `shapes` `ADR-0001` | `reviewed` | `Placeholder: replace with the command or test that confirms it, or the reason it is reviewed.` |
| ADR-0001 | `Record architecture decisions` | `file` `decisions/adr-0001-record-architecture-decisions.adoc`; no `level` (the page's `–`) | `reviewed` | `Every decision has a page under pages/decisions/ and a row here.` |

The index page includes both with
`[%header,format=csv]` and `include::example$<t>.csv[]`, and loses its status line. The architect
creates the other five tables when the first record of a kind exists.

### D-8 Links
ROOT xrefs become `xref:architecture:index.adoc[...]` and
`xref:architecture:decisions/adr-0001-record-architecture-decisions.adoc[...]`; the moved index
page's `xref:requirements/index.adoc` becomes `xref:ROOT:requirements/index.adoc`. Both playbooks list
`start_paths: [docs, architecture]`; the docs workflow filter adds `architecture/**`.

### D-9 Record tests skip nowhere
`tests/test_check_records.py` has no skip marker. The LinkML-missing test runs the script with
`python -S` (no site-packages, so LinkML is not importable; the script imports only the standard
library before LinkML). Tests assert table, record, field and exit code, never message text, so
local `linkml>=1.11` and CI's 1.12.1 both pass.

### D-10 CI installs LinkML
`validate.yml`'s install line adds `linkml==1.12.1`; its comment names the reasoning engines alone
as not installed. Verified 2026-12-20, fresh Python 3.11: the line resolves with
LinkML (jsonschema 4.26.0, no conflict), 96 packages, 164 MB. The
two `linkml_neo4j` test files still skip, on `importorskip("neomodel")`.

### D-11 Uniqueness (DEC-14)
Every table; the error falls on the later row. That an ADR is replaced by a successor with a new
id is not checked.

### D-12 Readers list (DEC-15)
One name per line, trimmed; blank lines skipped; an absent file is an empty list.

### D-13 The RDF rendering (DEC-16)
`render_records.py <architecture-dir> <schema> <base-iri> <out.ttl>` keeps D-9's rule
(standard library imported before LinkML and rdflib) and runs the check's steps 1 to 5 first: a
setup error prints the check's line with `records-rdf:` for `check-records:`, exit 2; a failed
record prints `records-rdf: run make check-records`, exit 1; nothing is written. It keeps one row
per id, the present row, else the other, loads them with `load_rows` into one instance of a
tree-root `Records` class (one list slot per kind), and writes Turtle with `linkml_runtime`'s
`rdflib_dumper`, each id the IRI `<base-iri><id>`; an `<out.ttl>` it cannot open: `records-rdf:
cannot write <out.ttl>`, exit 2. Fallback, if spike 0.1 fails: the script writes the same triples
with rdflib (`rdf:type` the class URI, one triple per slot value, a relation's value an IRI).
`Makefile.tmpl` (task 3.7):

```make
RECORDS_BASE ?= https://example.org/<<PROJECT_SLUG>>/architecture/
records-rdf: check-records ## Render the architecture records as Turtle
	@ mkdir -p build
	@ uv run python scripts/quality/render_records.py architecture \
	  $(QUALITY_DIR)/architecture-records/records.yaml $(RECORDS_BASE) build/architecture.ttl
```

The `RECORDS_BASE` default is assumed (a planner placeholder, no source gives one).
`build/` is in the scaffold's `.gitignore`. A project sets its base by editing the line or by
`make records-rdf RECORDS_BASE=<iri>`. The schema's own `id` is DEC-9's.

## Algorithm / approach

1. No `<architecture-dir>` or no `examples/` in it: exit 0. Schema missing: one line, exit 2. Then
   import LinkML; not importable: one line, exit 2.
2. For each known table present: each row, empty cells dropped, through D-1; each result one line.
3. Collect `(id, status)` per row; a repeat against D-11 is one line on the later row, field `id`.
4. For each relation cell that passed step 2, each id no row of its target class carries: one
   line, that field. A wrong-kind id (`C-1` in `shapes`) passes step 2 and fails here.
5. Each non-empty `read_by` not on the readers list: one line, field `read_by`.

Worked example: `drivers.csv` row `DR-9,...,shapes=ADR-0099` and no such decision prints
`drivers.csv: DR-9: shapes: cites ADR-0099, which no Decision defines`, exit 1. The row
`DR-4,...,status=done` prints `drivers.csv: DR-4: status: 'done' is not one of ['draft', 'planned', 'present']`.
`DR-3` read by `epic-planner` prints `drivers.csv: DR-3: read_by: epic-planner is not on readers.txt`.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Check fields in Python | Leave fields, enums, patterns to the schema | Two rule sources drift (`proposal.md#risks` RISK-1) |
| Copy the schema into a skill | Read it from `.quality/` | Bundles install apart (DEC-9) |
| Fail on a missing table | Validate what exists | Records are not a full-set demand (RISK-6) |
| Know the fixture ids in code | Read ids from the rows | `proposal.md#success-measure` forbids it |

## Invariants

Every write path is an edit of a file the check or the render reads whole, so a test per path is a
copy of the fixture in that path's final state.

| Id | Invariant | Kind | Home | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|---|---|
| INV-1 | Per id, at most one present row and at most one not-present row | state | check, step 3 | holds: `DR-7` present and `DR-7` planned; breaks: two draft `DR-1`, or two present `DR-7` | create: a row appended; update: a status edited; replace: the table rewritten; delete: none; bulk or import: rows pasted; internal: none | `test_second_present_row_fails` (create); `test_status_flip_duplicate_fails` (update); `test_duplicate_id_fails` (replace, bulk) |
| INV-2 | Every id in a relation is carried by some row of its target class | state | check, step 4 | holds: `shapes=ADR-0001` with ADR-0001 present; breaks: `ADR-0099`, or `C-1` | create: a citing row appended; update: a cell edited; replace: the target table removed; delete: the target row removed; bulk or import: rows pasted; internal: none | `test_dangling_reference_fails` (create, bulk); `test_wrong_target_kind_fails` (update); `test_missing_target_table_fails` (replace); `test_deleted_target_fails` (delete) |
| INV-3 | A planned row has `realised_by`; a planned or present row has `read_by` and `read_on` | state | schema, D-3's class rules | holds: planned with `realised_by`; breaks: planned without | create: a row appended; update: a status flipped or a cell cleared; replace: the table rewritten; delete: none; bulk or import: rows pasted; internal: none | `test_appended_planned_without_change_fails` (create, bulk); `test_planned_without_change_fails` (update, replace); `test_present_without_reader_fails` (update) |
| INV-4 | Each shipped table's header is D-3's header order | state | templates and schema | holds: header `id,title,...`; breaks: a renamed slot | create: a template table added; update: a slot renamed or a header edited; replace: none; delete: none; bulk or import: none; internal: none | `test_template_headers_match_schema` (create, update: it reads every shipped table) |
| INV-5 | The schema exists in one tracked file, `quality/architecture-records/records.yaml` | state | repository index | holds: one file; breaks: a copy under `skills/`, or none | create: a copy added; update: none; replace: none; delete: the file removed; bulk or import: a skill's assets copied in; internal: none | `test_one_schema_file` (create, delete, bulk: `git ls-files '*records.yaml'` lists exactly that path, so worktrees and `.quality/` are not seen) |
| INV-6 | Every `read_by` is a line of `readers.txt` | state | check, step 5 | holds: `Maria Ionescu` listed; breaks: `epic-planner` | create: a row appended; update: a reader edited; replace: the list rewritten; delete: a name or the list removed; bulk or import: rows pasted; internal: none | `test_appended_row_unknown_reader_fails` (create, bulk); `test_reader_not_on_list_fails` (update); `test_reader_removed_from_list_fails` (replace, delete of a name); `test_no_readers_list_fails` (delete of the list) |
| INV-7 | The Turtle holds one subject per id, from its present row when there is one | state | render, D-13 | holds: DR-7 once, present; breaks: DR-7 twice | create: a planned row beside a present one; update: none; replace: none; delete: the present row removed; bulk or import: none; internal: none | `test_rdf_one_node_per_id` (create); `test_rdf_planned_row_alone` (delete) |
| INV-8 | Only a `UC-B` row carries `refines`, and each id it names is a `UC-W` | state | schema, D-3's item pattern and class rule | holds: UC-B1.1 refines UC-W1; breaks: UC-W1 refines UC-W2, or UC-B1.1 refines UC-B2.1 | create: a row appended; update: a `refines` cell edited; replace: the table rewritten; delete: none; bulk or import: rows pasted; internal: none | `test_white_row_refines_fails` (create, bulk); `test_refines_blue_target_fails` (update, replace) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| LinkML not installed | `ImportError` | `check-records: LinkML missing; run uv sync`, exit 2 |
| Schema absent (pin predates it) | path test | `check-records: no schema at <path>; raise QUALITY_VERSION`, exit 2 |
| Row with more cells than the header | `None` key from `DictReader` | `<table>: row <n>: cells: <k> cells, header has <m>`, exit 1 |
| Unknown column | closed jsonschema, `Additional properties are not allowed` (D-1) | `<table>: <record>: <column>: <message>`, one line per column, exit 1 |
| Header cell empty or repeated | header read | `<table>: header: <cell>: empty or repeated`, rows not read, exit 1 |
| Table or `readers.txt` unreadable or not UTF-8 | `OSError`, `UnicodeDecodeError` | `check-records: cannot read <file>`, exit 2 |
| Each of the seven invalid cases | D-1, steps 3 to 5 | one line each, exit 1 |
| No `readers.txt` and rows with `read_by` | step 5, empty list | one line per such row, exit 1 |
| No folder, or header-only table | step 1, no rows | silent, exit 0 |
| Rendering a set that fails the check | D-13 | `records-rdf: run make check-records`, exit 1, no file |
| Rendering: LinkML (or rdflib, its dependency) not importable, schema absent, a table unreadable | D-13, steps 1 to 2 | the check's line, `records-rdf:` prefix, exit 2, no file |
| Rendering: `<out.ttl>` cannot be opened (folder missing or not writable) | `OSError` | `records-rdf: cannot write <out.ttl>`, exit 2; `make records-rdf` creates `build/` first |

## Risks / Trade-offs

RISK-1 to RISK-9 as in `proposal.md#risks`; RISK-7's evidence is D-10. Trade-off: a release pins
`QUALITY_VERSION` to itself (`releasing.md`); only a scaffold from unreleased `develop` meets exit 2
until the pin rises, as for any new `quality/` file.

## Open Questions

None: the owner answered both questions on 2026-12-21 (`inputs/qa.md#q-14-the-schemas-id`,
`inputs/qa.md#q-15-refines-blue-to-white`).
