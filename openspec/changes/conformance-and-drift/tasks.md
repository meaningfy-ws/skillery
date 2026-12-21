> Derives from: `conformance-and-drift` (EPIC, `proposal.md`)

Impact (2026-12-19, upstream): `tools/bundle_gen/gen.py:write`: 2 impacted, risk LOW. `scaffold.sh`,
templates and prose are outside the index. No HIGH or CRITICAL. Tests are in
`tests/test_conformance.py` (T) unless named, each written first; scripts are under
`skills/project-setup/assets/templates/quality/` (Q).

## 1. The profile check

- [x] 1.1 Limits and registry row · D-1 · DEC-4 · DEC-5 · small 10
  Files: `skills/assurance-profile/assets/limits.tsv`, `skills/assurance-profile/assets/tiers.tsv`, T
  Tests: `test_limits_rows_are_well_formed` (ids in the registry, five fields, known files),
  `test_profile_row_enforced_everywhere`. Done when: both pass.
- [x] 1.2 `CHECKS` rule (riskiest) · D-2 · DEC-3 · small 90
  Files: Q`check_profile.py`, T
  Tests: `test_removed_enforced_target_fails`, `test_advisory_and_tester_rows_never_fail`,
  `test_override_moves_requirement`, `test_check_all_without_checks_fails`,
  `test_raised_override_passes`, `test_unlogged_lowering_fails`. Done when: they pass (INV-1, INV-2).
- [ ] 1.3 Limits rule · D-1 · D-2 · DEC-5 · small 50
  Files: Q`check_profile.py`, T
  Tests: `test_loosened_key_fails[row]`, `test_missing_key_fails`, `test_tightened_key_passes`,
  `test_limit_skipped_when_not_enforced`. Done when: they pass.
- [ ] 1.4 Cannot read · D-2 · DEC-2 · small 30
  Files: Q`check_profile.py`, T
  Tests: `test_unreadable_inputs_exit_2[case]` over the error matrix's first four rows,
  `test_output_sorted_and_silent_when_clean`. Done when: they pass.
- [ ] 1.5 Install and target · D-2 · DEC-1 · small 15
  Files: `skills/project-setup/scripts/scaffold.sh`, `skills/project-setup/assets/templates/root/Makefile.tmpl`,
  `tests/test_project_setup_templates.py`
  Tests: `test_scaffolded_tiers_pass[tier]` (scaffold, run `make check-profile`, exit 0),
  `test_registry_copy_change_is_read`. Keep: `assurance-profile`'s list tests.

## 2. The setup check

- [ ] 2.1 Manifest · D-3 · DEC-8 · small 70
  Files: `tools/setup_manifest.py`, `tools/bundle_gen/gen.py`, `tests/test_setup_manifest.py`
  (generated: `quality/setup-manifest.json`)
  Tests: `test_manifest_is_fresh` (INV-5), `test_manifest_keys_and_exclusions`. Done when: `make
  bundles` writes it and both pass.
- [ ] 2.2 Files and pins · D-4 · DEC-7 · small 80
  Files: Q`check_setup.py`, T
  Tests: `test_older_repo_one_line_each`, `test_current_repo_is_silent` (INV-4),
  `test_no_profile_uses_common_files`, `test_pin_ahead_is_quiet`, `test_bad_pin_is_a_finding`,
  `test_bad_manifest_exits_2`.
- [ ] 2.3 Profile lines · D-4 · DEC-7 · small 20
  Files: Q`check_setup.py`, T
  Tests: `test_profile_lines_repeated_once`, `test_exit_is_the_larger`.
- [ ] 2.4 Fan figures · D-4 · DEC-9 · small 50
  Files: Q`check_setup.py`, T
  Tests: `test_fan_counts_components[fixture]` (three subpackages, a relative import),
  `test_fan_never_changes_exit`, `test_fan_without_subpackages`.
- [ ] 2.5 Rubric data · D-5 · DEC-11 · small 30
  Files: `skills/assurance-profile/assets/setup-rubric.tsv`, Q`check_setup.py`, T
  Tests: `test_rubric_has_sixteen_known_rows`, `test_rubric_flag_prints_each_row`.
- [ ] 2.6 Install and target · D-3 · D-4 · DEC-8 · small 20
  Files: `scaffold.sh`, `Makefile.tmpl`, `tests/test_project_setup_templates.py`
  Tests: `test_check_setup_in_no_list[tier]` (INV-3), `test_check_setup_offline_exits_2`
  (`SETUP_MANIFEST_URL=file:///absent`), `test_check_setup_flags_pass_through`.
- [ ] 2.7 OpenSpec pin · D-4 · DEC-14 · small 15
  Files: Q`check_setup.py`, T
  Tests: `test_openspec_pin_has_one_value` (INV-6), `test_openspec_pin_line[behind, ahead, missing]`.
  Keep: `scaffold.sh`, `Makefile.tmpl`. Done when: both pass.

## 3. Prose and proof

- [ ] 3.1 Rubric move · D-6 · DEC-11 · small 0
  Files: `skills/project-setup/references/modernizing-existing-projects.md`, `skills/project-setup/SKILL.md`
  Done when: `project-setup` prose measured with `_prose_size` before and after is at least 300
  bytes smaller; no dimension is named in it; `make lint` green.
- [ ] 3.2 Skill section · D-6 · DEC-1 · small 0
  Files: `skills/assurance-profile/SKILL.md` (generated: `docs/skill-inventory.md`)
  Steps: the section cites the three data files and both targets, restates no row; Boundary line;
  `make skill-inventory`. Done when: `make lint` green, description unchanged.
- [ ] 3.3 Delivery prose · D-7 · DEC-6 · DEC-10 · small 0
  Files: `skills/epic-delivery/references/stage-loop.md`, `skills/stage-check/SKILL.md`
  Steps: rebase on `integrity-guard`'s sentence first; add `test_prepare_names_setup_check` and
  `test_checker_reads_profile_lines` to `tests/test_flow_delivery_text.py` (a third file, a text
  test). Done when: `make test` passes them and the existing text tests.
- [ ] 3.4 Feature and CHANGELOG · DEC-13 · small 0
  Files: `tests/features/conformance-and-drift.feature`, `CHANGELOG.md`
  Steps: one scenario per spec scenario, its header naming the test that proves it; Added line.

## Roadmap

Stage 1: 1.1 to 1.5. Stage 2: 2.1 to 2.7. Stage 3: 3.1 to 3.4.

## Verification

`make validate` green; `openspec validate conformance-and-drift --strict` green.
