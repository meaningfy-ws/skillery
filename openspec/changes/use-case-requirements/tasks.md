> Derives from: `use-case-requirements` (proposal.md)

Impact, 2026-12-20: GitNexus `impact` on `findings`, `read` (`check_test_integrity.py`): UNKNOWN, index
stale. Text search: `findings` called by `read()` and `tests/test_check_test_integrity.py` (lines 292,
541); `read` by `main()`; `check_records.py`: not indexed. Each task rebases on `develop` first and keeps every existing test. Title
tail: size, prose bytes added. Paths: `U` is `tests/fixtures/use-case-project`, `T` `skills/project-setup/assets/templates`.

## 1. Stage 1: the form and its proof

- [ ] 1.1 Write the INV-1 checker · D-2 · D-6 · DEC-3 · small 0
  Files: `tests/test_use_case_form.py`
  Steps: write `test_inv1_checker_finds_breaks` (INV-1's two breaks, a valid file); red; write
  `inv1_violations(text)` per D-6.
  Keep: no OpenSpec call here. Done when: it passes without `npx`.

- [ ] 1.2 Prove validation through the link · D-6 · D-1 · DEC-1 · DEC-8 · small 0
  Files: `tests/test_use_case_spec.py`, `U/use-cases/process-request/spec.md`
  Steps: write `test_validate_through_link` per D-6; red; write the fixture in D-1's form (`UC-W1`:
  MS, E2a, E3a) and a `README.md` in the use case folder ("Use cases; not a spec.").
  Keep: no wrapper around OpenSpec. Done when: it passes with `npx`; the module skips without it.

- [ ] 1.3 Prove the archive merges through the link · D-6 · DEC-1 · DEC-12 · small 0
  Files: `tests/test_use_case_spec.py`, `U/changes/add-rate-limit/specs/process-request/spec.md`, `U/use-cases.csv`
  Steps: write `test_archive_merges_through_link` (`UC-W1.E1a` and `UC-B1.1` in the use case file, the
  link kept, INV-1, one csv row per use case id); red; write the delta (MODIFIED `UC-W1` adding E1a,
  ADDED `UC-B1.1`) and the rows `UC-W1`, `UC-B1.1`.
  Done when: it passes.

- [ ] 1.4 Prove a rename keeps the ids · D-2 · DEC-3 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_rename_keeps_ids`: a test-written delta renames `UC-W1 Process a request` to
  `UC-W1 Handle a request`; archive; assert INV-1.
  Done when: it passes.

- [ ] 1.5 Prove an archive creates a new use case · D-6 · DEC-4 · DEC-12 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_archive_creates_new_use_case`: a test-written delta ADDS `UC-W2` in a new
  capability, and its row; archive; assert its folder in the use case folder, INV-1, strict validation (probe 9).
  Done when: it passes.

