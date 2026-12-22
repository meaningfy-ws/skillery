> Derives from: `use-case-requirements` (proposal.md)

Impact, 2026-12-22: no task edits an indexed symbol; no `impact` lines. Every task keeps the
existing tests green; one that edits `skills/` ends with `make bundles` (generated: `bundles/`,
`quality/setup-manifest.json`). Paths: `F` is `tests/fixtures/sample-project`; `E` is
`F/architecture/modules/architecture/examples`; `U` is
`F/architecture/use-cases/process-request/spec.md`; `T` is `skills/project-setup/assets/templates`;
`FORM`, `SPEC`, `PROJ`, `TPT` are `tests/test_use_case_form.py`, `tests/test_use_case_spec.py`,
`tests/test_project_specs.py`, `tests/test_project_setup_templates.py`.

## 1. The form and the projection

- [x] 1.1 Write the INV-1 checker · D-2 · D-8 · DEC-3 · small 0
  Files: `FORM`
  Steps: write `test_inv1_checker_finds_breaks` (INV-1's three breaks; a valid text); red; write
  `inv1_violations(text)`.
  Done when: it passes.

- [x] 1.2 Write the INV-2 checker · D-8 · DEC-12 · small 0
  Files: `FORM`
  Steps: write `test_inv2_checker_finds_breaks` on `tmp_path` trees (a requirement with no row; a
  present row naming a missing file; a present row whose file lacks its requirement; a valid tree
  with a planned row not yet in the file); red; write `inv2_violations(root)`.
  Done when: it passes.

- [ ] 1.3 Add the form checker and the fixture's use case file · D-1 · D-8 · DEC-1 · DEC-4 · small 0
  Files: `U`, `FORM`
  Steps: write `test_form_checker_finds_breaks` (each break D-8 lists) and `test_fixture_is_valid`
  (the three checkers are empty on `U` and `F`); red; write `form_violations(text)` and `U`: D-1's
  text with D-8's `UC-W1.E3a` and `UC-B1.1`, titles as in the rows.
  Keep: the rows. Done when: they and `tests/test_check_records.py` pass.

- [ ] 1.4 Write the projection · D-4 · DEC-13 · small 70
  Files: `T/quality/project_specs.py`, `PROJ`
  Steps: tests first, for the default mode: one per state of the design's table (stale twice: use case
  edited; marker absent, equal text; foreign with `UC-` headers and no row); a conflict beside a
  missing copy still writes the second; a file that is not UTF-8 exits 2 with nothing written. Then
  the mode.
  Done when: they pass.

- [ ] 1.5 Check the copies · D-4 · DEC-13 · small 10
  Files: `T/quality/project_specs.py`, `PROJ`
  Steps: tests first: `--check` is silent on fresh, exits 1 with the line of each other state, notes
  foreign with exit 0, and writes nothing. Then the mode.
  Done when: they pass.

- [ ] 1.6 Absorb an archived change · D-4 · DEC-13 · small 30
  Files: `T/quality/project_specs.py`, `PROJ`
  Steps: tests first: merged and new reach the use case folder without the marker and `--check` then
  passes; a lost scenario id is printed; an open, unknown or empty change writes nothing; a merged
  copy outside the change stays; a `UC-` copy with no row exits 1; stale, missing and orphan leave
  every use case as it was. Then the mode; then `test_no_command_loses_text`, INV-3 over every state
  and mode.
  Done when: they pass.

## 2. The proof with OpenSpec

- [ ] 2.1 Prove strict validation of the use case file · D-8 · DEC-1 · DEC-8 · small 0
  Files: `SPEC`
  Steps: write `test_validate_use_case` with D-8's set-up: strict validation fails on a copy whose
  `UC-W1` line lacks SHALL, and passes on `F` as it is.
  Keep: no wrapper around OpenSpec. Done when: it passes with `npx`; the module skips without it.

