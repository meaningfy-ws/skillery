> Derives from: `generated-views` EPIC (`proposal.md`)

`QT` = `skills/project-setup/assets/templates`; `MK` = `QT/root/Makefile.tmpl`; `SC` =
`skills/project-setup/scripts/scaffold.sh`; `C` =
`QT/architecture/modules/architecture/examples/artefacts.csv`; `F` = `tests/fixtures/sample-project`; `TPT` =
`tests/test_project_setup_templates.py`; `TD`, `TS`, `TQ` = `tests/test_derive_importlinter.py`,
`tests/test_stage_use_cases.py`, `tests/test_record_queries.py`; CASES =
`evidence/contract-cases.md`; UCR, SRC, COV, PD, GOV: `design.md#what-this-change-relies-on`. In each task the named
tests are written first and seen red; it is done when they pass and the other tests still do. One that
edits `skills/` ends with `make bundles` (generated: `bundles/`, `quality/setup-manifest.json`).
Riskiest: 1.5, 2.6.

Impact, 2026-12-22: no task edits an indexed symbol (new scripts, templates, shell, Markdown, tests),
so there are no `impact` lines.

## 1. The generated import contracts

- [x] 1.1 Render the contracts from the rows · D-1 · D-2 · DEC-4 · small 95
  Relies on: SRC "Planned beside present"
  Files: `QT/quality/derive_importlinter.py`, `TD`
  Steps: `test_render_whole_text` compares CASES' table and text; `test_domain_ban_is_whole`: the
  modules equal those of `QT/root/dot-importlinter.tmpl`; `test_render_ignores_row_order`;
  `test_layers_line_names_each_kept_row_once` (INV-2).
  Done when: also `check_contracts.py` exits 0 on the text.
- [x] 1.2 Refuse bad rows · D-3 · small 35
  Files: `QT/quality/derive_importlinter.py`, `TD`
  Steps: `test_bad_rows`, one case per row of CASES, *Input errors*, asserts id and field;
  `test_accepted_rows`: an empty `package`, two present rows on one, a `depends_on` on a draft row.
- [x] 1.3 Write and check the file · D-4 · DEC-5 · small 55
  Files: `QT/quality/derive_importlinter.py`, `TD`
  Steps: `test_modes`, one case per cell of D-4's table and one for `--if-generated` on a file with the
  marker: exit code, line, the file's bytes before and after;
  `test_check_passes_only_on_the_rendered_text` (INV-1); `test_hand_written_file_is_kept` (INV-4).
- [x] 1.4 Wire the targets and the scaffold · D-5 · DEC-5 · small 9
  Files: `MK`, `SC`, `TPT`
  Steps: in a product scaffold with a stub `uv` that prints its arguments,
  `test_check_architecture_reads_the_table`: after `make architecture-derive OVERWRITE=1` the check
  reaches `lint-imports`; after a row is added, and after a line of the file is edited, it fails with the
  stale line and never prints `lint-imports`. `test_only_overwrite_1_replaces_a_hand_written_file`:
  `OVERWRITE` unset, `0`, `no`, and `yes` from the environment: exit not 0, the file unchanged.
  `test_derive_is_silent_without_rows`. `test_library_holds_the_script`.
- [x] 1.5 Prove the contracts with import-linter · D-1 · D-2 · D-8 · DEC-7 · DEC-8 · small 1
  Files: `TD`, `requirements-quality.txt`, `.github/workflows/validate.yml`
  Steps: `import-linter==2.16` in both files; `test_contracts_on_a_scaffold`, the 33 cases of CASES,
  each with `make architecture-derive OVERWRITE=1` and `make check-architecture`, D-8's stub `uv`.
  Done when: also none is skipped.
- [x] 1.6 Derive after the archive flip · D-5 · DEC-6 · small 2
  Relies on: SRC "`make records-flip CHANGE=<id>`"
  Files: `MK`, `TPT`
  Steps: `test_records_flip_derives`: C-1 present, C-2 planned by `add-billing`, the file derived, the
  change's folder in `openspec/changes/archive/2026-12-22-add-billing/`; before the flip the layers
  line holds `(billing)`, after `make records-flip CHANGE=add-billing` `billing`, and the check is not
  stale. `test_records_flip_keeps_a_hand_written_file`: exit 0, the row present, the file unchanged;
  then `make check-architecture` prints the hand-written line. `test_records_flip_in_a_doc_only_project`:
  exit 0, the row present, no script, no `.importlinter`.
  Keep: the flip's own output and exit codes.

## 2. The use case pages

