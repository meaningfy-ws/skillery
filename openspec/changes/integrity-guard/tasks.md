> Derives from: `integrity-guard` (EPIC, `proposal.md`)

Impact (2026-12-19, upstream): every symbol is new; `_scaffold` (test helper): 0 impacted, risk
UNKNOWN; `scaffold.sh` and prose are outside the index. No HIGH or CRITICAL.
S = `skills/project-setup/assets/templates/quality/check_test_integrity.py`; T =
`tests/test_check_test_integrity.py` (fixture git repositories in `tmp_path`, the script run as
`python3 S`, as TC-07). Each test is written first.

## 1. The script

- [x] 1.1 Reader, lift and exits · D-1 · D-3 · D-5 · DEC-3 · DEC-5 · small 70
  Files: S, T
  Tests: the first six error-matrix rows; `test_clean_tree_prints_nothing`; `test_lift_is_per_path`
  (INV-4, Hypothesis); `test_all_commits_since_merge_base_count`. Done when: they pass.
- [x] 1.2 Scenarios and gate configs (K4, K6 files) · D-2 · DEC-4 · small 25
  Files: S, T
  Tests: `test_untracked_feature_is_found`; one case per K6 file (a nested `conftest.py` and
  `scripts/quality/check_test_integrity.py` included) changed and deleted, each without and with a
  decision line. Keep: 1.1's tests.
- [x] 1.3 Tests removed and fewer assertions (K1, K2), riskiest · D-2 · DEC-4 · small 60
  Files: S, T
  Tests: `test_removed_assertion_is_found`, `test_renamed_file_removes_its_tests`,
  `test_deleted_file_lists_each_test`, `test_strengthening_is_clean` (INV-2, Hypothesis), a string
  holding "assert" not counted.
- [x] 1.4 Skip markers and suppressions (K3) · D-2 · DEC-4 · small 30
  Files: S, T
  Tests: skip, skipif, xfail, quarantine with and without a link; `importorskip` and `which(`
  exempt; `suppressions added: 2` last line with exit 0; no line when none.
- [x] 1.5 Contracts (K5) · D-2 · DEC-4 · small 30
  Files: S, T
  Tests: a removed `@icontract.require`, a changed `@model_validator` argument, a moved function
  keeping its decorators (clean), a test file's decorator ignored.
- [x] 1.6 Makefile and profile (K6 Makefile, K7) · D-2 · D-4 · DEC-6 · small 50
  Files: S, T
  Tests: a target moved from `CHECKS` to `ADVISORY`; `--cov-fail-under` 80 → 70; a target added
  (clean); `test_profile_finding_iff_a_level_falls` (INV-3, Hypothesis);
  `test_deleted_profile_is_a_finding`; an override's `decision` lifts its row; the profile and
  registry rows of the error matrix.

## 2. Wiring and the checker

- [x] 2.1 Registry row and target · D-6 · DEC-2 · small 5
  Files: `skills/assurance-profile/assets/tiers.tsv`, `skills/project-setup/assets/templates/root/Makefile.tmpl`, `tests/test_assurance_profile.py`
  Tests: `test_standard_and_critical_check_lists_hold_check_integrity`, Script's not. Keep:
  `test_every_make_target_is_a_makefile_target`, INV-1 to INV-3 of `assurance-profile`.
- [x] 2.2 Install the script · D-6 · DEC-2 · small 2
  Files: `skills/project-setup/scripts/scaffold.sh`, `tests/test_project_setup_templates.py`
  Tests: `test_code_archetypes_get_the_integrity_script`; doc-only does not.
- [x] 2.3 The checker runs the guard · D-7 · DEC-1 · small 0
  Files: `skills/stage-check/SKILL.md`, `skills/epic-delivery/references/stage-loop.md`, `tests/features/integrity-guard.feature`
  Steps: the feature first: one scenario per spec scenario of `test-integrity-guard`, each header
  naming its test in T, and "the checker runs the base's copy and meets an unlifted line" naming
  item 1. Done when: `make lint`
  green; `epic-delivery/SKILL.md` unchanged.
- [x] 2.4 Rule pointer and changelog · D-8 · DEC-3 · small 0
  Files: `skills/assurance-profile/SKILL.md`, `CHANGELOG.md`
  Done when: one sentence added; Added line "integrity-guard: `make check-integrity` fails a weakened
  test, scenario, contract or gate without a decision id".

## 3. One sign-off rule

U = `tests/test_sign_off_text.py`: no line of its file list matches
`signs? (them |the scenarios )?off|sign-off` outside a line holding `R-0033` or the heading cited by
CHK-10.

- [x] 3.1 `bdd-gherkin` and `epic-planning` · D-8 · DEC-1 · small 0
  Files: `skills/bdd-gherkin/SKILL.md`, `skills/epic-planning/SKILL.md`, U
  Done when: U passes for both; `epic-planning` prose measured before and after, after ≤ before − 70.
- [x] 3.2 CHK-68 · D-8 · DEC-1 · small 0
  Files: `skills/test-strategy/references/inventory.md`, `skills/test-strategy/references/shaping.md`, U
  Done when: U passes; no other row of either file changed (`git diff` shows two hunks).
- [ ] 3.3 Doc templates · D-8 · DEC-1 · small 0
  Files: `skills/project-setup/assets/templates/docs/modules/ROOT/pages/develop/agents.adoc`, `testing.adoc`, U
  Done when: U passes over the whole list.

## Roadmap

Stage 1: 1.1 to 1.6. Stage 2: 2.1 to 2.4. Stage 3: 3.1 to 3.3, merged into stage 2 when the count
allows (`small_stage.max_added_lines` 150).

## Verification

`make validate` green; T, U and the template tests pass; `openspec validate integrity-guard --strict`.
