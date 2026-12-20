> Derives from: `generated-views` (proposal.md)

Impact, 2026-12-20: no GitNexus run, index stale; new scripts have no caller. Text search: `Makefile.tmpl` `check-architecture`, `build-docs`; `scaffold.sh` renders. `QT` is `skills/project-setup/assets/templates`; `TPT` is
`tests/test_project_setup_templates.py`.

## 1. Stage 1: the generated import contracts

- [ ] 1.1 Render the contracts from the rows · D-1 · D-2 · INV-1 · small 70
  Files: `tests/test_derive_importlinter.py`, `QT/quality/derive_importlinter.py`,
  `tests/fixtures/generated-views/components.csv`
  Steps: fixture = the worked example plus a draft `C-5`; write `test_render_worked_example`,
  `test_rows_that_reach_the_file`, `test_layers_line_lists_each_kept_row_once` (INV-2),
  `test_render_ignores_row_order` (INV-1); red; write `render`. Keep: no file system read in
  `render`. Done when: the four pass.

- [ ] 1.2 Refuse bad rows · D-3 · D-4 · small 35
  Files: `tests/test_derive_importlinter.py`, `QT/quality/derive_importlinter.py`
  Steps: one test per input-error row of the Error matrix, asserting table, record, field, exit code
  and an unchanged `.importlinter`; red; write the validation.
  Keep: `render` pure. Done when: all pass.

- [ ] 1.3 Write and check the file · D-4 · small 40
  Files: `tests/test_derive_importlinter.py`, `QT/quality/derive_importlinter.py`
  Steps: write `test_no_kept_row_leaves_file`, `test_write_is_silent`, `test_check_fresh_is_silent`,
  `test_check_fails_after_table_edit`, `test_check_fails_after_hand_edit`,
  `test_check_fails_on_marker_without_rows`; red; write `main()`.
  Keep: one `render` for both modes. Done when: all pass.

- [ ] 1.4 Prove the file with import-linter · D-2 · DEC-7 · small 0
  Files: `tests/test_derive_importlinter.py`
  Steps: build a package in `tmp_path` from the fixture's names, generate, run `lint-imports` and
  `check_contracts.py`: valid tree, with the chain `billing` to `orders` to `commons`, exits 0;
  `orders` importing `billing` fails naming `c-1-depends-on`; an unclaimed module fails naming
  the layers contract. Skip per D-8. Done when: they pass on import-linter 2.16.

- [ ] 1.5 Wire the targets, the flip and the scaffold · D-5 · DEC-5 · DEC-6 · small 9
  Files: `QT/root/Makefile.tmpl`, `skills/project-setup/scripts/scaffold.sh`, `TPT`
  Steps: write `test_makefile_derives_and_checks_architecture` (`--check` before `lint-imports`),
  `test_records_flip_derives_importlinter` (after `flip_records.py`, when `$(COMPONENTS_CSV)`
  exists), `test_scaffold_renders_derive_script` (`CODE=1` only); red; edit.
  Keep: the `check_contracts.py` and flip lines. Done when: the three pass.

## 2. Stage 2: the use case pages

- [ ] 2.1 Write the copy step · D-6 · DEC-2 · small 30
  Files: `tests/test_stage_use_cases.py`, `QT/docs/stage_use_cases.py`
  Steps: write `test_two_folders_two_pages` (pages byte-equal to sources, nav, `antora.yml`),
  `test_absent_folder_leaves_out_empty`, `test_one_page_per_use_case` (INV-3),
  `test_bad_folder_name_exits_1`; red; write.
  Keep: the copied text unchanged. Done when: all pass.

- [ ] 2.2 Add the collector to the docs package and local playbook · D-7 · small 3
  Files: `QT/docs/package.json.tmpl`, `QT/docs/antora-playbook.local.yml.tmpl`, `TPT`
  Steps: write `test_docs_package_pins_collector`, `test_local_playbook_requires_collector`; red; edit.
  Keep: the other extensions. Done when: both pass.

- [ ] 2.3 Add the collector to the production playbook and the descriptor · D-7 · small 6
  Files: `QT/docs/antora-playbook.yml.tmpl`, `QT/architecture/antora.yml`, `TPT`
  Steps: write `test_playbook_requires_collector`, `test_architecture_descriptor_runs_copy_step`; red; edit.
  Keep: the descriptor's `name` and `version`. Done when: both pass.

- [ ] 2.4 Fail the docs build on a warning; render the copy step · D-7 · DEC-9 · small 3
  Files: `QT/root/Makefile.tmpl`, `skills/project-setup/scripts/scaffold.sh`, `TPT`
  Steps: write `test_build_docs_fails_on_warning`, `test_scaffold_renders_copy_step` (`WITH_DOCS=1`
  only); red; edit. Keep: 1.5's edits. Done when: both pass.

- [ ] 2.5 Build a fixture site · D-8 · RISK-2 · small 0
  Files: `tests/test_stage_use_cases.py`
  Steps: `test_site_shows_each_use_case`: in `tmp_path` a git repository with D-7's files written
  from constants, two folders copied from `use-case-requirements`'
  `tests/fixtures/use-case-project/use-cases/process-request/spec.md`, the source a `file://` URL;
  build through `npx`; assert two pages, each `<h1>` and nav text the
  file's first heading; then an empty folder builds with none. Skip per D-8. Done when: it passes,
  run not skipped, in the stage check.

- [ ] 2.6 Prove a removed use case still linked fails · DEC-9 · small 0
  Files: `tests/test_stage_use_cases.py`
  Steps: `test_removed_linked_use_case_fails`: 2.5's site, a page linking one use case, that folder
  removed; build at warn level; assert non-zero exit naming the xref. Done when: it passes.

- [ ] 2.7 State the rule in the use case templates · DEC-3 · small 2
  Files: `skills/architecture/assets/use-case-template-white.md`, `use-case-template-blue.md`,
  `tests/test_stage_use_cases.py`
  Steps: write `test_templates_state_the_raw_constructs_rule` (the rule's words; no `](`, `|---` or
  `<!--` in either); red; add the line to each Purpose placeholder.
  Keep: the rest of each template. Done when: the test passes.

- [ ] 2.8 Make the two prose edits · D-9 · DEC-6 · DEC-10 · small 0
  Files: `skills/project-setup/references/architecture-guardrails.md`, `tests/test_derive_importlinter.py`,
  `skills/spec-stewardship/SKILL.md`
  Steps: record both skills' prose bytes; write `test_guardrails_names_the_generator`; red; edit
  both, *Records at archive* naming `.importlinter` in a `components.csv` flip's decision line; cut
  text each skill states twice. Keep: the tiers paragraph, the peer gotcha. Done when: it passes,
  neither skill grows, `make lint` passes.

- [ ] 2.9 Write the changelog line and validate · DEC-7 · small 2
  Files: `CHANGELOG.md`
  Steps: one user-language line under `## [Unreleased]`.
  Done when: `make validate` is green.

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

## Verification

The three test files of the tasks pass, and `make validate`.
