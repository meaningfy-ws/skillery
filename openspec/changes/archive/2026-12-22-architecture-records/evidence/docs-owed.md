# Docs owed: architecture-records

Change: a scaffolded project keeps its architecture records in `architecture/`, with two new `make`
targets, `check-records` and `records-rdf`; its architecture pages move there.

Old-wording search: `docs/`, `README.md`, the bindings and the skills for the new targets, typed
driver and decision tables and the old page paths. One stale line, UC-W19's open point on where
architecture artefacts live, which DEC-1 and DEC-4 answer. The skills that name the records and
`quality/README.md` were written in the build stages.

| Page | Owed | Type | Check |
|---|---|---|---|
| `docs/development/architecture-records.md` (new) | The tables, `make check-records`, `make records-rdf`, a query, moving an existing project | How-to | Commands run on a scratch scaffold; cold reader |
| `README.md` | A task-table row pointing at the page | Reference | Clarity check |
| `docs/development/README.md` | The new page's row in the artifact map | Reference | Clarity check |
| `CHANGELOG.md` | The new commands and the breaking move | Reference | Clarity check |
| `use-cases/UC-W19-system-architect.md`, `docs/use-cases.md` (generated) | Remove the answered open point | Reference | `make validate` |

Run on 2026-12-22: `make check-records` (a passing set, a dangling reference, an unlisted reader),
`make records-rdf` and the query on a Standard-tier scaffold with `.quality/` filled from this
repository's `quality/`; and a re-run of `scaffold.sh --skip-existing` over a scaffold made before
this change, to see which files it keeps. The migration's manual edits were not carried out.
