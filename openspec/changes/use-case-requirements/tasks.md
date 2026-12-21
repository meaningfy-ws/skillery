> Derives from: `use-case-requirements` (proposal.md)

Impact, 2026-12-20: no task edits an indexed symbol; no `impact` lines. Each task rebases on `develop` first and keeps every existing
test. Title tail: size, prose bytes added. Paths: `F` and `E` as in D-4; `U` is
`F/architecture/use-cases`; `T` is `skills/project-setup/assets/templates`; `TPT` is
`tests/test_project_setup_templates.py`. Stage 3 builds group 3 if spike 0.1 passes, group 4 if it
fails; the lead deletes the other group from this file and logs it.

## 0. Spike

- [ ] 0.1 Try the projection · D-5 · DEC-13 · small 0
  Files: `evidence/spike.md`, `evidence/decisions-log.md`
  Steps: in `/tmp`, F's use case (two extensions) copied with a marker into `openspec/specs/`;
  `validate --specs --strict` on the pin; a hand edit found by a byte compare; `archive
  add-rate-limit -y`, then the copy written back to the use case without the marker, and an ADDED
  capability's new folder; record each probe. Keep: nothing in the repository but the evidence.
  Done when: the verdict, pass (D-5) or fail (D-6), is logged against D-5's cost cap.

## 1. Stage 1: the form and its proof

