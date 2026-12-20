> Derives from: `use-case-requirements` (proposal.md)

Impact, 2026-12-20: no task edits an indexed symbol; no `impact` lines. Each task rebases on `develop` first and keeps every existing
test. Title tail: size, prose bytes added. Paths: `F` is `tests/fixtures/sample-project/`, the
fixture project of `architecture-records` task 1.2 (D-4), `E` is `F/architecture/modules/architecture/examples`,
`T` is `skills/project-setup/assets/templates`.

## 1. Stage 1: the form and its proof

- [ ] 1.1 Write the INV-1 checker · D-2 · D-4 · DEC-3 · small 0
  Files: `tests/test_use_case_form.py`
  Steps: write `test_inv1_checker_finds_breaks` (INV-1's two breaks, a valid file); red; write
  `inv1_violations(text)` per D-4.
  Keep: no OpenSpec call here. Done when: it passes without `npx`.

- [ ] 1.2 Write the INV-2 checker · D-1 · D-4 · DEC-12 · small 0
  Files: `tests/test_use_case_form.py`
  Steps: write `test_inv2_checker_finds_breaks` on `tmp_path` trees (a requirement with no row; a
  present row naming a missing file; a present row whose file lacks its requirement; a valid tree);
  red; write `inv2_violations(root)`.
  Done when: it passes without `npx`.

- [ ] 1.3 Extend the fixture project with a use case file · D-1 · D-4 · DEC-1 · DEC-4 · small 0
  Files: `F/openspec/specs/process-request/spec.md`, `E/use-cases.csv`, `tests/test_use_case_form.py`
  Steps: write `test_fixture_holds_inv2` (`inv2_violations(F)` empty); red; write the file in D-1's
  form (`UC-W1`: MS, E2a, E3a; `UC-B1.1`); set the two rows' `file` cells per D-4.
  Keep: the rest of F. Done when: it passes and `architecture-records`' tests on F pass.

- [ ] 1.4 Prove strict validation of the use case file · D-4 · DEC-1 · DEC-8 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_validate_use_case` per D-4: `validate --specs --strict` on the copy of F; red
  first on a copy whose `UC-W1` line lacks SHALL, then on F as is.
  Keep: no wrapper around OpenSpec. Done when: it passes with `npx`; the module skips without it.

- [ ] 1.5 Prove the archive merges into the use case file · D-4 · DEC-1 · DEC-12 · small 0
  Files: `tests/test_use_case_spec.py`, `F/openspec/changes/add-rate-limit/specs/process-request/spec.md`, `E/use-cases.csv`
  Steps: write `test_archive_merges_into_use_case` (`UC-W1.E1a` and `UC-B1.2` in the file after
  archive; INV-1; INV-2); red; write the delta (MODIFIED `UC-W1` adding E1a, ADDED `UC-B1.2`) a row
  copied from `UC-B1.1` (same `file`; `read_by` on `F/architecture/readers.txt`) except `id`
  `UC-B1.2`, `title`, `status` planned, `realised_by` `add-rate-limit`.
  Done when: it passes and `architecture-records`' tests on F pass.

- [ ] 1.6 Prove a rename keeps the ids · D-2 · DEC-3 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_rename_keeps_ids`: a test-written delta renames `UC-W1 Process a request` to
  `UC-W1 Handle a request`; archive; assert INV-1 and INV-2.
  Done when: it passes.

- [ ] 1.7 Prove an archive creates a new use case · D-4 · DEC-4 · DEC-12 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_archive_creates_new_use_case`: a test-written delta ADDS `UC-W2` in a new
  capability, and the test writes its row as 1.5's except `id` `UC-W2`, `title`, `file` its `spec.md`; archive; assert its folder under `openspec/specs/`,
  INV-1, INV-2, strict validation (probe 9).
  Done when: it passes.

- [ ] 1.8 Rewrite the use case reference · D-3 · D-2 · DEC-2 · DEC-3 · DEC-11 · small 0
  Files: `skills/architecture/references/use-cases-cockburn.md`, `skills/architecture/SKILL.md`, `tests/test_use_case_form.py`
  Steps: record the skill's byte count on the rebased file; write `test_reference_states_the_form`
  (D-2's expression, "next unused number", "500", `@UC-W1.E2a`, `openspec/specs/`, `use-cases.csv`,
  the `.md` template names); red; edit per D-3; re-measure.
  Keep: two levels, the DRY rule, the mapping table. Done when: the test passes; count at most before;
  `make lint` passes.

- [ ] 1.9 Write the White template · D-1 · DEC-2 · small 0
  Files: `skills/architecture/assets/use-case-template-white.md` (new), its `.adoc` (deleted), `tests/test_use_case_form.py`
  Steps: write `test_templates_and_fixture_hold_inv1` (White part and F's file: D-1's headings, body
  at most 500 characters, no other `####`, `inv1_violations` empty); red; write per D-1; delete the `.adoc`.
  Keep: the section list of the reference. Done when: the test passes.

- [ ] 1.10 Write the Blue template · D-1 · DEC-2 · small 0
  Files: `skills/architecture/assets/use-case-template-blue.md` (new), its `.adoc` (deleted), `tests/test_use_case_form.py`
  Steps: extend 1.9's test to the Blue template (`**Refines:**`, realisation deltas only); red; write; delete.
  Keep: the DRY opening sentence. Done when: the test passes.

## 2. Stage 2: the neighbours

- [ ] 2.1 Tag Gherkin scenarios with the scenario id · D-2 · DEC-3 · small 2
  Files: `skills/bdd-gherkin/SKILL.md`, `tests/test_use_case_form.py`
  Steps: write `test_bdd_tags_scenario_ids`; red; the quality check reads "traces back to a scenario id
  (`@UC-W1.E2a`)".
  Keep: the description. Done when: the test passes.

- [ ] 2.2 Name the use cases among the specs · DEC-10 · small 6
  Files: `skills/spec-stewardship/SKILL.md`, `skills/living-specification/SKILL.md`, `tests/test_use_case_form.py`
  Steps: write `test_stewardship_names_use_cases` (`use-cases.csv`, "row", "placeholder" in
  `spec-stewardship`; `use-cases.csv` in the behaviour row of `living-specification`); red; add
  DEC-10's sentence to the grooming section after the "durable truth" line; per the
  `living-specification` delta, the behaviour row of the table of homes says use cases are the specs
  `use-cases.csv` names, and the `architecture` row loses "use cases", offset by a cut.
  Keep: the description; "Truth = `openspec/specs/`"; no claim of `source-changes`' merge. Done when:
  the test passes; the `living-specification` body is at most 6,144 bytes.

- [ ] 2.3 Remove the duplicate from the requirements page · DEC-9 · small 0
  Files: `T/docs/modules/ROOT/pages/requirements/index.adoc`, `tests/test_project_setup_templates.py`
  Steps: write `test_requirements_page_points_to_use_cases`; red; delete the functional table and the
  use case section; add "Functional requirements are the use cases: the specs in `openspec/specs/`
  that `use-cases.csv` names."
  Keep: the non-functional table, Related. Done when: the test passes.

- [ ] 2.4 Write the changelog line and regenerate · DEC-7 · small 2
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
- [ ] 1.9
- [ ] 1.10
- [ ] 2.1
- [ ] 2.2
- [ ] 2.3
- [ ] 2.4

## Verification

`pytest tests/test_use_case_form.py tests/test_use_case_spec.py tests/test_project_setup_templates.py`
and `make validate` pass.
