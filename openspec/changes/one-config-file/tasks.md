> Derives from: `one-config-file` (`proposal.md`)

Folders: `Q` is `skills/project-setup/assets/templates/quality`, `T` is `tests`. A test that copies
one check script into a folder now copies `skillery_conf.py` beside it; apart from that and the
changes each task names, existing tests keep their assertions. Every test named here runs in
`make test`, part of `make validate`; the CI workflow `validate` is off. Impact: the code index is
1283 commits behind, so the callers below come from a text search of 2026-12-30. After a change
under `Q`, to `scaffold.sh` or to `tools/setup_manifest.py`, run `make bundles`, which regenerates
`quality/setup-manifest.json` (generated, not counted in `Files:`).

## 1. Stage 1: every reader accepts both generations

- [x] 1.1 Write the reader's `parse`, `read`, `tier_of` and `show` · D-2 · D-3 · DEC-2 to DEC-5 · small 110
  Files: `Q/skillery_conf.py`, `T/test_skillery_conf.py`, `T/features/repository-settings.feature`
  Steps:
  1. Write the feature from the scenarios of `specs/repository-settings/spec.md`, each with its `# Proved by:` line.
  2. Write `test_states`, one parametrised failing test over a module-level table `STATES` (the four rows of D-3 and rows 1 to 4 of the error matrix; each row: three texts, the expected style, tier and error), and `test_old_files_are_read_until_6`.
  3. Implement D-2 and D-3; the comment above the key table states the rule of DEC-9; below Python 3.11 the commands print `needs Python 3.11` and exit 2.
  Reuses: `read_optional` and `read_toml` of `Q/check_style.py`, copied here (1.4 removes the originals). Impact: new file, no caller.
  Keep: standard library only; an unknown key stops the new file only. Done when: `pytest tests/test_skillery_conf.py` passes.
- [x] 1.2 Add `move` to the reader · D-8 · DEC-3 · DEC-6 · small 70
  Files: `Q/skillery_conf.py`, `T/test_skillery_conf.py`
  Steps:
  1. Write failing tests over four fixtures built in the test (the shapes of `inputs/failure-case.md`): the files after `move` number 3 where 8 were; each refusal of D-8 step 1, also when the reader runs from another folder than the repository's, and no refusal for an absent script; an inline `gate = [...]` array writes nothing; a new file left by an interrupted move is finished, and a differing one exits 2.
  2. Implement D-8 with one function `compose` that gives the text.
  Reuses: `parse`, `tier_of`. Impact: additions to a file of this change.
  Keep: the old files untouched on every exit 2. Done when: `pytest tests/test_skillery_conf.py` passes.
- [x] 1.3 Install the reader and the style table with every scaffold · D-4 · D-7 · small 6
  Files: `skills/project-setup/scripts/scaffold.sh`, `T/test_project_setup_templates.py`
  Steps: write a failing test that a scaffold of each archetype holds `scripts/quality/skillery_conf.py` and `scripts/quality/development-styles.tsv`, the second equal to `styles.tsv`; add the two `render` lines beside the one of `check_style.py`.
  Reuses: `render`, `STYLES_FILE`. Keep: what the scaffold writes otherwise. Done when: that test passes.
- [x] 1.4 Read the style through the reader and require the style line · D-5 · DEC-7 · small 30
  Files: `Q/check_style.py`, `T/test_check_style.py`, `T/features/development-styles.feature`
  Steps:
  1. Add the scenarios "A misnamed settings file" and "A promoted repository keeps its entries" of the `development-styles` delta to the feature.
  2. Write failing tests: a new file alone, an old file alone and both together (exit 2); a lighter style with no entry; `AGENTS.md` present with no style line under `low-code`; no `AGENTS.md`, no such finding.
  3. In `test_unknown_style`, drop the parameter `entry("setup", "engineered")`: with no `style` key it now reads `engineered` and is a clean case of its own; add `entry("setup", "low-code")` with no key, which gives the "last gate entry" line. The test still proves that an unknown style fails.
  4. Implement the style check of D-5.
  Reuses: `skillery_conf.read`; `entry_findings`, `agents_findings`. Impact: `problems` has one caller, `main`; `record_findings` one, `problems`.
  Keep: every other finding text of today but the file name, "the record holds" included; no `__pycache__` written. Done when: `pytest tests/test_check_style.py tests/test_check_style_present.py` passes.
