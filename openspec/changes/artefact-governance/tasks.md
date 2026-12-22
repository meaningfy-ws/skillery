> Derives from: `artefact-governance` EPIC (`proposal.md`)

`T` = `skills/project-setup/assets/templates`; `Q` = `T/quality`; `MK` = `T/root/Makefile.tmpl`; `SC` =
`skills/project-setup/scripts/scaffold.sh`; `F` = `tests/fixtures/sample-project`; `TPT` =
`tests/test_project_setup_templates.py`; `U` = `tests/test_artefact_governance_text.py`. In each task the
named tests are written first and seen red; it is done when they pass and the other tests still do. One
that edits `skills/` ends with `make bundles` (generated: `bundles/`, `quality/setup-manifest.json`).
Riskiest: 3.1.

Impact, 2026-12-22, from grep, index stale:
- `check` in `Q/check_records.py`: imported by `Q/render_records.py`; tests `test_check_records.py`,
  `test_render_records.py` and one scaffold test. Task 2.2 adds a call.
- `check` in `Q/project_specs.py`: used only in that file; tests `test_project_specs.py`.
- `requirements`, `inv1_violations`, `inv2_violations`: used only in `tests/test_use_case_form.py`.
- `tiers.tsv`: read by `SC`, `check_profile.py`, `check_setup.py`; tests `test_assurance_profile.py`,
  `test_conformance.py`, `TPT`.
- The workflow globs: `mods/navigator/lib/{phase,modelling-workflow,shaping-workflows}.test.ts`.

## 1. The model targets

- [x] 1.1 Generate and check the model files · D-3 · DEC-5 · small 28
  Files: `MK`, `tests/test_model_targets.py`
  Steps: in a product scaffold with a stub `uv` whose generators print the schema's text, INV-3's five
  tests; `test_states_without_files`, one case per row of D-3's table; `test_project_generator_joins`:
  with `model-extra` writing `neo4j/constraints.cypher`, both targets pass, and an edit of that file
  fails. Red; D-3.
  Done when: also `make generate-models && make check-models` passes on a scaffold with LinkML installed.
- [ ] 1.2 Add the tier row · D-3 · DEC-5 · small 1
  Files: `skills/assurance-profile/assets/tiers.tsv`, `tests/test_assurance_profile.py`
  Steps: `test_model_levels_by_tier`: `check-models` in no list at Script, enforced at Standard and
  Critical. Red; the row after `specs`.
- [ ] 1.3 Point the LinkML recipes to the targets · D-3 · DEC-1 · small 0
  Files: `skills/linkml-engineering/references/generation-and-templates.md`,
  `skills/linkml-engineering/references/quality-gates.md`, `U`
  Steps: `test_recipes_point_to_the_scaffold`: neither file defines `generate-models:` or
  `check-models:`; the first names `model-extra` and `PYDANTIC_FLAGS` for templates, `ruff` and the Neo4j
  generators. Red; edit, keeping the advice on templates and pins.
- [ ] 1.4 Name the generated folder in `conceptual-modelling` · D-3 · small 0
  Files: `skills/conceptual-modelling/SKILL.md`, `U`
  Steps: `test_generated_folder_is_named`: it holds `model/generated/` and not `(`models/``. Red; edit.

## 2. The records and use case files

- [ ] 2.1 Give the fixture the files its rows name · D-4 · small 0
  Files: `F/contracts/request-api.yaml`,
  `F/architecture/modules/architecture/pages/decisions/adr-0001-record-architecture-decisions.adoc`
  Done when: every test that reads `F` still passes.
- [ ] 2.2 Fail a row whose file is missing · D-4 · DEC-6 · small 28
  Files: `Q/check_records.py`, `tests/test_check_records.py`
  Steps: INV-4's five tests; `test_file_cases`, one case each: a planned contract and a planned use case
  without a file pass, a planned decision without one fails, a present contract moved to its planned
  row's path passes, `/etc/hostname` and `../x.yaml` are outside, `https://` passes for a contract and
  not for a decision; `test_rejected_file_cell_gives_one_line`. Red; D-4.
  Keep: `test_valid_set_passes`, `test_use_case_file_outside_architecture_fails`.
