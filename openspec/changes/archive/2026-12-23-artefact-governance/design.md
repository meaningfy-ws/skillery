> Derives from: `artefact-governance` EPIC (`proposal.md`)

`T` = `skills/project-setup/assets/templates`; `Q` = `T/quality`, installed as `scripts/quality/`;
`P` = `architecture/modules/architecture/pages` in a project; `F` = `tests/fixtures/sample-project`.
"Owner, OQ-n" cites `inputs/qa.md#round-2-answered-2026-12-22-brought-by-the-lead`.

## Records touched

Living specs `architecture-records`, `assurance-profile`, `workflow-definitions`; `living-specification`
(read, not changed); `use-case-requirements` (`openspec/changes/use-case-requirements/design.md`), D-2
and D-7, the scenario ids.

## Context

Baseline and probes: `evidence/spike.md#baseline`.

## Goals / Non-Goals

**Goals:** the proposal's Success measure. **Non-Goals:** its No-gos.

## Decisions

### D-1 The registry
`T/architecture/modules/architecture/examples/artefacts.csv`, one row per artefact:

| Column | Holds | Its truth, resolved by the lint |
|---|---|---|
| `id`, `title` | kebab-case name; a few words | here |
| `path` | path or glob from the project's root | a source's matches a file of `F` or of `product/standard` in `quality/setup-manifest.json` |
| `owner` | skill | `skills/<owner>/SKILL.md` |
| `phase` | `<workflow>/<phase>`; a source only | the `*.workflow.json` |
| `read_back` | how a person's reading is recorded; a source only | the table below |
| `derived_from` | ids of other rows, or `tables`: every row whose file is a key of `check_records.TABLES` | this column |
| `command` | Makefile target; derived only | `Makefile.tmpl` |
| `checks` | ids of the `make` rows that read the artefact, space-separated | `tiers.tsv` |
| `unchecked` | the reason, only when `checks` is empty | here |

| `read_back` | The overview's "Confirmed by" (owner, OQ-5) |
|---|---|
| `row` | the person in the record's `read_by` |
| `page` | the reader in the page's read-back record (D-6) |
| `line` | the reader in the `read-back:` line of the change's `inputs/qa.md` |
| `expert` | the phase's human opponent; the lint fails when it is an agent's role |
| `pull-request` | whoever approves the pull request |

The 16 rows: `evidence/registry-rows.md#the-rows` (phases: owner, OQ-2). Because: bundles ship `skills/` only, so a file in
`living-specification` would not reach a project; `scaffold.sh` renders every file of `T/architecture`.
A phase's `opponent` is an agent in most phases, so it is no confirmer.

### D-2 The lint and the overview
`tools/artefact_overview.py`: `problems(repo) -> list[str]` and `render(repo) -> str`; `make
artefact-overview` writes `docs/development/architecture-artefacts.md`, or prints the problems, writes
nothing and exits 1. `problems` gives one line, `<row or file>: <column>: <reason>`, for each cell D-1
says is resolved and is not; a repeated id; both or neither of `checks` and `unchecked`; a source with
a `command`, or without a `phase` or `read_back`; a derived row without a `command`. The other way: a
key of `TABLES` or a subclass of `Record` in `records.yaml` with no row; and a `make` row of `tiers.tsv`
that is neither cited nor in the constant `OTHER_CHECKS`, or is in both. `OTHER_CHECKS` holds `ruff`,
`strict-types`, `port-contract-tests`, `bindings`, `semgrep`, `layout`, `makefile`, `spine`, `tests`,
`features`, `profile`. `render` groups sources by phase, then derived files, and resolves the confirmer and the tier levels.
Because: DEC-4; the pattern of `tools/skill_inventory.py`.

### D-3 The model targets
`Makefile.tmpl` gains, all overridable by a project: `MODEL_DIR ?= model`, `MODEL_SCHEMA ?=
$(MODEL_DIR)/schema.yaml`, `PYDANTIC_FLAGS ?= --meta None` and an empty macro `model-extra`. One macro,
`model-files`, writes into the folder `$(1)`: `uv run gen-pydantic $(PYDANTIC_FLAGS)` to `model.py`,
`gen-json-schema` to `schema.json`, `gen-owl` to `owl.ttl`, `gen-shacl` to `shacl.ttl`, each on
`$(MODEL_SCHEMA)`; then `$(call model-extra,$(1))`, where a project puts its own generators
(`$(1)/neo4j/constraints.cypher`) and its `ruff` pass (owner, OQ-6).