- [x] 1.5 Read the tier through the reader and check the tier line · D-5 · DEC-7 · small 35
  Files: `Q/check_profile.py`, `T/test_conformance.py`, `T/features/assurance-profile.feature`
  Steps:
  1. Add the scenarios of the modified requirement "The profile check fails an unenforced profile" to the feature.
  2. Write failing tests: no file gives the style's default tier; an override in the new file keeps its `file:line`; `AGENTS.md` names another tier; it names none under Critical; no style table skips that rule; no tier and no style table exits 2.
  3. Change the test of an absent profile with a registry: it expects no finding where it expected the missing-profile line, and still proves what the check says of a repository without a profile.
  4. Implement the profile check of D-5.
  Reuses: `skillery_conf.read`, `tier_of`. Impact: `problems` has one caller, `main`; `profile` is also called by `Q/check_setup.py` and stays until 1.6.
  Keep: the other tests of `T/test_conformance.py` and `T/test_check_profile_present.py`. Done when: both files pass.
- [x] 1.6 Take the setup check's key from the reader · D-5 · small 20
  Files: `Q/check_setup.py`, `Q/check_profile.py`, `T/test_conformance.py`
  Steps: give the shared fixture `scripts/quality/skillery_conf.py` and `development-styles.tsv`, and leave the settings files out of its manifest; write failing tests that a library with only `archetype = "library"` gives the key `library/standard`, that no file gives `product/standard`, and that no registry gives the one missing-file line; change the two tests that expect `quality-profile.toml:1: files: missing` beside a registry to expect no such line (they then prove that a default repository is in order); implement the setup check of D-5; remove `check_profile.profile` once nothing calls it.
  Reuses: `skillery_conf.read`, `tier_of`. Impact: `profile_key`, `profile_lines` and `effective_levels` have one caller each, in the same file.
  Keep: the doc-only key from the Makefile; exit codes; `test_the_rubric_leaves_no_bytecode_in_the_repository`. Done when: `pytest tests/test_conformance.py` passes.
- [x] 1.7 Leave the settings files out of the manifest · D-5 · small 4
  Files: `tools/setup_manifest.py`, `T/test_setup_manifest.py`
  Steps: change the assertion at line 33 to expect none of `skillery-conf.toml`, `development-style.toml`, `quality-profile.toml` in any key's paths; leave the three names out in `_files`; run `make bundles`.
  Reuses: `EXCLUDED_ROOTS`' filter. Impact: `_files` has one caller, in the same file. Keep: every other path of the manifest. Done when: `pytest tests/test_setup_manifest.py` passes; the test still proves what a scaffold of each key holds.
- [x] 1.8 Compare the settings of both sides in the guard · D-6 · DEC-4 · DEC-7
  Files: `Q/check_test_integrity.py`, `T/test_check_test_integrity.py`, `T/features/integrity-guard.feature`
  Steps:
  1. Add the scenarios of the `test-integrity-guard` delta to the feature.
  2. Write failing tests: a file with `tier = "script"` added to a Standard repository; a Critical file deleted; a move, no finding on either path; the move of a default repository (two files deleted, none added), no finding; a first scaffold, no finding; both generations at the merge base, no exit 2; and `settings_of` over the rows of `STATES` (imported from `T/test_skillery_conf.py`) that give a tier.
  3. Change `test_deleted_profile_is_a_finding`: a deleted Critical profile gives one `level lowered: <id>` line per fallen row where a deleted Standard one gave `profile deleted`; it still proves that deleting a profile cannot lower a level unseen.
  4. Implement D-6.
  Reuses: the row comparison of `profile_findings`. Impact: `profile_findings` has one caller, `findings`, which `read` calls once per changed path.
  Keep: standard library only, no import of the reader (the test at lines 1745 to 1754 passes); `test_profile_tier_changes` passes unedited (it proves a lowered and a raised tier in the old file); `--settings` mode; every other rule. Done when: `pytest tests/test_check_test_integrity.py tests/test_check_test_integrity_adversarial.py tests/test_check_test_integrity_present.py` passes.