- [ ] 1.6 Rewrite the use case reference · D-3 · D-2 · DEC-2 · DEC-3 · DEC-11 · small 0
  Files: `skills/architecture/references/use-cases-cockburn.md`, `…/SKILL.md`, `tests/test_use_case_form.py`
  Steps: record the skill's byte count on the rebased file; write `test_reference_states_the_form`
  (D-2's expression, "next unused number", "500", `@UC-W1.E2a`, `use-cases.csv`, the `.md` template names); red; edit
  per D-3; re-measure.
  Keep: two levels, the DRY rule, the mapping table. Done when: the test passes; count at most before;
  `make lint` passes.

- [ ] 1.7 Write the White template · D-1 · DEC-2 · small 0
  Files: `skills/architecture/assets/use-case-template-white.md` (new), its `.adoc` (deleted), `tests/test_use_case_form.py`
  Steps: write `test_templates_and_fixture_hold_inv1` (White part and fixture: D-1's headings, body at
  most 500 characters, no other `####`, `inv1_violations` empty); red; write per D-1; delete the `.adoc`.
  Keep: the section list of the reference. Done when: the test passes.

- [ ] 1.8 Write the Blue template · D-1 · DEC-2 · small 0
  Files: `skills/architecture/assets/use-case-template-blue.md` (new), its `.adoc` (deleted), `tests/test_use_case_form.py`
  Steps: extend 1.7's test to the Blue template (`**Refines:**`, realisation deltas only); red; write; delete.
  Keep: the DRY opening sentence. Done when: the test passes.

## 2. Stage 2: the neighbours

- [ ] 2.1 Tag Gherkin scenarios with the scenario id · D-2 · DEC-3 · small 2
  Files: `skills/bdd-gherkin/SKILL.md`, `tests/test_use_case_form.py`
  Steps: write `test_bdd_tags_scenario_ids`; red; the quality check reads "traces back to a scenario id
  (`@UC-W1.E2a`)".
  Keep: the description. Done when: the test passes.

- [ ] 2.2 Name the truth behind the link · DEC-10 · small 6
  Files: `skills/spec-stewardship/SKILL.md`, `skills/living-specification/SKILL.md`, `tests/test_use_case_form.py`
  Steps: write `test_stewardship_names_both_truths`; red; reword the lifecycle merge line, the grooming
  "durable truth" line and "Truth = `openspec/specs/`": the grooming line states DEC-10's two cases,
  the other two cite it; the behaviour row of the table of homes cites it, offset by a cut.
  Keep: the description; no claim of source-changes' merge. Done when: the test passes; the
  `living-specification` body is at most 6,144 bytes.

- [ ] 2.3 Remove the duplicate from the requirements page · DEC-9 · small 0
  Files: `T/docs/modules/ROOT/pages/requirements/index.adoc`, `tests/test_project_setup_templates.py`
  Steps: write `test_requirements_page_points_to_use_cases`; red; delete the functional table and the
  use case section; add "Functional requirements are the use cases in the use case folder."
  Keep: the non-functional table, Related. Done when: the test passes.

- [ ] 2.4 Link `openspec/specs` in the scaffold · D-4 · DEC-4 · DEC-5 · small 15
  Files: `skills/project-setup/scripts/scaffold.sh`, `T/openspec/specs-README.md.tmpl`, `tests/test_project_setup_templates.py`
  Steps: write `test_scaffold_links_specs` (the README reached through the link), `test_rerun_keeps_link`,
  `test_force_keeps_link`; change `architecture-records`' `--no-docs` test to `architecture/use-cases/`
  only; red; edit per D-4, its order included.
  Keep: the schema copy. Done when: the four pass.

- [ ] 2.5 Keep a directory and a dry run untouched · D-4 · small 0
  Files: `tests/test_project_setup_templates.py`, `skills/project-setup/scripts/scaffold.sh`
  Steps: write `test_existing_specs_dir_is_kept` (the NOTE) and `test_dry_run_creates_no_link`; red;
  edit per D-4.
  Done when: both pass.

- [ ] 2.6 Watch the link and its target in the guard · D-5 · DEC-6 · small 12
  Files: `T/quality/check_test_integrity.py`, `tests/test_check_test_integrity.py`
  Steps: write tests: linked edit found, decision line lifts it, retargeted link found, outside link
  adds nothing, folder `README.md` not flagged; red; edit per D-5.
  Keep: `K4_GLOBS`. Done when: all pass.

- [ ] 2.7 Drop `refines` from the use case row · D-7 · DEC-12 · small 0
  Files: `quality/architecture-records/records.yaml`, `T/quality/check_records.py`, `tests/fixtures/architecture-records/use-cases.csv`
  Steps: red: a row with `refines` passes `linkml-validate`; edit per D-7.
  Keep: every other class. Done when: that row fails; `tests/test_check_records.py` passes.

- [ ] 2.8 Write the changelog line and regenerate · DEC-7 · small 2
  Files: `CHANGELOG.md`
  Steps: under `## [Unreleased]` one user-language line: use cases are the spec files and the
  requirements page no longer repeats them; `make bundles`.
  Keep: other entries. Done when: `make validate` is green.

## Roadmap

- [ ] 1.1
- [ ] 1.2
- [ ] 1.3
- [ ] 1.4
- [ ] 1.5
- [ ] 1.6
- [ ] 1.7
- [ ] 1.8
- [ ] 2.1
- [ ] 2.2
- [ ] 2.3
- [ ] 2.4
- [ ] 2.5
- [ ] 2.6
- [ ] 2.7
- [ ] 2.8

## Verification

`pytest` on the five test files the tasks name, and `make validate`, pass.
