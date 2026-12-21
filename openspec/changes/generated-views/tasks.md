> Derives from: `generated-views` (proposal.md)

Impact, 2026-12-20: no GitNexus run, index stale; new scripts have no caller. Text search: `Makefile.tmpl` `check-architecture`, `build-docs`; `scaffold.sh` renders. `QT` is `skills/project-setup/assets/templates`; `TPT`
`tests/test_project_setup_templates.py`; `F` `tests/fixtures/sample-project`; `E` `F/architecture/modules/architecture/examples`. Each task: test, red, edit.

## 1. Stage 1: the generated import contracts

- [ ] 1.1 Render the contracts from the rows · D-1 · D-2 · INV-1 · small 70
  Files: `tests/test_derive_importlinter.py`, `QT/quality/derive_importlinter.py`
  Steps: rows as test constants, the worked example plus a draft `C-5`; `test_render_worked_example`,
  `test_rows_that_reach_the_file`, `test_layers_line_lists_each_kept_row_once` (INV-2),
  `test_render_ignores_row_order` (INV-1). Done when: the four pass.

- [ ] 1.2 Refuse bad rows · D-3 · D-4 · small 35
  Files: `tests/test_derive_importlinter.py`, `QT/quality/derive_importlinter.py`
  Steps: one test per input-error row of the Error matrix, asserting table, record, field, exit code
  and an unchanged `.importlinter`. Done when: all pass.

- [ ] 1.3 Write and check the file · D-4 · small 50
  Files: `tests/test_derive_importlinter.py`, `QT/quality/derive_importlinter.py`
  Steps: `test_no_kept_row_leaves_file`, `test_write_is_silent`, `test_check_fresh_is_silent`,
  `test_check_fails_after_table_edit`, `test_check_fails_after_hand_edit`,
  `test_check_fails_on_marker_without_rows`, `test_write_refuses_hand_file`,
  `test_overwrite_replaces_hand_file`; then `main()`. Done when: all pass.

- [ ] 1.4 Prove the file with import-linter · D-2 · DEC-7 · small 0
  Files: `tests/test_derive_importlinter.py`, `E/components.csv`
  Steps: to F's C-1, C-2 (`architecture-records` 1.3; packages in D-3's form, root `fixture`) add
  C-3 present depending on C-2, its `read_by` a name already on `F/architecture/readers.txt`, and
  C-4 planned by `add-rate-limit`, same reader and a `read_on`; build the package in `tmp_path`, generate, run `lint-imports`,
  `check_contracts.py`: the valid tree (C-3 imports C-2, C-2 imports C-1) exits 0; C-1 importing
  C-3 fails naming `c-1-depends-on`; an unclaimed module fails naming the layers contract. Skip per
  D-8. Done when: they pass on import-linter 2.16 and F's tests still pass.

- [ ] 1.5 Wire the targets, the flip and the scaffold · D-5 · DEC-5 · DEC-6 · small 9
  Files: `QT/root/Makefile.tmpl`, `skills/project-setup/scripts/scaffold.sh`, `TPT`
  Steps: `test_makefile_derives_and_checks_architecture` (`--check` before `lint-imports`;
  `OVERWRITE=1` passes `--overwrite`), `test_records_flip_derives_importlinter` (after
  `flip_records.py`, when `$(COMPONENTS_CSV)` exists), `test_scaffold_renders_derive_script`
  (`CODE=1` only). Done when: the three pass.

## 2. Stage 2: the use case pages

- [ ] 2.1 Prove the copy from a git URL · D-6 · RISK-2 · small 0
  Files: `tests/test_stage_use_cases.py`
  Steps: `test_collector_reads_use_cases`: a `tmp_path` git repository, start paths `docs`,
  `architecture`, a `run.command` copying `architecture/use-cases/a/spec.md`; the source a `file://` URL;
  assert the page. Skip per D-8. Done when: it passes, not skipped.