- [ ] 2.2 Prove the archive ends in the use case file · D-7 · D-8 · DEC-10 · DEC-12 · small 0
  Files: `SPEC`, `F/openspec/changes/add-rate-limit/specs/process-request/spec.md`, `E/use-cases.csv`
  Steps: write `test_archive_merges_into_use_case` (after archive, absorb and the row set to present:
  `UC-W1.E1a` and `UC-B1.2` in the use case file, the three checkers empty, `--check` passes); red;
  write the delta from D-8's table (MODIFIED `UC-W1`, ADDED `UC-B1.2`) and the planned row: the
  `UC-B1.1` row with `id` `UC-B1.2`, D-8's title, `status` planned, `realised_by` `add-rate-limit`.
  Done when: it and `tests/test_check_records.py` pass.

- [ ] 2.3 Prove an archive creates a new use case · D-7 · D-8 · DEC-4 · DEC-12 · small 0
  Files: `SPEC`
  Steps: write `test_archive_creates_new_use_case`: a delta ADDS `UC-W2` in capability
  `cancel-request`, with its planned row; archive, absorb; `form_violations` names the placeholder
  title; write the title and Purpose (D-7), project; the three checkers are empty, strict validation passes.
  Done when: it passes.

- [ ] 2.4 Prove a rename keeps the ids · D-2 · DEC-3 · small 0
  Files: `SPEC`
  Steps: write `test_rename_keeps_ids`: a RENAMED delta changes the words after `UC-W1`; archive,
  absorb; assert the new words, INV-1 and INV-2.
  Done when: it passes.

- [ ] 2.5 Prove a removal, and an aborted archive · D-4 · D-7 · D-8 · small 0
  Files: `SPEC`
  Steps: write `test_removed_use_case_leaves_file` (a REMOVED delta for `UC-B1.1`: gone from the
  file, INV-1 holds, INV-2 fails until its row is removed) and `test_aborted_archive_is_refused` (P11:
  the archive exits 0, the absorb exits 1, `U` is unchanged).
  Done when: they pass.

## 3. The scaffold

- [ ] 3.1 Wire the targets and the tier row · D-5 · DEC-13 · small 15
  Files: `T/root/Makefile.tmpl`, `skills/assurance-profile/assets/tiers.tsv`, `TPT`
  Steps: write `test_check_specs_is_registered_by_tier`, on the model of
  `test_check_records_is_registered_by_tier`: three targets defined, `CHANGE` passed on;
  `check-specs` in `CHECKS` at Standard and Critical, in no list at Script; red; add them.
  Done when: it and `tests/test_assurance_profile.py` pass.

- [ ] 3.2 Scaffold the script, the folder and the README · D-5 · DEC-1 · small 12
  Files: `skills/project-setup/scripts/scaffold.sh`, `T/openspec/specs-README.md.tmpl`, `TPT`
  Steps: write `test_scaffold_projects_a_use_case`: a Standard and a documentation-only scaffold given
  `U` run `make specs-project`, then `make check-specs`, both exit 0; Script has neither the script
  nor `openspec/`; the README states D-9; red; edit `scaffold_openspec` and the README.
  Keep: a hand-written spec in an existing project. Done when: it passes.

- [ ] 3.3 Accept a scenario id as a tag · D-6 · DEC-3 · small 10
  Files: `T/tests/conftest.py`, `TPT`
  Steps: write `test_conftest_accepts_scenario_ids`: load the template, call
  `pytest_bdd_apply_tag`: `True` for `UC-W1.E2a` and `UC-B1.1.MS`, `None` for `manual` and `UC-W1`;
  red; add the hook.
  Keep: `pytest.ini`; the scaffold's own type check passes. Done when: it passes.

- [ ] 3.4 Remove the duplicate from the requirements page · DEC-9 · small 6
  Files: `T/docs/modules/ROOT/pages/requirements/index.adoc`, `T/architecture/modules/architecture/pages/index.adoc`, `TPT`
  Steps: write `test_requirements_page_points_to_use_cases` (both scenarios of the spec); red; replace
  the functional table and the use case section with "Functional requirements are the use cases in
  `architecture/use-cases/`, each named by a row of `use-cases.csv`."; the Services cell becomes
  plain `UC-W1`.
  Keep: the non-functional table, Related. Done when: it passes.