- [x] 1.9 Load the reader in the status script · D-9 · DEC-8 · small 15
  Files: `skills/development-style/scripts/progress.py`, `T/test_progress.py`
  Steps: write failing tests that `show` gives the low-code block for a new file, for an old file, and one error line for both together and for a missing reader; replace `read_style`'s own read.
  Reuses: `skillery_conf.read`. Impact: `read_style` has one caller, `main`.
  Keep: `development-progress.toml` and its reading. Done when: `pytest tests/test_progress.py` passes.

The riskiest task is 1.8. The tester runs after 1.2 and writes the property of INV-1 and INV-2.

## 2. Stage 2: write only what differs, and say so

- [x] 2.1 Add `init` to the reader · D-7 · DEC-2 · DEC-3 · small 30
  Files: `Q/skillery_conf.py`, `T/test_skillery_conf.py`
  Steps: write failing tests that all defaults write no file, that `low-code` writes `style` and one `setup` entry, that a Critical library writes `tier` and `archetype`, and that an existing file is refused; implement `init` on `compose`.
  Reuses: `compose`, `tier_of`. Impact: additions to a file of this change. Keep: `move`. Done when: `pytest tests/test_skillery_conf.py` passes.
- [x] 2.2 Read the settings with `show` in the scaffold · D-7 · small 25
  Files: `skills/project-setup/scripts/scaffold.sh`, `T/test_project_setup_templates.py`, `T/features/assurance-profile.feature`
  Steps:
  1. In the feature, name the settings in the scenarios of "The profile file records the choice" and add "The default tier of a set-up repository wins too".
  2. Write failing tests: a set-up default repository refuses `--assurance critical`; a repository with old files gets the NOTE, with the template's path when it has no reader; settings lacking a needed `tier` line exit 2 with nothing written; a fresh default scaffold runs with a `python3` stub that fails.
  3. Replace the three `sed` and `awk` reads by the `show` call of D-7, and remove the stop of DD-6 with its test.
  Reuses: `skillery_conf.py show`. Impact: `scaffold.sh` is called by `tools/setup_manifest.py` and the tests.
  Keep: the refusals of a differing `--style` or `--assurance`; the stop of DD-13 with its tests, for both generations. Done when: `pytest tests/test_project_setup_templates.py` passes.
- [x] 2.3 Write the settings with `init` in the scaffold · D-7 · DEC-2 · small 20
  Files: `skills/project-setup/scripts/scaffold.sh`, `T/test_project_setup_templates.py`, `T/test_development_style.py`
  Steps:
  1. Write failing tests: a default product has no settings file and `make check-all` passes; `--style low-code` writes `style` and one `setup` entry; `--assurance critical` on a library writes `tier` and `archetype`; a re-run with `--force` leaves the file as it was (`test_rerun_keeps_the_settings_file`).
  2. Call `init` where the two templates were rendered; name `skillery-conf.toml` in the two `AGENTS.md` lines (`scaffold.sh` lines 228 and 234), match only the prefix `- **Assurance tier:** <tier>` in the warning of line 734, with a failing test that a kept line naming the old file gets no warning, and name the new file in the assertion of `T/test_development_style.py` line 187; correct each existing test that expects an old file to expect the settings of D-2. Such a test still proves the style or the tier the scaffold recorded.
  Reuses: `skillery_conf.py init`. Impact: as 2.2.
  Keep: the decision id rule for a lighter style on Critical. Done when: `pytest tests/test_project_setup_templates.py tests/test_development_style.py tests/test_setup_manifest.py` passes.