- [ ] 2.3 Check the form of a use case file · D-5 · DEC-6 · small 55
  Files: `Q/project_specs.py`, `tests/test_use_case_form.py`, `tests/test_project_specs.py`
  Steps: `test_check_reports_form`, one case each: a file no row names, a scenario without an id, one
  under another use case, one twice, a requirement no row names, a present row not in its file;
  `test_missing_file_is_left_to_records`. Red; move the functions, call them in `check()`.
  Keep: `project()`, `absorb()`, `SCENARIO_ID`; `test_check_is_silent_on_a_fresh_copy` gains its row.

## 3. The page's read-back

- [ ] 3.1 Check the read-back record · D-6 · DEC-11 · small 60
  Files: `Q/check_page.py`, `tests/test_check_page.py`
  Steps: INV-5's eight tests; `test_silent_cases` (no table, drafts only, no page); `test_what_does_not_void`
  (row order, an empty column, a draft row, prose); `test_message` (names the changed table and a
  person, no state); `test_not_utf8_exits_2`. Red; D-6.
- [ ] 3.2 Record a reading · D-6 · DEC-11 · small 25
  Files: `Q/check_page.py`, `tests/test_check_page.py`
  Steps: `test_record_then_check_passes`; `test_record_refuses` (unlisted, empty, no page: exit 1, nothing
  written); `test_record_leaves_architecture_alone`. Red; D-6.
- [ ] 3.3 Wire and install it · D-6 · DEC-11 · small 5
  Files: `MK`, `SC`, `TPT`
  Steps: `test_page_read_back_is_wired`: a Standard scaffold holds the script, `check-records` runs it
  after the records, `page-read` passes `READER`; a fresh scaffold passes with no record, and `make
  validate-spine` with one. Red; edit.

## 4. The registry

- [ ] 4.1 Write the registry and its lint · D-1 · D-2 · DEC-3 · small 95
  Files: `T/architecture/modules/architecture/examples/artefacts.csv`, `tools/artefact_overview.py`,
  `tests/test_artefact_overview.py`
  Steps: `test_registry_has_no_problem`; INV-1's six tests, each on a copy; `test_row_shape`, one case
  per shape rule of D-1 and D-2. Red; the rows of `evidence/registry-rows.md#the-rows`, plus those of
  AM-2 to AM-6 (`evidence/amendments.md`) whose change is already on `develop`; `problems`.
- [ ] 4.2 Generate the overview · D-2 · DEC-4 · small 50
  Files: `tools/artefact_overview.py`, `tests/test_artefact_overview.py`, `Makefile`
  Steps: `test_overview_is_fresh`; `test_render_resolves`: no row shows `cold-reader`, `use-cases` shows
  the record's `read_by`, `model` shows `domain expert`, `drivers` shows `off, enforced, enforced`;
  `test_problem_writes_nothing`. Red; `render`, `make artefact-overview`.
- [ ] 4.3 Show the registry in a project's site · D-1 · DEC-4 · small 1
  Files: `T/architecture/modules/architecture/pages/artefacts.adoc`, `T/docs/modules/ROOT/nav.adoc`, `TPT`
  Steps: `test_artefacts_page_includes_the_registry`: the page includes `example$artefacts.csv`, types no
  row, and says that a check runs only where `scripts/quality/assurance-tiers.tsv` exists and the tier
  sets it; the navigation links it. Red; edit.
- [ ] 4.4 Point to the registry in `living-specification` · D-8 · DEC-3 · small 0
  Files: `skills/living-specification/SKILL.md`, `U`
  Steps: `test_living_specification_points_to_the_registry`: it names the registry `project-setup`
  scaffolds, no source-folder path (its living spec forbids one) and no "accepted ADR"; its mistake row on
  read-backs says that a row's `read_by` and the page's record do not replace the `inputs/qa.md` line.
  Red; edit.

## 5. The CI lane

- [ ] 5.1 List the lane's checks · D-7 · DEC-7 · small 30
  Files: `Q/artefact_checks.py`, `tests/test_artefact_checks.py`, `SC`
  Steps: `test_lane_is_the_intersection` (INV-6, Hypothesis); `test_unknown_id_exits_2`;
  `test_folder_without_registry_exits_2`; `test_no_folder_prints_nothing`; `test_script_is_installed`.
  Red; D-7.
