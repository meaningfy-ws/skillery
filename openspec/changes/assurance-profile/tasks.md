> Derives from: `assurance-profile` (EPIC, `proposal.md`)

Impact (2026-12-19, upstream): the two `check_all` tests and `_scaffold`: 0 impacted, UNKNOWN;
Bash, templates and prose are unindexed. No HIGH or CRITICAL.
Tests are in `tests/test_assurance_profile.py` (T) unless named; each is written first.

## 1. The skill

- [x] 1.1 Data files · D-1 · D-9 · DEC-2 · DEC-4 · small 30
  Files: `skills/assurance-profile/assets/tiers.tsv`, `assets/questions.tsv`, T
  Tests: `test_registry_rows_are_well_formed` (INV-3), `test_every_make_target_is_a_makefile_target`,
  `test_questions_derive_a_tier`. Done when: they pass; `Makefile.tmpl` untouched.
- [x] 1.2 Skill body · D-9 · DEC-1 · DEC-5 · DEC-11 · DEC-12 · DEC-15 · small 0
  Files: `skills/assurance-profile/SKILL.md`
  Done when: `make lint` has no finding; body under 4 KB; no level or question copied from `assets/`.
- [x] 1.3 Register · DEC-1 · small 0
  Files: `bundles.yaml`, `README.md`, `skills/skill-orchestration/references/meaningfy-building.md`
  Steps: bundle entry, README cell, count and "I want to…" row, orchestration row; `make bundles`,
  `make skill-inventory`. Done when: `make lint` passes coverage, bundle and inventory checks.
- [x] 1.4 Probes · D-9 · DEC-14 · small 0
  Files: `tests/trigger_probes.yaml`
  Steps: positive "a one-off script for me alone: which assurance tier and which checks block?";
  near misses "scaffold a Python repo for an order service we deploy" (`project-setup`) and "how
  do we know this release succeeded?" (`test-strategy`). Done when: the probe tests pass.

## 2. The scaffold (`skills/project-setup/scripts/scaffold.sh` in each)

- [x] 2.1 Standard lists · D-2 · DEC-6 · DEC-9 · small 40
  Files: `scaffold.sh`, `root/Makefile.tmpl`, `tests/test_project_setup_templates.py`
  Tests: rewrite `test_check_all_runs_separate_targets_in_parallel` to compare the rendered Makefile
  with lists derived from `tiers.tsv` (INV-2); `test_advisory_failure_does_not_block`, `test_enforced_failure_blocks`: a `stub.mk`
  (`ok:` exits 0, `bad:` exits 1), `MAKEFILES=stub.mk make check-all JOBS=1 CHECKS=ok ADVISORY=bad`
  exits 0 with one warning; `CHECKS=bad ADVISORY=` fails. Done when: the file's tests pass,
  `test_scaffolded_check_all_lists_the_parallel_targets` unchanged.
- [x] 2.2 Flag and refusals · D-4 · DEC-7 · small 30
  Files: `scaffold.sh`, T
  Tests: `test_lists_follow_the_registry[tier]` (INV-1), `test_refusals` over the refusal rows,
  `test_malformed_registry_line_fails` via `ASSURANCE_TIERS`. Done when: they pass.
- [x] 2.3 Profile and registry copy · D-3 · D-5 · DEC-5 · DEC-10 · small 25
  Files: `scaffold.sh`, `root/quality-profile.toml.tmpl`, T
  Tests: `test_profile_records_archetype_and_tier[tier]` (`tomllib`),
  `test_registry_copy_matches_the_skill`, `test_no_profile_for_doc_only_or_minimal`.
- [x] 2.4 Existing files · D-6 · small 35
  Files: `scaffold.sh`, T
  Tests: `test_conflicting_flag_is_refused`, `test_existing_tier_is_used_without_flag`,
  `test_unreadable_tier_is_refused`, `test_overrides_print_a_note`,
  `test_deleted_profile_is_rewritten_with_warning`, `test_force_rerun_renders_same_lists`,
  `test_edited_row_moves_list`, `test_removed_row_leaves_lists`. Keep: `--skip-existing`.
- [x] 2.5 Script skeleton (riskiest) · D-5 · DEC-8 · small 35
  Files: `scaffold.sh`, T
  Tests: `test_script_skeleton` (D-5's absent paths, `tests/test_smoke.py`, the `NOTE:`). Keep:
  Standard and Critical output as after 2.3.
- [x] 2.6 `AGENTS.md` tier line · D-7 · DEC-1 · small 15
  Files: `agentic/AGENTS.md.tmpl`, `scaffold.sh`, T
  Tests: `test_one_tier_everywhere[tier]` (INV-4), `test_script_agents_has_no_spine_or_layers`,
  `test_minimal_agents_unchanged`. Keep: `test_agents_template_is_smaller_than_before`.
- [x] 2.7 Dry run · D-2 · small 5
  Files: `scaffold.sh`, T
  Tests: `test_dry_run_prints_the_lists_and_writes_nothing`.

## 3. Interview, docs, proof

- [x] 3.1 Interview group 3 · D-8 · DEC-2 · DEC-13 · small 0
  Files: `skills/project-setup/references/interview.md`, `skills/project-setup/SKILL.md`
  Done when: D-8 applied; measured deleted ≥ added (planned 198 ≥ 187); `make lint` green.
- [x] 3.2 Feature and CHANGELOG · DEC-14 · small 0
  Files: `tests/features/assurance-profile.feature`, `CHANGELOG.md`
  Steps: one scenario per spec scenario, its header naming the test of 2.1 to 2.7 that proves it;
  one `@manual` outline "each tier's skeleton passes `make install && make check-all`"; Added line
  "assurance-profile: choose a project's assurance tier; `scaffold.sh --assurance`".
- [x] 3.3 Baseline scenario · show the owner before starting · D-11 · DEC-14 · small 0
  Files: `tests/scenarios/meaningfy-building/assurance-profile/choose-tier/` (five entries)
  Steps: prompt "set up a repository for a small CLI only I will run"; passes when the profile says
  `script` and no `openspec/` exists; the paid run without and with the skill starts once the
  owner has seen the task.

## Open todos

- owner check: choose-tier baseline not yet run; owner adds a dated approval row to inputs/approvals.md, then runs python tools/scenario_run.py run --change assurance-profile --approval <row-id> --scenario tests/scenarios/meaningfy-building/assurance-profile/choose-tier --runs 3; the without-skill run needs a second scenario folder

## Roadmap

Stage 1: 1.1 to 1.4. Stage 2: 2.1 to 2.7. Stage 3: 3.1 to 3.3.

## Verification

`make validate` green, the `@manual` outline run once per tier, the probes passing.