- [x] 2.4 Delete the two old templates and correct the Makefile's help texts · D-7 · small 3
  Files: `skills/project-setup/assets/templates/root/development-style.toml.tmpl`, `skills/project-setup/assets/templates/root/quality-profile.toml.tmpl`, `skills/project-setup/assets/templates/root/Makefile.tmpl`
  Steps: delete both templates; in the `##` help texts that name an old file, name `skillery-conf.toml`.
  Reuses: none. Keep: every recipe line. Done when: `pytest tests/test_project_setup_templates.py` passes and a search of `skills/project-setup/assets/templates/root` for the two old names finds nothing.
- [x] 2.5 Name the new file in the two owning skills · D-9 · DEC-3 · small 0
  Files: `skills/development-style/SKILL.md`, `skills/assurance-profile/SKILL.md`, `T/trigger_probes.yaml`
  Steps: in `development-style`, rewrite *The record* for D-2 and promotion steps 2 and 3 for D-9; in `assurance-profile`, name the new file in the description and the body; add one positive probe ("lower mutation to advisory in our skillery-conf.toml") and one near miss ("add a `[tool.ruff]` setting to pyproject.toml"); run `make skill-inventory`.
  Reuses: the present sections. Keep: every rule of both skills; the facets. Done when: `make lint` passes.
- [x] 2.6 Name both files where the style is read first · D-9 · small 0
  Files: `skills/epic-planning/SKILL.md`, `skills/epic-delivery/SKILL.md`, `T/test_low_code_path_text.py`
  Steps: correct the test to expect "If the repository's settings (`skillery-conf.toml`, or `development-style.toml` in a repository not yet moved) say `style = "low-code"`"; change the sentence in both skills.
  Reuses: the sentence. Keep: the rest of it. Done when: `pytest tests/test_low_code_path_text.py` passes; the test still proves that both skills stop in a low-code repository.
- [x] 2.7 State the rule and the upgrade · DEC-5 · DEC-6 · DEC-9 · small 0
  Files: `AGENTS.md`, `CHANGELOG.md`, `skills/project-setup/references/modernizing-existing-projects.md`
  Steps: add under Maintain the bullet "**Repository setting:** one key of `skillery-conf.toml`, read through `skillery_conf.py`; absent means its default"; add the changelog entry with the 6.0.0 end of the old files and RISK-3; add the upgrade steps: in a first pull request copy the newer `scripts/quality/` and re-run the scaffold with `--skip-existing`, adding the tier line or the style line to `AGENTS.md` if RISK-3 applies; once it is merged, run the move in a second (RISK-7).
  Reuses: the present sections. Keep: the GitNexus block of `AGENTS.md`. Done when: `make lint` passes.
- [x] 2.8 Correct the two documentation pages · DEC-5 · small 0
  Files: `docs/modules/ROOT/pages/development/upgrading-to-5.adoc`, `docs/modules/ROOT/pages/bundles/meaningfy-building/conformance-and-drift.adoc`
  Steps: name the new file in each; where a page says a repository "has no `quality-profile.toml`", say it has no tier.
  Reuses: the pages. Keep: their other text. Done when: `make build-docs` and `make lint` pass.
- [x] 2.9 Correct the behaviour scenario that chooses a tier · DEC-2 · small 6
  Files: `T/scenarios/meaningfy-building/assurance-profile/choose-tier/expected.md`, `T/scenarios/meaningfy-building/assurance-profile/choose-tier/score`
  Steps: expect `skillery-conf.toml` with `tier = "script"` (Script is not the default of `engineered`); make `score` look for that file.
  Reuses: the fixture. Keep: `T/scenarios/meaningfy-building/epic-delivery/tester-survivor-rows/input`, an old-generation repository on purpose; the scenario still proves that the Script tier is chosen and no `openspec/` is written. Done when: `python3 tests/scenarios/meaningfy-building/assurance-profile/choose-tier/score` exits 0 in a folder that holds such a file.

## Verification

`make validate` and `make validate-spine` pass. Then the three steps under *Demo* in `proposal.md`,
and the count of the success measure: `pytest tests/test_skillery_conf.py -k move` shows 3 files
where 8 were.
