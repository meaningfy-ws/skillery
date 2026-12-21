> Derives from: `architecture-records` EPIC (`proposal.md`)

Impact: no task edits an indexed symbol;
`gitnexus query` on `scaffold.sh` returned no symbol of it, so no `impact` lines apply. Paths: `T`
is `skills/project-setup/assets/templates`, `A` is `T/architecture/modules/architecture`, `F` is
`tests/fixtures/sample-project`, `E` is `F/architecture/modules/architecture/examples`.
`linkml-validate` runs as `uv run --with linkml==1.12.1`, on the schema only: its CSV loader
rejects list cells, so rows are proven through `load_rows` in group 2. `small <n>`: estimated added
lines outside tests and docs.

## 0. Spike

- [x] 0.1 Records to Turtle · D-13 · DEC-16 · RISK-9 · small 0
  Files: `evidence/spike.md`, `evidence/decisions-log.md`
  Steps: in `/tmp`, a schema with Driver and Decision (`shapes` multivalued, range Decision), two
  rows each, loaded as D-1 says into a `Records` instance; `rdflib_dumper` to Turtle; rdflib parses
  it and a SPARQL query lists the driver that shapes no decision. Keep: nothing in the repository
  but the evidence. Fails when: the dumper raises, the parsed graph lacks one `shapes` triple per id
  with the target IRI `<base-iri><id>`, or the query returns other than the one driver. Done when:
  the verdict, the dumper or D-13's fallback, is logged.

## 1. Schema and the sample project

- [x] 1.1 Write the schema core and the Driver class · D-3 · DEC-2 · DEC-3 · DEC-9 · DEC-10 · small 80
  Files: `quality/architecture-records/records.yaml`, `quality/README.md`, `E/drivers.csv`
  Steps: first a valid `drivers.csv`: DR-1 draft with no reader, DR-3 to DR-7 present with a
  reader, DR-2 and a second DR-7 planned by `add-rate-limit`, with a reader; `shapes` is
  ADR-0001 for DR-2 and empty for DR-1, DR-3 to DR-6 and both DR-7 rows; `confirmation_strength`
  DR-6 `reviewed`, the rest `checked`. Then the schema's `id` (DEC-9), the abstract record (DEC-10
  slots, D-3's two class rules), Driver with D-3's id pattern and the `Records` tree root; the
  README row. Keep: every other `quality/` file. Done when: `linkml-validate
  quality/architecture-records/records.yaml` (no `-s`: the schema against the metamodel) reports
  no issues and `make lint` passes.
- [x] 1.2 Add Decision and UseCase · D-3 · DEC-2 · DEC-3 · DEC-13 · INV-8 · small 45
  Files: `records.yaml`, `E/decisions.csv`, `E/use-cases.csv`
  Steps: valid rows first (ADR-0001 present; UC-W1 and UC-B1.1, both with `file`
  `architecture/use-cases/process-request/spec.md`, UC-B1.1 `refines` UC-W1); then the classes.
  Later EPICs extend `F` (the use case file comes with `use-case-requirements`). `refines` with
  D-3's item pattern and UseCase class rule. Keep: Driver.
  Done when: as 1.1's `linkml-validate`.
- [x] 1.3 Add Contract and Component · D-3 · DEC-2 · DEC-3 · small 35
  Files: `records.yaml`, `E/contracts.csv`, `E/components.csv`
  Steps: valid rows first (CT-1; C-1, C-2 depending on C-1); then the classes.
  Keep: the classes of 1.1 and 1.2. Done when: as 1.2.
- [x] 1.4 Add Risk and CrossCuttingRule · D-3 · DEC-2 · DEC-3 · small 30
  Files: `records.yaml`, `E/risks.csv`, `E/rules.csv`
  Steps: valid rows first (RK-1, XC-1); then the classes.
  Keep: the other classes. Done when: as 1.2.

## 2. Check

- [x] 2.1 Install LinkML in CI · D-10 · DEC-13 · RISK-7 · small 2
  Files: `.github/workflows/validate.yml`
  Steps: add `linkml==1.12.1` to the `pip install` line; the comment above it names the reasoning
  engines alone as not installed. Keep: every other step. Done when: `grep -c "linkml==1.12.1"
  .github/workflows/validate.yml` gives 1 and the pull request's `validate` job is green.