- [ ] 3.5 Correct the truth in the agent files · D-9 · DEC-1 · small 6
  Files: `T/agentic/AGENTS.md.tmpl`, `T/agentic/MEMORY.md.tmpl`, `TPT`
  Steps: write `test_no_template_makes_the_copy_the_truth` for both files; red; edit the lines D-9 names.
  Done when: it passes.

- [ ] 3.6 Correct the truth in the OpenSpec files · D-9 · DEC-1 · small 4
  Files: `T/openspec/config.yaml.tmpl`, `T/openspec/changes-README.md.tmpl`, `TPT`
  Steps: extend 3.5's test to them; red; edit.
  Done when: it passes.

## 4. The skills

- [ ] 4.1 Write the White template · D-1 · DEC-2 · small 45
  Files: `skills/architecture/assets/use-case-template-white.md`, `FORM`
  Steps: write `test_templates_hold_the_form` (every label and key of D-1's table; `inv1_violations`
  and `form_violations` empty); red; write it.
  Done when: it passes.

- [ ] 4.2 Write the Blue template · D-1 · DEC-2 · DEC-12 · small 20
  Files: `skills/architecture/assets/use-case-template-blue.md`, `FORM`, `SPEC`
  Steps: extend 4.1's test to the White file with the Blue block appended (`**Supporting actors:**`,
  no `**Refines:**`); write `test_templates_validate`: that file passes 2.1's validation; red; write it.
  Keep: the sentence that a Blue use case restates nothing. Done when: they pass.

- [ ] 4.3 Rewrite the use case reference · D-3 · DEC-2 · DEC-3 · DEC-11 · small 25
  Files: `skills/architecture/references/use-cases-cockburn.md`, `skills/architecture/SKILL.md`, `FORM`
  Steps: write `test_reference_states_the_form` (D-2's keys, "next unused number", "500", `@UC-W1.E2a`,
  `architecture/use-cases/`, `use-cases.csv`, both `.md` names, no `.adoc` template); red; edit per D-3.
  Keep: two levels, the DRY rule, the mapping table. Done when: it passes; the skill's byte count is
  at most before; `make lint` passes.

- [ ] 4.4 Delete the AsciiDoc templates · DEC-2 · small 0
  Files: `skills/architecture/assets/use-case-template-white.adoc`, `skills/architecture/assets/use-case-template-blue.adoc`, `FORM`
  Steps: write `test_no_asciidoc_use_case_template`; red; delete both. Done when: it passes.

- [ ] 4.5 Tag Gherkin scenarios with the scenario id · D-6 · DEC-3 · small 4
  Files: `skills/bdd-gherkin/SKILL.md`, `FORM`
  Steps: write `test_bdd_tags_scenario_ids`; red; the check on use case ids asks for the scenario id
  as a tag (`@UC-W1.E2a`), with D-6's fallback.
  Keep: the description. Done when: it passes.

- [ ] 4.6 Name the use cases in stewardship · D-7 · DEC-10 · small 20
  Files: `skills/spec-stewardship/SKILL.md`, `FORM`
  Steps: write `test_stewardship_names_use_cases` (each clause of the spec's scenario); red; D-7 goes
  into the archive steps; "Grooming the durable `specs/`" and "Truth = `openspec/specs/`" take D-9's words.
  Keep: the description; no merge claimed for other records. Done when: it passes.

- [ ] 4.7 Name the home of use cases · DEC-10 · small 2
  Files: `skills/living-specification/SKILL.md`, `FORM`
  Steps: write `test_homes_name_the_use_cases` (the `living-specification` delta's scenarios); red; a
  row for use cases beside the row for SHALL statements; "use cases" leaves the architecture row.
  Done when: it passes; the body is at most 6,144 bytes.

- [ ] 4.8 Write the changelog line · DEC-7 · small 2
  Files: `CHANGELOG.md`
  Steps: under `## [Unreleased]`, one line in user language: the use cases' home, the projection, the
  shorter requirements page.
  Done when: `make validate` is green.

## Roadmap

In order.

## Verification

`make validate` green with `npx` present and no skip in `SPEC`.
