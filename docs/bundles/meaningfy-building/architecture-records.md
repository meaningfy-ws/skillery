# Keep and check a project's architecture records

How to record, in a project scaffolded by `project-setup`, its drivers, decisions and other
architecture records as tables, check them, and query them. The rules live in the
[`architecture`](../../../skills/architecture/SKILL.md) and
[`living-specification`](../../../skills/living-specification/SKILL.md) skills, and every column and
allowed value in the schema, [`records.yaml`](../../../quality/architecture-records/records.yaml).

You need: a scaffolded code repository with an `architecture/` folder (every tier writes it, except
Script without docs), `make`, `uv`, `curl` and network access, and a `QUALITY_VERSION` in the
`Makefile` that names a release newer than 4.6.0. For a project scaffolded before this layout,
start at [Move an existing project](#move-an-existing-project).

## 1. Find the records

The tables are CSV (comma-separated values) files in
`architecture/modules/architecture/examples/`, one per kind. ADR (architecture decision record)
prose lives in `architecture/modules/architecture/pages/decisions/`.

| Table | Record | Id | Extra columns |
|---|---|---|---|
| `drivers.csv` | Driver | `DR-<n>` | `source`, `shapes` (decisions), `owned_by` (stakeholders), `priority` |
| `decisions.csv` | Decision | `ADR-<nnnn>` | `level` (`L1` to `L4`), `file`, `supersedes` (decisions) |
| `use-cases.csv` | Use case | `UC-W<n>`, `UC-B<n>.<m>` | `file`, `refines` |
| `contracts.csv` | Contract | `CT-<n>` | `file`, `guarded_by` (cross-cutting rules) |
| `components.csv` | Component | `C-<n>` | `package`, `depends_on` (components), `runs_on` (nodes) |
| `risks.csv` | Standing risk, debt or threat | `RK-<n>` | `kind`, `priority`, `measure`, `concerns` (components, decisions), `mitigated_by` (cross-cutting rules, decisions, contracts) |
| `rules.csv` | Cross-cutting rule | `XC-<n>` | none |
| `nodes.csv` | Node | `DN-<n>` | `environment` |
| `stakeholders.csv` | Stakeholder | `SH-<n>` | `expectation` |
| `screens.csv` | Screen of the prototype | `SC-<n>` | `serves` (use cases) |

A new project ships `drivers.csv` and `decisions.csv`, each with one draft row to replace, and
`stakeholders.csv`, `nodes.csv`, `components.csv`, `contracts.csv`, `risks.csv` and `rules.csv` with
a header only. Create `use-cases.csv` when you have the first use case. The `artefacts.csv` in the
same folder is not a records table: it lists the project's architecture artefacts and what checks
each ([overview](../../development/architecture-artefacts.md)).

## 2. Add or edit a record

The session that designs writes a row, with the project's owner. A person listed in
`architecture/readers.txt` reads it back (`read_by`, `read_on`) before it is `planned` or `present`,
and `confirmation_strength` with `confirmation` says what proves it.

Every table starts with these columns, followed by its extra columns:

```text
id,title,status,realised_by,read_by,read_on,confirmation_strength,confirmation
```

- `status`: `draft`, `planned` or `present`.
- `realised_by`: the change that will realise the record, in kebab-case. Required when `planned`.
- `read_by`, `read_on`: who read the record back, and the date (`YYYY-MM-DD`). Required when
  `planned` or `present`.
- `confirmation_strength` (`generated`, `checked` or `reviewed`) and `confirmation` (the command
  or test, or the reason when `reviewed`): always required, as are `id`, `title` and `status`.
- A relation cell (`shapes`, `owned_by`, `depends_on`, `runs_on`, `guarded_by`, `concerns`,
  `mitigated_by`, `supersedes`, `refines`) holds ids separated by spaces. Only a `UC-B` row carries
  `refines`, and it names `UC-W` ids.
- A `risks.csv` row needs a `kind` (`risk`, `debt` or `threat`); a `planned` or `present` one also
  needs a `priority` (a positive integer, 1 the highest) and a `measure`, what is done about it or
  why it is accepted. Keep the rows in priority order, 1 first: the page shows them as they stand.
- A node needs an `environment`.
- `file` is a path to the record's prose. A decision's is relative to `pages/`
  (`decisions/adr-0001-….adoc`); a contract's and a use case's are relative to the project root. A
  use case's is required, as `architecture/use-cases/<name>/spec.md`.

When a row's file must exist, inside the project:

| Row | File must exist |
|---|---|
| `present`, any table with a `file` | yes; it may sit at the path a `planned` row of the same id names, while a change moves it |
| `planned` decision | yes, the decision is its page |
| `planned` contract or use case | no, the change that builds it writes it |
| `draft` | no |

A contract may instead give an `https://` address, which is not read. A path that is absolute or
leaves the project fails. Commit the file: a git-ignored one passes locally and fails in CI.

List each reader in `architecture/readers.txt`, one person's name per line (create the file; a new
project has none). Never list an agent. For example, a driver planned by the change
`add-rate-limit`:

```text
DR-3,Requests are rate limited per client,planned,add-rate-limit,Maria Ionescu,2026-12-22,checked,make test-rate-limit,Operations,ADR-0001
```

To change something that is already `present`, including an empty cell or a risk's rank, add a
second, `planned` or `draft`, row with the same id beside it. One id has at most one `present` row
and one other row per table.

## 3. Check the records

```bash
make check-records
```

It fetches the schema into `.quality/` at the project's `QUALITY_VERSION`, then checks every row,
every cited id, every reader, the files named above, that each `planned` row's `realised_by` is an
open change in `openspec/changes/`, and the [reading of the architecture page](#record-a-reading-of-the-page).

- **Only the two progress lines, exit 0:** all records pass. A missing folder or a table with no
  rows also passes; the check never asks for a full set.
- **Findings:** one line each, `table: record: field: message`, for example:

  ```text
  drivers.csv: DR-2: shapes: cites ADR-0099, which no Decision defines
  ```

  Fix that cell in that row. The record reads `row <n>` when the id is missing or the row has too
  many cells, and `header` when a column name is empty or repeated.
- **Setup error:** one line starting `check-records:`, for example:

  ```text
  check-records: no schema at .quality/architecture-records/records.yaml; raise QUALITY_VERSION
  ```

  Here the pinned release predates the schema: raise `QUALITY_VERSION` in the `Makefile` to one
  that ships it. For `LinkML missing`, run `uv sync` (LinkML is the modelling language the schema
  is written in).

Each script exits 0 when clean, 1 on findings and 2 on a setup error; `make` reports either failure
as its own (`Error 1` or `Error 2`). At the Standard and Critical tiers the check is enforced, so it
is part of `make check-all`. At the Script tier it is off. In product and library projects, the CI
job `artefacts` also runs it on pull requests.

### Record a reading of the page

Once a table has a `planned` or `present` row, a listed person reads the architecture page
(`architecture/modules/architecture/pages/index.adoc`) beside the tables, then records it:

```bash
make page-read READER="Maria Ionescu"
```

It writes `openspec/architecture-read-back.txt`; commit that file. It refuses a name that is not in
`readers.txt`, or a missing page. `make check-records` fails until the record matches the tables:

```text
architecture page: read-back: the records changed since the reading; a person on architecture/readers.txt reads the page beside drivers.csv, then runs make page-read READER="<name>"
```

Any change to a `planned` or `present` row asks for a new reading. Row order, an empty new column,
a `draft` row, the page's prose and the `status`, `realised_by`, `read_by` and `read_on` cells do
not.

- The person who reads the `planned` rows back while shaping a change reads the page in the same
  sitting.
- An unattended lead never runs `page-read`: it stops before the merge and asks.
- If two branches each record a reading, merge, read the merged page and run `page-read` again.

A record does not prove that the person read the page, that the page agrees with the records, or
that its prose, a contract or the model is unchanged. An agent could type a listed name.

### Check the use case files

`make check-specs` also checks the form of the use case files, and prints one
`<use case file>: form: <problem>` line for each:

- a file that no `use-cases.csv` row names, or a requirement in it that no row names;
- a scenario whose name does not start with a scenario id (such as `UC-W1.MS`), has another use
  case's id, or repeats an id;
- a `present` row whose id is not in its file.

## 4. Query the records

```bash
make records-rdf
```

It runs `check-records` first, then writes `build/architecture.ttl`: the records as Turtle, a text
format of RDF (Resource Description Framework). Each id becomes `RECORDS_BASE` plus the id, taken
from the `present` row when there are two. If any record fails the check, nothing is written and an
earlier file stays. The default base is `https://example.org/<project>/architecture/`; set your own
in the `Makefile`, or per run:

```bash
make records-rdf RECORDS_BASE=https://data.example.com/s/
```

Nothing checks that the file is fresh: run `make records-rdf` again before each query.

To answer "which drivers shape no decision?", save this SPARQL (the RDF query language) script as
`query.py` in the project root:

```python
from rdflib import Graph

graph = Graph().parse("build/architecture.ttl")
rows = graph.query("""
    PREFIX arch: <https://github.com/meaningfy-ws/skillery/quality/architecture-records/>
    SELECT ?driver ?title WHERE {
      ?driver a arch:Driver ; arch:title ?title .
      FILTER NOT EXISTS { ?driver arch:shapes ?decision }
    }
    ORDER BY ?driver
""")
for row in rows:
    print(row.driver, row.title, sep="  ")
```

Run `uv run python query.py`. With a `DR-2` whose `shapes` cell is empty, in a project `s` with the
default base, it prints:

```text
https://example.org/s/architecture/DR-2  Orders are acknowledged within two seconds
```

A product or library project also has seven ready queries in `scripts/quality/`; a draft row never
counts:

| File | Question |
|---|---|
| `records-dependent-components.rq` | Which components depend on each component, directly or through others? |
| `records-superseded-decisions.rq` | Which decision does a later one supersede? |
| `records-unguarded-contracts.rq` | Which contract does no rule guard? |
| `records-unmitigated-threats.rq` | Which threat does nothing mitigate? |
| `records-unrefined-use-cases.rq` | Which White use case does no Blue one refine? |
| `records-unserved-use-cases.rq` | Which White use case does no screen serve, itself or through a Blue one? |
| `records-unshaped-decisions.rq` | Which decision does no driver shape? |

Run one with its file name:

```bash
make records-rdf
uv run sparqlquery build/architecture.ttl --queryfile scripts/quality/records-unshaped-decisions.rq
```

## Move an existing project

The architecture page and the ADRs moved from `docs/modules/ROOT/pages/` to `architecture/`. From
the project root, re-run the scaffold from a skillery checkout, with the archetype and tier flags
you used before:

```bash
bash <skillery>/skills/project-setup/scripts/scaffold.sh -p <package> -n "<project name>" --skip-existing
```

It adds the files you lack, `architecture/` and the two records scripts among them, and keeps every
file you have. Then:

1. Copy your text from `docs/modules/ROOT/pages/architecture/index.adoc` into
   `architecture/modules/architecture/pages/index.adoc`. Keep the new page's `include::` blocks
   in place of your typed tables.
2. Move your ADRs from `docs/modules/ROOT/pages/adr/` to
   `architecture/modules/architecture/pages/decisions/`; your ADR-0001 replaces the scaffolded one.
   Drop each ADR's status table and any mention of the old folder.
3. Turn your old tables into rows of `drivers.csv` and `decisions.csv`, replacing the placeholder
   rows. Start each as `draft`, and make it `present` once someone has read it back. Delete the old
   pages.
4. In `nav.adoc` and the pages that link there, use `xref:architecture:index.adoc[...]` and
   `xref:architecture:decisions/<file>.adoc[...]`. In the moved pages, prefix links to other pages
   with `ROOT:`, as in `xref:ROOT:requirements/index.adoc[...]`.
5. In both `docs/antora-playbook*.yml` files, replace `start_path: docs` with
   `start_paths: [docs, architecture]`. In `.github/workflows/docs.yaml`, add
   `- "architecture/**"` to the `paths` list.
6. [Switch on the checks](#switch-on-the-checks).

A project that already has the records layout skips the steps above and does these, in this order:

1. Raise `QUALITY_VERSION` in the `Makefile` to the release that has `nodes.csv` and
   `stakeholders.csv`.
2. Copy `check_records.py` and `render_records.py` again from the skillery checkout,
   `skills/project-setup/assets/templates/quality/`, over your copies.
3. Add the header-only tables the page includes (without them the site shows "Unresolved include
   directive" and the build still passes).
4. Add the new columns to the tables you have. Fill `kind` on each risk row, and `priority` and
   `measure` on each `planned` or `present` one.
5. Copy the four sections (Stakeholders, Deployment, Risks, debts and threats, Cross-cutting rules)
   into your page, then [switch on the checks](#switch-on-the-checks).

### Switch on the checks

Both lists above end here. `make check-setup` does not compare targets, `CHECKS` or the CI workflow.

1. Raise `QUALITY_VERSION` in the `Makefile` to `v5.0.0` or later; with an older one the
   `artefacts` job fails.
2. Re-run the scaffold as above: it adds the files you still lack and prints your `CHECKS` and
   `ADVISORY` lists. It keeps old copies, so copy every `.py` file of
   `skills/project-setup/assets/templates/quality/` over `scripts/quality/`. Copy the whole of
   [`tiers.tsv`](../../../skills/assurance-profile/assets/tiers.tsv) over
   `scripts/quality/assurance-tiers.tsv`, and `limits.tsv` beside it over `assurance-limits.tsv`.
3. Set `CHECKS` and `ADVISORY` in the `Makefile` to the printed lists. From the
   [template](../../../skills/project-setup/assets/templates/root/Makefile.tmpl), copy each target in
   them that you lack, and these:
   - targets: `generate-models`, `page-read`, `records-rdf`, `specs-project`, `specs-absorb`,
     `records-flip`, `install-checks`, `check-artefacts`;
   - variables: `MODEL_DIR`, `MODEL_SCHEMA`, `PYDANTIC_FLAGS`, `PAGE_READ_BACK`, `RECORDS_BASE`,
     `DERIVE`;
   - macros: `model-extra`, `model-files`.

   Where you already have `check-records`, `check-architecture` or `records-flip`, replace it with
   the template's: an older copy skips the page reading or the `.importlinter` derivation.
   Write your project's slug (its kebab-case repository name) for `<<PROJECT_SLUG>>`.
4. Product and library projects: copy the job `artefacts` of
   [`ci.yaml.tmpl`](../../../skills/project-setup/assets/templates/ci/ci.yaml.tmpl) into
   `.github/workflows/ci.yaml`, with your Python version for `<<PYTHON_VERSION>>`.
5. Add `** xref:architecture:artefacts.adoc[Artefacts]` to `docs/modules/ROOT/nav.adoc`, and delete
   any status section left in your ADR pages: a decision's status is its row's.
6. [Record a reading](#record-a-reading-of-the-page) if any row is `planned` or `present`, then run
   `make install`, `make check-records` and `make check-profile`.
7. `make check-integrity` lists each gate script and source file you added or changed. Name those
   paths in a commit message of the branch, on a line with a decision id (such as `D-1`).