- [x] 2.2 Validate rows against the schema · D-1 · D-2 · D-4 · D-5 · D-9 · DEC-7 · INV-3 · small 100
  Files: `tests/test_check_records.py`, `T/quality/check_records.py`
  Steps: tests first, failing, run on
  `F/architecture`: `test_valid_set_passes` (silent, exit 0, DR-7 present and planned); no folder exit 0; header-only table exit 0; the valid
  set copied to `tmp_path` with one row changed for no title (DR-3), status `done` (DR-4),
  `test_planned_without_change_fails` (DR-5), no `confirmation` (DR-6), UC-W1's `file` =
  `docs/use-cases/x.md`, an extra cell, an unknown column `colour` (one line, field `colour`), an
  empty and a repeated header cell; `test_present_without_reader_fails` (DR-3's reader removed);
  `test_appended_planned_without_change_fails` (a DR-8 row appended, planned, with a reader, no
  `realised_by`); schema missing exit 2; a non-UTF-8 table exit 2; LinkML missing exit 2 (script run with `python -S`). Then the
  script, algorithm steps 1 and 2. Keep: no field rule in Python; no skip marker. Done when: the
  tests pass with LinkML installed, and CI's `validate` job reports them passed, none skipped.
- [x] 2.3 Check ids and references · D-3 · D-4 · D-11 · DEC-14 · INV-1 · INV-2 · INV-8 · small 45
  Files: `tests/test_check_records.py`, `T/quality/check_records.py`
  Steps: tests first, on changed copies as in 2.2: `test_duplicate_id_fails` (a second draft
  `DR-1` appended), `test_white_row_refines_fails` (a UC-W2 row appended refining UC-W1: one line,
  UC-W2, `refines`), `test_refines_blue_target_fails` (UC-B1.1's `refines` = `UC-W1 UC-B1.1`: one
  line, UC-B1.1, `refines`), `test_second_present_row_fails` (a third `DR-7`,
  present), `test_status_flip_duplicate_fails` (the planned `DR-7` set present),
  `test_dangling_reference_fails` (a DR-9 row appended, citing ADR-0099),
  `test_deleted_target_fails` (ADR-0001's row removed), `test_missing_target_table_fails`
  (`decisions.csv` removed: one line, DR-2, `shapes`), `test_wrong_target_kind_fails` (DR-2's
  `shapes` = `C-1`, one line); then steps 3 and 4. Keep: 2.2's tests green, `test_valid_set_passes`
  among them. Done when: they pass.
- [x] 2.4 Guard the one schema file · DEC-9 · INV-5 · small 15
  Files: `tests/test_check_records.py`
  Steps: `test_one_schema_file`: `git ls-files '*records.yaml'` lists only
  `quality/architecture-records/records.yaml`. Keep: no LinkML import. Done when: it passes.
- [x] 2.5 Check readers against the list · D-12 · DEC-15 · INV-6 · small 25
  Files: `F/architecture/readers.txt`, `tests/test_check_records.py`, `T/quality/check_records.py`
  Steps: first the list, naming each reader of the fixture rows; tests first:
  `test_reader_not_on_list_fails` (DR-3's `read_by` becomes `epic-planner`),
  `test_appended_row_unknown_reader_fails` (a DR-8 row appended, present, read by `Nobody Listed`),
  `test_reader_removed_from_list_fails` (DR-3's reader's line deleted),
  `test_no_readers_list_fails` (list removed: one line per row with a `read_by`),
  `test_unreadable_readers_list_exits_2` (a non-UTF-8 `readers.txt`: one line, exit 2); then step 5.
  Keep: 2.2 and 2.3 green. Done when: `proposal.md#success-measure`'s seven cases give 7 of 7.
- [x] 2.6 Render the records as RDF · D-13 · DEC-16 · INV-7 · small 60
  Files: `tests/test_render_records.py`, `T/quality/render_records.py`
  Steps: tests first, on `F/architecture`, base IRI `https://example.org/sample/architecture/`:
  `test_rdf_answers_driver_without_decision` (rdflib parses the output; a SPARQL query for drivers
  with no `shapes` returns the ids whose `shapes` cell is empty in `E/drivers.csv`; DR-2's `shapes`
  object is `<https://example.org/sample/architecture/ADR-0001>`); `test_rdf_one_node_per_id` (DR-7
  once, status present); `test_rdf_planned_row_alone` (DR-7's present row removed: DR-7 once,
  planned); a copy failing the check exits 1 and writes nothing; exit 2 and no file under
  `python -S` and for an `<out.ttl>` in a missing folder; `test_rdf_unreadable_table_exits_2` (a
  non-UTF-8 `drivers.csv`: exit 2, no file). Then the script, by spike 0.1's verdict.
  Keep: 2.2 to 2.5 green. Done when: the tests pass in CI, none skipped.

## 3. Templates and wiring

- [x] 3.1 Render the source folder and the script · D-5 · D-6 · DEC-1 · small 25
  Files: `tests/test_project_setup_templates.py`, `skills/project-setup/scripts/scaffold.sh`,
  `T/architecture/antora.yml`
  Steps: tests first: a Standard scaffold has `architecture/antora.yml` with `docs/antora.yml`'s
  `name` and `version`, and `scripts/quality/check_records.py` and `render_records.py`; a Standard
  `--no-docs` scaffold has `architecture/`, a Script scaffold with docs has `architecture/`, a Script `--no-docs` one has none and
  `scripts/quality/check_records.py architecture` with this repository's `records.yaml`, run in it,
  prints nothing and exits 0. Then the descriptor, exactly `name: <<PROJECT_SLUG>>` and `version: '~'` (one component, so `xref:architecture:` resolves), the render loop per D-6, the script lines under `CODE=1`.
  Keep: every other pillar's output. Done when: the tests pass.
- [x] 3.2 Ship the drivers and decisions tables · D-7 · DEC-6 · INV-4 · small 25
  Files: `tests/test_check_records.py`, `A/examples/drivers.csv`, `A/examples/decisions.csv`
  Steps: tests first: `test_template_headers_match_schema`, and the check on a Standard scaffold's
  rendered `architecture/` is silent; then the two rows with D-7's cells, word for word.
  Keep: no other table and no `readers.txt` ships. Done when: both tests pass.
- [x] 3.3 Move the index page and ADR-0001 · D-7 · D-8 · DEC-1 · DEC-6 · small 60
  Files: `A/pages/index.adoc`, `A/pages/decisions/adr-0001-record-architecture-decisions.adoc`,
  `tests/test_project_setup_templates.py`
  Steps: test first: no scaffolded page under `docs/modules/ROOT/pages/architecture/` or `adr/`; the
  index includes `example$drivers.csv` and `example$decisions.csv`; ADR-0001 has no status table.
  Then `git mv` both; typed tables become includes; drop the status line; xrefs follow D-8;
  ADR-0001 names its new folder and its row. Keep: the other sections. Done when: the test passes and `grep -n
  "xref:requirements/\|xref:adr/" A/pages/index.adoc` prints nothing.
- [ ] 3.4 Relink nav, home and requirements · D-8 · DEC-1 · small 10
  Files: `T/docs/modules/ROOT/nav.adoc`, `T/docs/modules/ROOT/pages/index.adoc`,
  `T/docs/modules/ROOT/pages/requirements/index.adoc`
  Steps: replace each xref per D-8. Keep: link text. Done when: none of the three contains
  `xref:architecture/` or `xref:adr/`.
- [ ] 3.5 Relink the tutorial and the how-to · D-8 · DEC-1 · small 4
  Files: `T/docs/modules/ROOT/pages/tutorials/getting-started.adoc`,
  `T/docs/modules/ROOT/pages/how-to/example-how-to.adoc`
  Steps: replace the xrefs. Keep: link text. Done when: `grep -rn "xref:architecture/\|xref:adr/"
  T/docs` prints nothing.
- [ ] 3.6 Add the second start path · D-8 · DEC-1 · small 6
  Files: `T/docs/antora-playbook.yml.tmpl`, `T/docs/antora-playbook.local.yml.tmpl`,
  `T/ci/docs.yaml.tmpl`
  Steps: `start_path: docs` becomes `start_paths: [docs, architecture]`; the path filter adds
  `architecture/**`. Keep: the url lines, other triggers. Done when: `grep -c "start_paths: \[docs,
  architecture\]"` gives 1 in each playbook and `grep -c "architecture/\*\*"` gives 1 in the workflow.
- [ ] 3.7 Register the check · D-5 · D-13 · DEC-7 · small 25
  Files: `skills/assurance-profile/assets/tiers.tsv`, `T/root/Makefile.tmpl`,
  `tests/test_project_setup_templates.py`
  Steps: test first: a Script scaffold's Makefile has `check-records` in neither `CHECKS` nor
  `ADVISORY`, a Standard one in `CHECKS`, and both define it and `records-rdf`. Then the row `records`, `make`, `check-records`, `off`, `enforced`, `enforced`, `Architecture
  records against their schema` (tab-separated); `check-records` per D-5, `RECORDS_BASE` and
  `records-rdf` as D-13's block. Keep: the other rows' order. Done when:
  `tests/test_assurance_profile.py` and `tests/test_project_setup_templates.py` pass.

## 4. Skills and docs

- [ ] 4.1 Name the records in `architecture` · DEC-4 · DEC-11 · DEC-15 · small 15
  Files: `skills/architecture/SKILL.md`, `skills/architecture/references/architecture-index-page.md`,
  `CHANGELOG.md`
  Steps: measure the skill's total; add one rule (records are rows of the `architecture/` tables
  under `quality/architecture-records/records.yaml`, checked by `make check-records`; `read_by` is a
  person on `architecture/readers.txt`, never an agent; an Enterprise Architect model is a view of
  them); cut the reference's typed drivers and decisions tables for a pointer to the template's
  includes; fix its path to `architecture/modules/architecture/pages/`; one `[Unreleased]` line.
  Keep: every rule; no "source folder", "generated from" or "flips at archive". Done when: total
  at most 24,536 bytes, `grep -c "make check-records"` and `grep -c "Enterprise Architect"` on
  `skills/architecture/SKILL.md` each give at least 1 (both 0 on 2026-12-21; the spec's "The
  skill names the source"), and `make lint` passes.
- [ ] 4.2 Edit the `architecture` row of the table of homes · DEC-11 · small 5
  Files: `skills/living-specification/SKILL.md`
  Steps: `wc -c` the body; in *Homes today*, the `architecture` row names the seven table kinds as
  record tables checked by `make check-records`, no folder path (the owning skill holds it); in
  Common mistakes, the read-back-field line excepts a record row's `read_by` and `read_on`; the
  row's dropped folder paths pay for it, never a rule.
  Keep: the other rows; present-tense homes only. Done when: the body is at most 6,144 bytes and
  not above its start, `grep -nE "source folder|generated from|flips? at archive"` prints nothing,
  and `make lint` passes.

## 5. Acceptance

- [ ] 5.1 Run the demo · DEC-6 · DEC-13 · small 0
  Files: `tests/manual/architecture-records.feature` (from `features/`), `evidence/acceptance.md`,
  `evidence/decisions-log.md`
  Steps: copy the `@manual` feature to `tests/manual/`; run its scenarios: scaffold a Standard sample `s` in `/tmp`; build its site with Antora 3.1 and
  `--log-failure-level=warn`; in `s`, with `R` this repository's `quality/architecture-records/records.yaml`
  (the scaffold's pin predates it; `QUALITY_DIR` is never pointed at the repository), run
  `uv run python scripts/quality/check_records.py architecture R` (silent), add a driver citing
  `ADR-0099` (one line); remove it, run `mkdir -p build` and `uv run python
  scripts/quality/render_records.py architecture R https://example.org/s/architecture/
  build/architecture.ttl`, then 2.6's query; link the pull request's `validate` run with
  `tests/test_check_records.py` passed at linkml 1.12.1; log `assurance-profile/choose-tier`
  (`tools/scenario_run.py affected`, for `tiers.tsv`) as not run: no spend without the owner's
  dated acceptance.
  Keep: nothing written outside `/tmp` but the evidence and the feature. Done when: each scenario
  is recorded pass in `evidence/acceptance.md` (scenario, pass or fail, date, environment) and the
  owner accepts the demo there.

## Roadmap

- [ ] 0.1 · 1.1 · 1.2 · 1.3 · 1.4 · 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6 · 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 3.6 · 3.7 · 4.1 · 4.2 · 5.1

## Verification

`make validate` and CI green, the seven cases 7 of 7 at linkml 1.12.1, 5.1's site build
warning-free.
