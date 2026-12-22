# Keep and check a project's architecture records

How to record, in a project scaffolded by `project-setup`, its drivers, decisions and other
architecture records as tables, check them, and query them. The rules live in the
[`architecture`](../../skills/architecture/SKILL.md) and
[`living-specification`](../../skills/living-specification/SKILL.md) skills, and every column and
allowed value in the schema, [`records.yaml`](../../quality/architecture-records/records.yaml).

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
| `drivers.csv` | Driver | `DR-<n>` | `source`, `shapes` (decisions) |
| `decisions.csv` | Decision | `ADR-<nnnn>` | `level` (`L1` to `L4`), `file`, `supersedes` (decisions) |
| `use-cases.csv` | Use case | `UC-W<n>`, `UC-B<n>.<m>` | `file`, `refines` |
| `contracts.csv` | Contract | `CT-<n>` | `file` |
| `components.csv` | Component | `C-<n>` | `package`, `depends_on` (components) |
| `risks.csv` | Standing risk | `RK-<n>` | none |
| `rules.csv` | Cross-cutting rule | `XC-<n>` | none |

A new project ships `drivers.csv` and `decisions.csv`, each with one draft row to replace. Create
another table when you have the first record of its kind.

## 2. Add or edit a record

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
- A relation cell (`shapes`, `depends_on`, `supersedes`, `refines`) holds ids separated by spaces.
  Only a `UC-B` row carries `refines`, and it names `UC-W` ids.
- `file` is a path to the record's prose. A decision's is relative to `pages/`
  (`decisions/adr-0001-….adoc`); a contract's and a use case's are relative to the project root. A
  use case's is required, as `architecture/use-cases/<name>/spec.md`. The check does not test that
  the file exists.

List each reader in `architecture/readers.txt`, one person's name per line (create the file; a new
project has none). Never list an agent. For example, a driver planned by the change
`add-rate-limit`:

```text
DR-3,Requests are rate limited per client,planned,add-rate-limit,Maria Ionescu,2026-12-22,checked,make test-rate-limit,Operations,ADR-0001
```

To change something that is already `present`, you may add a second, `planned` or `draft`, row with
the same id beside it. One id has at most one `present` row and one other row per table.

## 3. Check the records

```bash
make check-records
```

It fetches the schema into `.quality/` at the project's `QUALITY_VERSION`, then checks every row,
every cited id and every reader.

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

The script exits 0 when clean, 1 on findings and 2 on a setup error; `make` reports either failure
as its own (`Error 1` or `Error 2`). At the Standard and Critical tiers the check is enforced, so it
is part of `make check-all`. At the Script tier it is off.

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
   `architecture/modules/architecture/pages/index.adoc`. Keep the new page's two `include::` blocks
   in place of your typed driver and decision tables.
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
6. In the `Makefile`, add the `check-records` and `records-rdf` targets from the
   [template](../../skills/project-setup/assets/templates/root/Makefile.tmpl), with your project's
   slug (its kebab-case repository name) for `<<PROJECT_SLUG>>`. Set the `CHECKS` list the re-run
   printed, and copy from the template any target in it that you lack.
7. Add the `records` line of
   [`tiers.tsv`](../../skills/assurance-profile/assets/tiers.tsv) to your
   `scripts/quality/assurance-tiers.tsv`.
8. Raise `QUALITY_VERSION` to a release newer than 4.6.0, then run `make check-records`.