- [x] 2.1 Write the copy step · D-6 · DEC-2 · small 55
  Relies on: UCR "Use case file"
  Files: `QT/docs/stage_use_cases.py`, `TS`
  Steps: `test_pages_and_navigation` (two files, three rows: two pages byte-equal to their sources,
  the navigation text exact, no `antora.yml`); `test_no_rows` (table absent, then header only: an
  empty navigation file, no page); `test_refusals` (exit 1: a path of another form, `../` included; a
  present row's missing file; a table with `;` separators; exit 2: a table not UTF-8);
  `test_byte_order_mark_is_read`; `test_planned_file_missing_is_skipped`;
  `test_pages_match_the_table` (INV-3).
- [x] 2.2 Add the collector to the package and the local playbook · D-7 · small 2
  Files: `QT/docs/package.json.tmpl`, `QT/docs/antora-playbook.local.yml.tmpl`, `TPT`
  Steps: `test_docs_package_pins_the_collector` (`1.0.3`, exact); `test_local_playbook_requires_the_collector`
  parses the YAML.
- [x] 2.3 Add it to the remote playbook, and the install to the workflow · D-7 · DEC-2 · small 4
  Files: `QT/docs/antora-playbook.yml.tmpl`, `QT/ci/docs.yaml.tmpl`, `TPT`
  Steps: `test_playbook_requires_the_collector`; `test_docs_workflow_installs_before_it_builds`: among
  the job's `run` steps `make install-antora` stands before `make build-docs`.
- [x] 2.4 Run the copy step from the descriptor · D-7 · DEC-2 · small 9
  Files: `QT/docs/antora.yml.tmpl`, `SC`, `TPT`
  Steps: `test_descriptor_runs_the_copy_step`: a scaffold with one use case row and file; run the
  command its `docs/antora.yml` holds, in the project's root; each `nav` entry exists under `docs/` or
  under the descriptor's `scan.dir`, and the page is there; `--no-docs` has no script.
  Keep: the first `nav` entry.
- [x] 2.5 Fail the docs build on a warning · D-7 · DEC-9 · small 1
  Files: `MK`, `TPT`
  Steps: `test_build_docs_fails_on_a_warning`: a stub `npx` records its arguments, among them
  `--log-failure-level=warn`, and `make build-docs` fails when the stub does.
- [x] 2.6 Build the site of a scaffolded project · D-7 · D-8 · small 0
  Relies on: UCR "Use case file", UCR "Fixture"
  Files: `TS`
  Steps: `test_site_shows_each_use_case`: a scaffold in a git repository with one commit, given `F`'s
  `use-cases.csv` and use case files; `make install-antora`, `make build-docs`; one page per distinct
  existing `file`, each `<h1>` and navigation text its first heading, and "Getting Started" still in the
  navigation (probe 12). Then a header-only table: the build passes with no use case page.
  Done when: `RUN_ANTORA=1 pytest tests/test_stage_use_cases.py -rs` shows it passed, not skipped.
- [x] 2.7 Prove that a broken link and a broken include fail · D-7 · DEC-9 · small 0
  Files: `TS`
  Steps: `test_link_to_a_removed_use_case_fails`: on 2.6's site a page links one use case and the build
  passes; its rows and file are removed; `make build-docs` fails and names the link.
  `test_missing_included_table_fails`: `drivers.csv` with its header only: the build passes; the file
  removed: it fails and names `example$drivers.csv`.
  Done when: as 2.6.
- [x] 2.8 State the rule in the use case templates · D-9 · DEC-3 · small 2
  Relies on: UCR "Templates"
  Files: `skills/architecture/assets/use-case-template-white.md`,
  `skills/architecture/assets/use-case-template-blue.md`, `TS`
  Steps: `test_templates_state_the_rule`, one case per file: D-9's words in the place D-9 names.
  Keep: `tests/test_use_case_form.py` and `tests/test_use_case_spec.py` pass.

## 3. The queries

- [x] 3.1 Ask for the gaps · D-10 · DEC-11 · small 14
  Files: `QT/quality/records-unshaped-decisions.rq`, `QT/quality/records-unrefined-use-cases.rq`, `TQ`
  Steps: both run the query file on a rendered copy of `F`. `test_unshaped_decisions`: with ADR-0002
  seeded the answer is exactly ADR-0002; a draft driver shaping it changes nothing, a planned one empties
  it. `test_unrefined_use_cases`: the same with UC-W2 and a Blue row.
- [x] 3.2 Ask for the relations · D-10 · DEC-11 · small 12
  Files: `QT/quality/records-dependent-components.rq`, `QT/quality/records-superseded-decisions.rq`, `TQ`
  Steps: `test_dependent_components`: C-3 seeded on C-2; the pairs are exactly C-1 C-2, C-1 C-3,
  C-2 C-3; `test_superseded_decisions`: ADR-0002 supersedes ADR-0001; the answer is exactly ADR-0001.
  In both, a draft and a planned row with the same relation change nothing.
- [x] 3.3 Ask for the missing guards and mitigations · D-10 · DEC-11 · small 14
  Relies on: COV `guarded_by`, `mitigated_by`, `kind`
  Files: `QT/quality/records-unguarded-contracts.rq`, `QT/quality/records-unmitigated-threats.rq`, `TQ`
  Steps: `test_unguarded_contracts`: with CT-1's cell emptied the answer is exactly CT-1; a draft rule in
  the cell changes nothing, a planned one empties the answer. `test_unmitigated_threats`: RK-2 a threat,
  RK-3 a debt, RK-4 a risk, each present with no `mitigated_by`: the answer is exactly RK-2; a draft
  rule changes nothing, a planned one empties it.
- [x] 3.4 Ask for the use cases no screen serves · D-10 · DEC-11 · small 7
  Relies on: PD "The screen kind"
  Files: `QT/quality/records-unserved-use-cases.rq`, `TQ`
  Steps: `test_unserved_use_cases`: one planned screen serves UC-B1.1 and UC-W2 is seeded: the answer is
  exactly UC-W2; a draft screen serving it changes nothing, a planned one empties the answer.
- [x] 3.5 Install the queries · D-10 · DEC-11 · small 6
  Files: `SC`, `TPT`, `TQ`
  Steps: `test_queries_installed`: a product and a library scaffold hold the seven files, equal to the
  templates. `test_installed_query_runs`: a product scaffold given `F`'s `architecture/` with ADR-0002
  seeded, `quality/` copied to `.quality/` and the Makefile's `QUALITY_VERSION` in `.quality/.version`
  (so nothing is fetched); each file's line 2 is run with D-8's stub `uv`; exit 0, and the answer of
  `records-unshaped-decisions.rq` is ADR-0002.

## 4. The prose

- [x] 4.1 Name the generator in the guardrails · D-9 · DEC-10 · small 0
  Files: `skills/project-setup/references/architecture-guardrails.md`, `TD`
  Steps: `test_guardrails_name_the_generator`: `components.csv`, `make architecture-derive` and
  `depends_on` stand before *When to add tiers*; D-9's cut words are gone.
  Done when: also the file has no more bytes than before, and `make lint` passes.
- [x] 4.2 Name `.importlinter` at the archive · D-9 · DEC-6 · DEC-10 · small 0
  Relies on: SRC "Archive passage", SRC "Lines of an archived change"
  Files: `skills/spec-stewardship/SKILL.md`, `TD`
  Steps: `test_archive_step_names_the_contracts`: the bullet *Records at archive* holds
  `components.csv` and `.importlinter`; D-9's cut words are gone.
  Keep: the order of the archive steps. Done when: as 4.1.
- [x] 4.3 Write the changelog and the how-to · DEC-7 · DEC-11 · small 0
  Files: `CHANGELOG.md`, `docs/development/architecture-records.md`
  Steps: under `## [Unreleased]`, Added, what an existing project copies: in its Makefile the
  `architecture-derive` target, the `--check` line of `check-architecture`, the last line of
  `records-flip` and the flag of `build-docs`; each docs and workflow file of D-7, `docs/stage_use_cases.py`
  included, else the docs build fails with the new descriptor (D-15); the script and the seven
  queries, with the last row of the error matrix; the two rows of D-11; that a page including an absent
  table now fails the build; and what to do with a hand-written `.importlinter`. In the how-to, after
  "which drivers shape no decision?", the seven files and D-10's command.
  Done when: `make validate` is green.
- [x] 4.4 Register the derived files · D-11 · DEC-12 · small 2
  Relies on: GOV "The registry", GOV "The lint and the overview"
  Wait: until `artefact-governance` stage 4 is merged into `develop`; if it is not, stop under `## Open`.
  Files: `C`, `docs/development/architecture-artefacts.md` (generated), `TD`
  Steps: `test_registry_names_the_derived_files`: `layer-contract` is derived from `components` by
  `architecture-derive`, `use-case-pages` from `use-cases` and `use-case-files` by `build-docs`; then
  `make artefact-overview`.
  Done when: also `make artefact-overview` leaves no difference and `test_registry_has_no_problem` passes.

## Roadmap

Stages 1 to 3 do not depend on each other; stage 4 is last. In a stage, in order.

## Verification

`make validate` green; `RUN_ANTORA=1 pytest tests/test_stage_use_cases.py -rs` with nothing skipped;
the Success measure: (a) 2.6; (b) 1.5 (cases 7 and 9), 1.4 twice; (c) 3.1 to 3.4.