| State | `generate-models` | `check-models` |
|---|---|---|
| no `$(MODEL_SCHEMA)`, no `generated/` | names the path, exit 2 | one line, passes |
| no `$(MODEL_SCHEMA)`, `generated/` there | the same | names the path, fails |
| a schema, no `generated/` | runs `model-files` in a temporary folder, then swaps the folder in | one line, passes |
| both | the same | runs `model-files` in a temporary folder, `diff -rq` |

A generator that fails leaves the old files. The tier row `model` follows `specs`. A project that
generates nothing must pass (DEC-5), so deleting the whole folder passes too. Because: the four gave the
same bytes three times (`evidence/spike.md#models`), and a comparison needs no clean git tree. So: the two
recipes of `linkml-engineering` and the path in `conceptual-modelling` point here (owner, OQ-1).

### D-4 A row's file exists
`check()` of `check_records.py` calls `missing_files(data, failed, architecture)` last. It looks at each
present row, and each planned decision, with a `file` cell that passed the schema (owner, OQ-3):
- a decision's path is relative to `P`, any other's to the parent of `architecture/`;
- absolute, or resolving outside the project: `<table>: <id>: file: <path> is outside the project`;
- a contract's `https://` address passes unread (owner, OQ-7);
- not a file: `<table>: <id>: file: <path> does not exist`, unless a planned row of the same id names
  a file that does: the change is moving it.

Because: a contract or use case file is written by the change that builds it, a decision is its page.

### D-5 The form of a use case file
`requirements`, `first_word`, `inv1_violations` and `inv2_violations` move from
`tests/test_use_case_form.py` to `project_specs.py`, the last two renamed `scenario_problems` and
`row_problems`; the test imports them. The moved regular expression, whose group is the use case id,
is named `FORM_ID`; the script's `SCENARIO_ID`, whose group is the whole scenario id, stays as it is.
`--check` prints one line per problem, `<use case file>: form: <problem>`, and exits 1. A file no row names
gives only `no use-cases.csv row names it`. A present row's missing file is left to D-4. Because: the
script has the ids and the home, and runs without LinkML; DEC-1.

### D-6 The page's read-back
`Q/check_page.py ARCHITECTURE_DIR RECORD [--record READER]` imports `load_rows`, `TABLES` and
`unlisted_readers` from `check_records.py`. The record is `openspec/architecture-read-back.txt`
(owner, OQ-4): line 1 `read-back: <reader> · <YYYY-MM-DD>`, then `<table> sha256:<64 hex>` per table
that has a planned or present row, sorted. Outside `architecture/` it is no source: the guard and
`check-fit` of `source-changes` do not see it, and `living-specification` wants no reading kept in the
artefact.

- **A table's state** is the SHA-256 of canonical JSON: per id, the planned row, else the present one;
  drafts left out; each row's non-empty cells without `status`, `realised_by`, `read_by` and `read_on`.
  So row order, a new empty column and the archive's flip change nothing; any other cell does.
- **The check** is the second line of `make check-records`, hence its tier. No planned or present
  record: silent. Otherwise the page and the record must exist, the record have that form, its reader be on
  `readers.txt` and its tables and states be the current ones. Message: `architecture page: read-back:
  <reason>; a person on architecture/readers.txt reads the page beside <tables>, then runs make
  page-read READER="<name>"`, with the tables that differ. It never prints a state.
- **Recording** is `make page-read READER="<name>"`: it refuses an unlisted reader and a missing page,
  and writes only the record.

An unattended lead does not run it: it stops before the merge, by the rule `epic-delivery` has for a
developer's question (owner, OQ-4). Not proved: that the person read the page, that it agrees with the
records, or that its prose, a contract or the model is unchanged; an agent can type a listed name.