- [ ] 5.2 Add the two targets · D-7 · DEC-7 · small 10
  Files: `MK`, `TPT`
  Steps: with a stub `uv` that runs the test's Python, `test_lane_runs_and_fails`: on a Standard
  scaffold `make check-artefacts CHECKS="lint check-records check-specs"` runs the last two only; with a
  broken driver row it fails and names the row; `test_lane_fails_when_its_list_fails`. Red; edit, the
  comment above `CHECKS` ("not in CI") too.
- [ ] 5.3 Add the job · D-7 · DEC-7 · small 20
  Files: `T/ci/ci.yaml.tmpl`, `TPT`
  Steps: `test_ci_has_the_artefacts_job`: on pull requests only, `BASE` from `github.base_ref`,
  `fetch-depth: 0`, `setup-uv` before the two targets, no check named by hand; the header says what the
  job installs and runs, in place of "do not add a full install" for the whole file. Red; edit.
  Keep: the `lint` job and `test_ci_template_is_the_light_set_only`.
- [ ] 5.4 Say what CI runs · D-7 · DEC-7 · small 0
  Files: `skills/project-setup/SKILL.md`, `skills/project-setup/references/ci-and-infra.md`, `U`
  Steps: `test_ci_statements_name_the_lane`: "CI runs only the light ones" and "CI is a light lint" each
  name the job for the artefacts. Red; edit.

## 6. Words, gates and docs

- [ ] 6.1 Use the row's status words · D-8 · DEC-8 · small 0
  Files: `skills/architecture/SKILL.md`, `skills/architecture/references/architecture-index-page.md`, `U`
  Steps: `test_one_status_vocabulary`: outside D-8's text, which stands once in the reference, neither
  file holds "accepted" or "proposed" in any case, nor "status line"; `SKILL.md` no larger than
  8,761 bytes. Red; edit.
- [ ] 6.2 Fit the architecting gates to the scaffold · D-9 · DEC-9 · small 2
  Files: `skills/architecture/assets/workflows/architecting.workflow.json`,
  `mods/navigator/lib/phase.test.ts`, `mods/navigator/lib/shaping-workflows.test.ts`
  Steps: `toDomain` and the drivers test write the scaffold's paths; `artefacts.csv` passes neither
  gate. Red; the globs. Done when: `make mods` passes.
- [ ] 6.3 Fit the modelling gate · D-9 · DEC-9 · small 1
  Files: `skills/conceptual-modelling/assets/workflows/modelling.workflow.json`,
  `mods/navigator/lib/modelling-workflow.test.ts`, `mods/navigator/lib/phase.test.ts`
  Steps: the example writes go to `model/instances/`; a write of `drivers.csv` does not pass. Red; the
  glob. Done when: `make mods` passes.
- [ ] 6.4 Document it · DEC-4 · DEC-10 · small 0
  Files: `docs/development/architecture-records.md`, `docs/development/README.md`, `CHANGELOG.md`
  Steps: the guide says when a row's file must exist, how to record a reading, that the reader of the
  planned rows does it in the same sitting, what it does not prove, and that an unattended lead stops;
  the README lists the generated page. The CHANGELOG lists what an existing project does: raise
  `QUALITY_VERSION`; copy the scripts, `assurance-tiers.tsv`, the registry and its page; copy the
  `Makefile` targets and variables, `check-models` in `CHECKS`; copy the CI job; delete the status
  section of its ADR pages; record one reading.
  Done when: `make validate` passes.

## Roadmap

- [ ] 1.1, 1.2, 1.3, 1.4
- [ ] 2.1, 2.2, 2.3
- [ ] 3.1, 3.2, 3.3
- [ ] 4.1, 4.2, 4.3, 4.4 (after 1.1 and 1.2: the lint resolves `model` and `generate-models`)
- [ ] 5.1, 5.2, 5.3, 5.4 (after 4.1)
- [ ] 6.1, 6.2, 6.3, 6.4

## Verification

`make validate`; the success measure counted on the eight states and on a rendered Standard scaffold; the
`features/` scenarios run by the owner on a scaffold whose `QUALITY_VERSION` is this change's merge
commit on `develop`, so that CI fetches the new shared checks too.