- [ ] 2.2 Write the copy step · D-6 · DEC-2 · small 40
  Files: `tests/test_stage_use_cases.py`, `QT/docs/stage_use_cases.py`
  Steps: `test_two_files_two_pages` (pages byte-equal to sources, nav, `antora.yml` = D-6's `nav:`; two rows naming
  one file give one page), `test_absent_table_leaves_out_empty`, `test_one_page_per_use_case`
  (INV-3), `test_bad_file_path_exits_1`, `test_present_row_without_file_exits_1`.
  Done when: all pass.

- [ ] 2.3 Add the collector to the docs package and local playbook · D-7 · small 3
  Files: `QT/docs/package.json.tmpl`, `QT/docs/antora-playbook.local.yml.tmpl`, `TPT`
  Steps: `test_docs_package_pins_collector`, `test_local_playbook_requires_collector`. Done when: both pass.

- [ ] 2.4 Add the collector to the production playbook and the descriptor · D-7 · small 6
  Files: `QT/docs/antora-playbook.yml.tmpl`, `QT/architecture/antora.yml`, `TPT`
  Steps: `test_playbook_requires_collector`, `test_architecture_descriptor_runs_copy_step`.
  Done when: both pass.

- [ ] 2.5 Fail the docs build on a warning; render the copy step · D-7 · DEC-9 · small 3
  Files: `QT/root/Makefile.tmpl`, `skills/project-setup/scripts/scaffold.sh`, `TPT`
  Steps: `test_build_docs_fails_on_warning`, `test_scaffold_renders_copy_step` (`WITH_DOCS=1`
  only). Done when: both pass.

- [ ] 2.6 Build the fixture site · D-8 · RISK-2 · small 0
  Files: `tests/test_stage_use_cases.py`
  Steps: `test_site_shows_each_use_case`: a `tmp_path` git repository with D-7's files from
  constants, `E/use-cases.csv` and the files its rows name, the source a `file://` URL; build
  through `npx`; assert one page per distinct file, each `<h1>` and nav text its first heading;
  then a header-only table builds with none. Skip per D-8. Done when: it passes, not skipped, in
  the stage check.

- [ ] 2.7 Prove a removed use case still linked fails · DEC-9 · small 0
  Files: `tests/test_stage_use_cases.py`
  Steps: `test_removed_linked_use_case_fails`: 2.6's site, a page linking one use case, that row and
  file removed; assert a non-zero exit naming the xref. Done when: it passes.

- [ ] 2.8 State the rule in the use case templates · DEC-3 · small 2
  Files: `skills/architecture/assets/use-case-template-white.md`, `use-case-template-blue.md`,
  `tests/test_stage_use_cases.py`
  Steps: `test_templates_state_the_raw_constructs_rule` (DEC-3's "no Markdown links, tables or HTML comments; cite identifiers"; no `](`, `|---` or
  `<!--` in either); the line goes in each Purpose placeholder. Done when: it passes.

- [ ] 2.9 Make the two prose edits · D-9 · DEC-6 · DEC-10 · small 0
  Files: `skills/project-setup/references/architecture-guardrails.md`, `tests/test_derive_importlinter.py`,
  `skills/spec-stewardship/SKILL.md`
  Steps: `test_guardrails_names_the_generator`; *Records at archive* names `.importlinter` in a
  `components.csv` flip's decision line. Cut: in `spec-stewardship`, "; archive blocks on invalid
  deltas" (said in the lifecycle block); in the guardrails' grooming, "drop optional names that
  now exist, add contracts for new components" (the generator does it). Keep: *When to add tiers*; the paragraph "The gotcha: a `layers` tier contract".
  Done when: it passes, neither file grows, `make lint` passes.

- [ ] 2.10 Write the changelog line and validate · DEC-7 · small 2
  Files: `CHANGELOG.md`
  Steps: one user-language line under `## [Unreleased]`. Done when: `make validate` is green.

## Roadmap

- [ ] 1.1
- [ ] 1.2
- [ ] 1.3
- [ ] 1.4
- [ ] 1.5
- [ ] 2.1
- [ ] 2.2
- [ ] 2.3
- [ ] 2.4
- [ ] 2.5
- [ ] 2.6
- [ ] 2.7
- [ ] 2.8
- [ ] 2.9
- [ ] 2.10

## Verification

Every task's tests and `make validate` pass.