### D-7 The CI lane
`Q/artefact_checks.py REGISTRY TIERS TARGET...` prints, in the given order, the targets whose tier row
the registry cites. `make check-artefacts` passes `$(CHECKS)` and runs the result with `$(MAKE) -k -O`,
or prints that there is none. No `architecture/` folder: none. A folder without the registry, or a cited
id without a tier row: exit 2, and the lane fails. `make install-checks` installs the groups `lint` and
`dev`. `ci.yaml.tmpl` gains the job `artefacts`, `if: github.event_name == 'pull_request'`, with the
env `UV_NO_SYNC: "1"` and `BASE: origin/${{ github.base_ref }}` (the Makefile's `BASE ?=` takes it);
steps: checkout with `fetch-depth: 0` (the guard needs the merge base), the `setup-uv` step of the job `lint`, `make install-checks`, `make
check-artefacts`. Not on push: there is no target branch, and a squash merge drops the commit messages
that lift a finding. Because: `CHECKS` already holds the tier and the project's overrides. The five checks
took 3.5 seconds, the install about one (`evidence/spike.md#lane`).

### D-8 Status words
`references/architecture-index-page.md` says once: "A decision's status is its row's: draft while
proposed; planned or present once the developer accepted it, after the walkthrough. A superseded one
keeps its row, its successor's `supersedes` names it; a rejected one's draft row and page are removed."
(second sentence: owner, OQ-8). Every other accepted and proposed in that file and in `architecture`, and
`living-specification`'s "accepted ADR", becomes a row word. The status line that opened the page keeps the
scope and the change, as the template has it; "the ADR's status line says which" goes.

### D-9 The gates
`drivers`: `**/architecture/examples/drivers.csv`; `c4`: `**/architecture/pages/index.adoc`;
modelling `examples`: `model/instances/**`, the folder `product-discovery` uses in its worked example
(assumed). So: the walk in `phase.test.ts` writes the scaffold's own paths.

### D-10 Shared files and order
No order is forced: the second to land rebases, and generated files are regenerated, never merged. Exact
wording for the other changes: `evidence/amendments.md`.

| File | Also edited by | The second to land |
|---|---|---|
| `artefacts.csv` | `architecture-coverage`, `product-discovery`, `source-changes`, `generated-views` | adds its rows, ids or paths (AM-2 to AM-6; AM-6 answers `architecture-coverage` AM-4); the lint fails on a table or a check left out |
| `Makefile.tmpl` | `source-changes`, `generated-views`, `mutation-on-changed-code` | one `MODEL_DIR` line, default from `source-changes` D-10 |
| `check_records.py`, `F` | `source-changes`, `product-discovery`, `architecture-coverage` | adds to `check()`; keeps every step |
| `tiers.tsv`, `scaffold.sh` | `source-changes` | keeps both rows and lines |
| the two workflow files, `phase.test.ts` | `source-changes` | `architecture/model/` in the `examples` glob too (AM-3) |
| `architecture/SKILL.md`, `architecture-index-page.md` | `architecture-coverage` | adds no byte to the first |
| `living-specification/SKILL.md` | `source-changes`, `product-discovery`, `architecture-coverage` | its own lines only |
| living spec `architecture-records` | `product-discovery`, `architecture-coverage` | nothing: this change only adds requirements |

## Algorithm / approach

Worked example (`evidence/spike.md#page`). `drivers.csv` holds DR-1 "Fast", present. No record: the
check fails. Ana reads the page, `make page-read READER="Ana"`: it passes. A draft DR-2 is added: it
passes. A planned DR-1 "Faster" is added beside the present row: it fails and names `drivers.csv`. Ana
reads again; the change is archived and the row becomes present: it passes.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Write a tier level, a confirmer or a record field in the registry | Cite the id; `render` resolves it | A second copy drifts (DEC-1) |
| `$(shell ...)` for the lane's list | A command whose failure ends the recipe | An empty list would pass (RISK-3) |
| Print the expected state in the failure | Say: read the page | It invites pasting instead of reading |

## Invariants

INV-1 to INV-6 confirmed by the owner, 2026-12-22. Tests: `TO` = `tests/test_artefact_overview.py`, `TPG` =
`tests/test_check_page.py`, `TR` = `tests/test_check_records.py`, `TM` = `tests/test_model_targets.py`.

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every id the registry cites exists where D-1 says, every records table has a row, and every `make` row of `tiers.tsv` is either cited or listed as no artefact check | state | holds: `drivers` cites `records`; breaks: it cites `record` | create: a table or check added; update: a cell changed; replace: a check renamed in `tiers.tsv`; delete: a row or a citation removed; bulk or import: none; internal: none | `problems` | `TO`: create `test_table_without_row`, `test_unclassed_check`, update `test_stale_cell`, replace `test_renamed_check`, delete `test_missing_row`, `test_uncited_check` |
| INV-2 | The published overview is exactly what `render` gives | state | holds: just generated; breaks: a cell typed into the page | create: a row added; update: the page edited; replace: none; delete: a row removed; bulk or import: none; internal: a tier level changed | `render` | `TO`: `test_overview_is_fresh`, one property over all four |
| INV-3 | When `check-models` passes and `generated/` exists, it holds exactly what the generators, the project's own included, give for the schema | state | holds: just generated; breaks: a line added to `model.py` | create: a file added there; update: schema or file edited; replace: none; delete: a file removed; bulk or import: none; internal: a generator fails half way | `check-models` | `TM`: create `test_extra_file`, update `test_edited_schema`, `test_edited_file`, delete `test_removed_file`, internal `test_failed_run_keeps_files` |
| INV-4 | When `check-records` passes, the file named by each present row and each planned decision exists inside the project; a contract's web address is excepted, and a file being moved may be at its planned row's path | state | holds: CT-1's file is there; breaks: ADR-0001's page deleted | create: a row appended; update: a `file` cell changed; replace: a draft made present; delete: the file removed; bulk or import: none; internal: the archive makes a planned row present | `missing_files` | `TR`: create `test_new_row_missing_file`, update `test_changed_file_cell`, replace `test_draft_made_present`, delete `test_deleted_page`, internal `test_flip_without_file` |
| INV-5 | When `check-records` passes and a planned or present record exists, the architecture page exists and its read-back record names a listed reader and the current state of every table | state | holds: Ana read DR-1 "Fast"; breaks: DR-1 becomes "Faster" | create: a planned row added; update: a cell changed; replace: the record file overwritten; delete: the page, the record file, a row or a reader removed; bulk or import: none; internal: the archive flip | `check_page.py` | `TPG`: create `test_new_planned_row`, update `test_changed_cell`, replace `test_malformed_record`, delete `test_removed_page`, `test_removed_record`, `test_removed_row`, `test_removed_reader`, internal `test_flip_keeps_the_reading` |
| INV-6 | The lane runs a check exactly when the project's `CHECKS` holds it and the registry cites it | state | holds: `check-models` in both; breaks: `lint` run, or `check-specs` left out | create: a registry row added; update: `CHECKS` changed; replace: none; delete: a citing row removed; bulk or import: none; internal: none | `artefact_checks.py` | `tests/test_artefact_checks.py`: `test_lane_is_the_intersection`, one property over all three |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A table, the read-back record or `readers.txt` is not UTF-8 | `SetupError` | one line on stderr, exit 2 |
| A file is named by a cell the schema rejected | `failed` holds the field | the schema's line only |
| A contract's file is git-ignored | present locally, absent in CI | the lane fails, `does not exist`; commit it |
| `READER` empty or not on the list | `unlisted_readers` | one line, exit 1, nothing written |
| Two branches each record a reading | git conflict on line 1, or a state neither read | read the merged page, `make page-read` again |
| `quality-fetch` cannot download in CI | its own line | the lane fails; run it again |
| The registry cites an unknown tier id | `artefact_checks.py` | exit 2, the id named |
| A project takes the new scripts and `assurance-tiers.tsv`, not the `Makefile` lines | `check-profile`: `check-models` missing from `CHECKS` | fails; the owner follows the CHANGELOG (task 6.4) |

## Risks / Trade-offs

- **RISK-1** The page's reading is recorded without reading. Likely, medium. Accepted: D-6, last lines.
- **RISK-2** Every change that adds planned rows asks for a reading, stops an unattended lead that has
  none, and conflicts with a parallel one. Likely, medium. Accepted: the design did change. Mitigated:
  the person who reads the rows back while shaping reads the page in the same sitting (task 6.4).
- **RISK-3** The lane passes because it ran nothing. Possible, high. Mitigated by D-7's exits, INV-1, INV-6.
- **RISK-4** A fresh scaffold's lane is red until a release holds `records.yaml`: the pinned v4.6.0 has
  none. Certain before the release, medium. Mitigated: the release step raises the pin.
- **RISK-5** Existing projects fail on first adoption. Likely, medium. Mitigated by the list in task 6.4;
  `make check-setup` compares pins, files and scripts, not targets, `CHECKS` or the workflow.
- **RISK-6** The generated bytes change with a LinkML upgrade, or vary on a schema larger than the two
  probed. Possible, medium. Mitigated by the exact pin; the second is not tested.
- **RISK-7** A new derived file with no check of its own gets no row. Possible, low. Accepted: no script
  can tell that a target derives an artefact; the review of the change looks.

## Open Questions

None. The owner answered OQ-1 to OQ-8; their options and reasons are in `inputs/qa.md#round-2-open`. What
he was never asked stays assumed: `inputs/qa.md#never-asked-still-assumed`.