- [ ] 1.1 Write the INV-1 checker · D-2 · D-4 · DEC-3 · small 0
  Files: `tests/test_use_case_form.py`
  Steps: write `test_inv1_checker_finds_breaks` (INV-1's three breaks, a valid file); red; write
  `inv1_violations(text)` per D-4.
  Done when: it passes without `npx`.

- [ ] 1.2 Write the INV-2 checker · D-1 · D-4 · DEC-12 · small 0
  Files: `tests/test_use_case_form.py`
  Steps: write `test_inv2_checker_finds_breaks` on `tmp_path` trees (a requirement with no row; a
  present row naming a missing file; a present row whose file lacks its requirement; a valid tree with such a planned row);
  red; write `inv2_violations(root)`.
  Done when: it passes without `npx`.

- [ ] 1.3 Extend the fixture project with a use case file · D-1 · D-4 · DEC-1 · DEC-4 · small 0
  Files: `U/process-request/spec.md`, `tests/test_use_case_form.py`
  Steps: write `test_fixture_holds_inv2` (`inv2_violations(F)` empty); red; write the file the two
  rows name, in D-1's form (`UC-W1`: MS, E2a, E3a; `UC-B1.1`).
  Keep: the rest of F. Done when: it passes and `architecture-records`' tests on F pass.

- [ ] 1.4 Prove strict validation of the use case file · D-4 · DEC-1 · DEC-8 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_validate_use_case` per D-4: `validate --specs --strict` on the copy of F; red
  first on a copy whose `UC-W1` line lacks SHALL, then on F as is.
  Keep: no wrapper around OpenSpec. Done when: it passes with `npx`; the module skips without it.

- [ ] 1.5 Prove the archive ends in the use case file · D-4 · DEC-1 · DEC-12 · small 0
  Files: `tests/test_use_case_spec.py`, `F/openspec/changes/add-rate-limit/specs/process-request/spec.md`, `E/use-cases.csv`
  Steps: write `test_archive_merges_into_use_case` (`UC-W1.E1a` and `UC-B1.2` in `U/process-request/spec.md`
  after archive; INV-1; INV-2); red; write the delta: MODIFIED `UC-W1` adding E1a, ADDED `UC-B1.2`; add the
  planned row (DEC-10): a copy of the `UC-B1.1` row, keeping `file`, `refines`, `read_on` and `read_by` (a name
  on `F/architecture/readers.txt`), with `id` `UC-B1.2`, a `title`, `status` planned, `realised_by` `add-rate-limit`.
  Done when: it passes and `architecture-records`' tests on F pass.

- [ ] 1.6 Prove a rename keeps the ids · D-2 · DEC-3 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_rename_keeps_ids`: its delta renames `UC-W1 Process a request` to
  `UC-W1 Handle a request`; archive; assert INV-1 and INV-2.
  Done when: it passes.

- [ ] 1.7 Prove an archive creates a new use case · D-4 · DEC-4 · DEC-12 · small 0
  Files: `tests/test_use_case_spec.py`
  Steps: write `test_archive_creates_new_use_case`: a test-written delta in `add-rate-limit` ADDS `UC-W2` in
  capability `rate-limiting`, and the test writes its row as 1.5's except `id` `UC-W2`, `title`, `file` its `spec.md`, no `refines`; archive; assert its folder under `U`,
  INV-1, INV-2, strict validation (probe 9).
  Done when: it passes.

- [ ] 1.8 Rewrite the use case reference · D-3 · D-2 · DEC-2 · DEC-3 · DEC-11 · small 0
  Files: `skills/architecture/references/use-cases-cockburn.md`, `skills/architecture/SKILL.md`, `tests/test_use_case_form.py`
  Steps: record the skill's byte count on the rebased file; write `test_reference_states_the_form`
  (D-2's expression, "next unused number", "500", `@UC-W1.E2a`, `architecture/use-cases/`, `use-cases.csv`,
  the `.md` template names); red; edit per D-3; re-measure.
  Keep: two levels, the DRY rule, the mapping table. Done when: the test passes; count at most before;
  `make lint` passes.

- [ ] 1.9 Write the White template · D-1 · DEC-2 · small 0
  Files: `skills/architecture/assets/use-case-template-white.md` (new), its `.adoc` (deleted), `tests/test_use_case_form.py`
  Steps: write `test_templates_and_fixture_hold_inv1` (White part and F's file: D-1's headings, body
  at most 500 characters, no other `####`, `inv1_violations` empty); red; write per D-1; delete the `.adoc`.
  Keep: the section list of the reference. Done when: the test passes.

- [ ] 1.10 Write the Blue template · D-1 · DEC-2 · DEC-12 · small 0
  Files: `skills/architecture/assets/use-case-template-blue.md` (new), its `.adoc` (deleted), `tests/test_use_case_form.py`
  Steps: extend 1.9's test to the Blue template (`**Supporting actors:**`, no `**Refines:**`, realisation deltas only); red; write; delete.
  Keep: the DRY opening sentence. Done when: the test passes.

## 2. Stage 2: the neighbours

- [ ] 2.1 Tag Gherkin scenarios with the scenario id · D-2 · DEC-3 · small 2
  Files: `skills/bdd-gherkin/SKILL.md`, `tests/test_use_case_form.py`
  Steps: write `test_bdd_tags_scenario_ids`; red; the quality check reads "traces back to a scenario id
  (`@UC-W1.E2a`)".
  Keep: the description. Done when: the test passes.

- [ ] 2.2 Name the use cases as the behaviour · DEC-10 · small 6
  Files: `skills/spec-stewardship/SKILL.md`, `skills/living-specification/SKILL.md`, `tests/test_use_case_form.py`
  Steps: write `test_stewardship_names_use_cases` (`architecture/use-cases/`, `use-cases.csv`, "row",
  "placeholder" in `spec-stewardship`; `architecture/use-cases/` in the behaviour row of
  `living-specification`); red; in `spec-stewardship`, the grooming "durable truth" line and "Truth
  = `openspec/specs/`" state DEC-10; per the `living-specification` delta, the behaviour row names
  `architecture/use-cases/`, owner `architecture`, projected into `openspec/specs/`, and the
  `architecture` row loses "use cases"; over the cap, cut words in those two rows only, never a home.
  Keep: the description; no claim of `source-changes`' merge. Done when: the test passes; the
  `living-specification` body is at most 6,144 bytes.

- [ ] 2.3 Remove the duplicate from the requirements page · DEC-9 · small 0
  Files: `T/docs/modules/ROOT/pages/requirements/index.adoc`, `TPT`
  Steps: write `test_requirements_page_points_to_use_cases`; red; delete the functional table and the
  use case section; add "Functional requirements are the use cases in `architecture/use-cases/`,
  each named by a `use-cases.csv` row."
  Keep: the non-functional table, Related. Done when: the test passes.

- [ ] 2.4 Write the changelog line and regenerate · DEC-7 · small 2
  Files: `CHANGELOG.md`
  Steps: under `## [Unreleased]` one user-language line: use cases live in `architecture/use-cases/`,
  OpenSpec reads them through `openspec/specs`, and the requirements page no longer repeats them; `make bundles`.
  Keep: other entries. Done when: `make validate` is green.

## 3. Stage 3 if 0.1 passes: the projection

- [ ] 3.1 Write the projection · D-5 · DEC-13 · small 60
  Files: `T/quality/project_specs.py`, `tests/test_project_specs.py`
  Steps: tests first: write mode (marker, then bytes unchanged; an orphan folder removed); `--check`
  (a hand edit, a missing and an extra file, one line each, exit 1; fresh: silent); `--absorb` (a
  merged extension and a new folder reach the use case folder without the marker). Then the script.
  Done when: they pass and 1.4 to 1.7 pass through it.
- [ ] 3.2 Wire the targets and the tier row · D-5 · small 12
  Files: `T/root/Makefile.tmpl`, `skills/assurance-profile/assets/tiers.tsv`, `TPT`
  Steps: test first: `specs-project`, `specs-absorb`, `check-specs` defined; `check-specs` in a
  Standard scaffold's `CHECKS`, in neither list at Script. Then the targets and the row.
  Done when: it and `tests/test_assurance_profile.py` pass.
- [ ] 3.3 Scaffold the use case folder and the generated README · D-5 · small 8
  Files: `skills/project-setup/scripts/scaffold.sh`, `T/openspec/specs-README.md.tmpl`, `TPT`
  Steps: test first: a Standard scaffold has `architecture/use-cases/`, `scripts/quality/project_specs.py`,
  and a specs README saying the folder is generated; then the edit. Done when: it passes.

## 4. Stage 3 if 0.1 fails: the link

- [ ] 4.1 Link `openspec/specs` in the scaffold · D-6 · DEC-13 · small 15
  Files: `skills/project-setup/scripts/scaffold.sh`, `T/openspec/specs-README.md.tmpl`, `TPT`
  Steps: write `test_scaffold_links_specs` (the README reached through the link, at
  `architecture/use-cases/README.md`), `test_rerun_keeps_link`, `test_force_keeps_link`; red; edit
  per D-6, its order included. Keep: the schema copy. Done when: the three pass and 1.4 to 1.7 pass
  through the link.
- [ ] 4.2 Keep a directory and a dry run untouched · D-6 · small 0
  Files: `TPT`, `skills/project-setup/scripts/scaffold.sh`
  Steps: write `test_existing_specs_dir_is_kept` (the NOTE) and `test_dry_run_creates_no_link`; red;
  edit per D-6. Done when: both pass.

## Roadmap

- [ ] 0.1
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
- [ ] 3.1
- [ ] 3.2
- [ ] 3.3
- [ ] 4.1
- [ ] 4.2

## Verification

`pytest tests/test_use_case_form.py tests/test_use_case_spec.py tests/test_project_setup_templates.py`
(and `tests/test_project_specs.py` under D-5) and `make validate` pass.
