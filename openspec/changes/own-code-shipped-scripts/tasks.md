> Derives from: the EPIC `own-code-shipped-scripts` in `proposal.md`; the design is `design.md`

One pull request per stage, stages in order (D-7); delivery may start now: `own-code-gate` is
archived. `EV` is `openspec/changes/own-code-shipped-scripts/evidence`. Paths of scripts are under
`skills/`; `SC` is `project-setup/assets/templates/quality`, the scaffold's checks.

- `PIN` is D-3: run coverage on the task's files with the test files that name them (the
  mutation run where coverage sees none of a script's lines), write a test
  of the present behaviour for each missed line the task will change, in the file D-3 names
  (one per cleaned file; `tests/test_<package>_<module>_present.py` in a package), and commit it
  before any cleaning.
- `QA` is D-2: delete the task's codes from its files' keys in `ruff.toml`, fix by D-5's rows, run
  `make format`, commit both; a code that stays goes back in the key.
- A cleaning task is `PIN` then `QA` for every code in its files' keys (`EV/baseline.md`) unless it
  names its codes. `ruff.toml` and the task's present-test files come beside its `Files:`.
- Every cleaning task is done when `ruff check <its files>` reports nothing with the keys as the
  task left them, the test files that name its files pass unchanged, `make check-own-code` is
  green, and each code it left has its reason noted for the stage's report.
- Before a stage's first edit the lead reads the open pull requests (D-7) and takes D-4's base
  values. Before its pull request the lead runs `make bundles`, writes `EV/compare-<stage>.md`
  (D-4), adds one line to `CHANGELOG.md` naming each changed file that a scaffold copies, and runs
  `make validate`.
- Impact: none run at planning (RISK-8). The riskiest task is 13.3.

## 1. Stage 1: the assumptions, and seven helper skills

- [x] 1.1 Confirm the assumptions · D-1 · DEC-6
  Files: `EV/baseline.md`
  Steps: 1. For A-1 to A-5 write "holds" or "fails" with the command and its output; undo each
  trial edit in the working tree. 2. Search `skills/` (scripts and each skill's `references/` and
  `SKILL.md`) for a stated Python version and write one row per script that states one.
  3. On a failed assumption: stop, log it in `EV/decisions-log.md`, return the PLAN to the planner.
  Reuses: `make check-own-code`, `make bundles`, the pinned `fermut`; no script.
  Keep: no other file changes. Done when: each assumption has a verdict and the working tree is
  clean but for `EV/baseline.md`.
- [x] 1.2 Clean three single helpers · D-2 · D-3 · D-5 · DEC-1 · small 25
  Files: `service-reliability/scripts/decide_action.py`, `development-style/scripts/progress.py`, `stack-operations/scripts/check_stack.py`
  Steps: the cleaning task. Reuses: `tests/test_devops_action_policy.py` and the other test files
  that name them.
  Keep: INV-1 to INV-3; `check_stack.py` runs on Python 3.8 (D-5's row on annotations); `BLE001`
  stays in two keys. Done when: as every cleaning task.
- [x] 1.3 Clean the model and trace helpers · D-2 · D-3 · D-5 · DEC-1 · small 40
  Files: `linkml-engineering/scripts/linkml_neo4j/gen_neo4j_constraints.py`, `product-discovery/assets/template/scripts/prepare_model.py`, `product-discovery/scripts/check_draft_trace.py`
  Steps: the cleaning task. Reuses: the test files that name them.
  Keep: INV-1 to INV-3; `prepare_model.py` is copied into prototypes: the changelog line names it.
  Done when: as every cleaning task.
- [x] 1.4 Clean the `formal-reasoning` scripts · D-2 · D-3 · D-5 · DEC-1
  Files: `formal-reasoning/scripts/check_env.py`, `formal-reasoning/scripts/run_rules.py`
  Steps: the cleaning task. Reuses: the test file that names them.
  Keep: INV-1 to INV-3; the import of `clingo` stays inside its function. Done when: as every
  cleaning task.
- [x] 1.5 Clean the `test-suite-care` scripts · D-2 · D-3 · D-5 · DEC-1 · small 25
  Files: `test-suite-care/scripts/overlap.py`, `test-suite-care/scripts/phase_times.py`, `test-suite-care/scripts/refresh_map.py`
  Steps: the cleaning task. Reuses: the test file that names them.
  Keep: INV-1 to INV-3. Done when: as every cleaning task.

## 2. Stage 2: `session-retrospective`

- [x] 2.1 Clean `agent_audit.py` · D-2 · D-3 · D-5 · DEC-1
  Files: `session-retrospective/scripts/agent_audit.py`
  Steps: the cleaning task. Reuses: the test file that names it.
  Keep: INV-1 to INV-3; the printed text of every report line. Done when: as every cleaning task.
- [x] 2.2 Clean `epic_report.py` · D-2 · D-3 · D-5 · DEC-1
  Files: `session-retrospective/scripts/epic_report.py`
  Steps: the cleaning task; `aggregate`, `write_tables` and `write_signals` are split by D-5's
  structure row. Reuses: the test file that names it.
  Keep: INV-1 to INV-3; the bytes of the written tables. Done when: as every cleaning task.
- [x] 2.3 Clean `session_digest.py` · D-2 · D-3 · D-5 · DEC-1
  Files: `session-retrospective/scripts/session_digest.py`
  Steps: the cleaning task; `parse_stream` and `digest` are split by D-5's structure row.
  Reuses: the test file that names it.
  Keep: INV-1 to INV-3; `TID251` stays; a structure code stays only by D-5's three routes. Done
  when: as every cleaning task.

## 3. Stage 3: `portfolio`

- [x] 3.1 Write the contract suites of the three `portfolio` ports · D-6 · DEC-2 · INV-4
  Files: `tests/portfolio_contracts.py`, `tests/test_portfolio_contracts.py`
  Steps: 1. Write `SpineReaderContract`, `GitHistoryContract` and `RoadmapReaderContract` from the
  docstrings of `epic-portfolio-review/scripts/portfolio/ports.py`. 2. Write the six test classes
  of D-6's first three rows and the three wrong-kind tests.
  Reuses: the fakes of `tests/test_portfolio_services.py` and the folders and repositories that
  `tests/test_portfolio_adapters.py` builds, imported, not copied.
  Keep: no file under `skills/` and no existing test changes. Done when: the six classes pass, the
  three wrong-kind tests fail as expected (`xfail`, strict), and `ruff check` on the two files,
  which enter no list, reports nothing.
- [x] 3.2 Clean the three adapters · D-2 · D-3 · D-5 · DEC-1 · small 30
  Files: `epic-portfolio-review/scripts/portfolio/adapters/git.py`, `…/adapters/roadmap.py`, `…/adapters/spine.py`
  Steps: the cleaning task. Reuses: `tests/test_portfolio_adapters.py`, the suites of 3.1.
  Keep: INV-1 to INV-4; `TID251` and `BLE001` stay. Done when: as every cleaning task.
- [x] 3.3 Clean the models and two services · D-2 · D-3 · D-5 · DEC-1 · small 20
  Files: `epic-portfolio-review/scripts/portfolio/models.py`, `…/services/references.py`, `…/services/status.py`
  Steps: the cleaning task. Reuses: `tests/test_portfolio_services.py`.
  Keep: INV-1 to INV-3; `Unavailable` keeps its name where a test or the report prints it
  (D-5's row `N818`). Done when: as every cleaning task.
- [x] 3.4 Clean `tickets.py` and the command · D-2 · D-3 · D-5 · DEC-1 · small 10
  Files: `epic-portfolio-review/scripts/portfolio/services/tickets.py`, `epic-portfolio-review/scripts/portfolio_facts.py`
  Steps: the cleaning task. Reuses: `tests/test_portfolio_facts.py`.
  Keep: INV-1 to INV-3; `tests/test_portfolio_layers.py` passes unchanged. Done when: as every
  cleaning task.

## 4. Stage 4: `platform_state`

- [x] 4.1 Write the contract suite of `PlatformTool` · D-6 · DEC-2 · INV-4
  Files: `tests/platform_contracts.py`, `tests/test_platform_contracts.py`
  Steps: 1. Write `PlatformToolContract` from the docstrings of
  `platform-realisation/scripts/platform_state/port.py`. 2. Write the four test classes of D-6's
  row and the wrong-kind test.
  Reuses: `tests/platform_fake.py` and the fake servers of the three `tests/test_platform_adapter_*.py`.
  Keep: no file under `skills/` and no existing test changes; no live system is called. Done
  when: the four classes pass and the wrong-kind test fails as expected.
- [x] 4.2 Write the suites of `ReferenceSource`, `RowStore` and `Scanner` · D-6 · DEC-2 · INV-4
  Files: `tests/platform_contracts.py`, `tests/test_platform_contracts.py`
  Steps: 1. Add the three contract classes. 2. Add the eight test classes of D-6's last three rows
  and the three wrong-kind tests.
  Reuses: `Ids`, `NocoDB`, `FakeRows`, `_NoScanner` and the test `Scanner`, from the files where
  they are.
  Keep: `_Tool` inherits nothing; the `Gitleaks` class skips where the tool is absent. Done when:
  the eight classes pass or skip as D-6 says, and the three wrong-kind tests fail as expected.
- [ ] 4.3 Clean the Appsmith and n8n adapters · D-2 · D-3 · D-5 · DEC-1
  Files: `platform-realisation/scripts/platform_state/adapters/appsmith.py`, `…/adapters/n8n.py`
  Steps: the cleaning task. Reuses: their adapter tests, the suites of 4.1.
  Keep: INV-1 to INV-4; `TID251` stays. Done when: as every cleaning task.
- [ ] 4.4 Clean the NocoDB adapter · D-2 · D-3 · D-5 · DEC-1
  Files: `platform-realisation/scripts/platform_state/adapters/nocodb.py`
  Steps: the cleaning task. Reuses: `tests/test_platform_adapter_nocodb.py`, the suites.
  Keep: INV-1 to INV-4; `load --destroy` still refuses to remove a table; `TID251` stays. Done
  when: as every cleaning task.
- [ ] 4.5 Clean the command, the demo and the models · D-2 · D-3 · D-5 · DEC-1 · small 30
  Files: `platform-realisation/scripts/platform_state/cli.py`, `…/demo.py`, `…/models.py`
  Steps: the cleaning task. Reuses: `tests/test_platform_state_cli.py`, `…_demo.py`, `…_models.py`.
  Keep: INV-1 to INV-3; `cli.py` prints exception names: `N818` stays for a class it can print;
  `BLE001` stays. Done when: as every cleaning task.
- [ ] 4.6 Clean the secret gate and the services · D-2 · D-3 · D-5 · DEC-1
  Files: `platform-realisation/scripts/platform_state/secrets.py`, `…/services.py`
  Steps: the cleaning task. Reuses: `tests/test_platform_state_secrets.py`, `…_load.py`, `…_capture.py`.
  Keep: INV-1 to INV-4; the gate refuses what it refused; `TID251` stays. Done when: as every
  cleaning task.

## 5. Stage 5: the scaffold's records and conformance checks

- [ ] 5.1 Clean the three records checks · D-2 · D-3 · D-5 · DEC-1
  Files: `SC/check_records.py`, `SC/render_records.py`, `SC/flip_records.py`
  Steps: the cleaning task. Reuses: the test files that name them.
  Keep: INV-1 to INV-3; each finding line's text; `make check-records` is green. Done when: as
  every cleaning task.
- [ ] 5.2 Clean the specs projection and two small checks · D-2 · D-3 · D-5 · DEC-1 · small 30
  Files: `SC/project_specs.py`, `project-setup/assets/templates/docs/stage_use_cases.py`, `SC/artefact_checks.py`
  Steps: the cleaning task. Reuses: the test files that name them.
  Keep: INV-1 to INV-3; `make check-specs` is green. Done when: as every cleaning task.
- [ ] 5.3 Clean the contract and fit checks · D-2 · D-3 · D-5 · DEC-1 · small 30
  Files: `SC/check_contracts.py`, `SC/check_port_contracts.py`, `SC/check_fit.py`
  Steps: the cleaning task. Reuses: `tests/test_port_contracts.py` and the others that name them.
  Keep: INV-1 to INV-3; the exit codes of each check; `TID251` stays in `check_fit.py`. Done
  when: as every cleaning task.

## 6. Stage 6: the scaffold's other checks and templates

- [ ] 6.1 Clean the page, profile and style checks · D-2 · D-3 · D-5 · DEC-1 · small 40
  Files: `SC/check_page.py`, `SC/check_profile.py`, `SC/check_style.py`
  Steps: the cleaning task. Reuses: the test files that name them.
  Keep: INV-1 to INV-3; both profile and style checks still need Python 3.11 and say so; the
  date of `check_page.py` stays the local date (D-5's row `DTZ011`). Done when: as every
  cleaning task.
- [ ] 6.2 Clean the setup check, the import-contract deriver and the sources check · D-2 · D-3 · D-5 · DEC-1
  Files: `SC/check_setup.py`, `SC/derive_importlinter.py`, `SC/external_sources.py`
  Steps: the cleaning task. Reuses: the test files that name them.
  Keep: INV-1 to INV-3; `check_setup.py` prints exception names (D-5's row `N818`). Done when:
  as every cleaning task.
- [ ] 6.3 Clean the test templates · D-2 · D-3 · D-5 · DEC-1 · small 20
  Files: `project-setup/assets/templates/test-queue/test_lanes.py`, `project-setup/assets/templates/tests/changed.py`, `project-setup/assets/templates/tests/mutate_changed.py`
  Steps: the cleaning task. Reuses: `tests/test_test_suite_care.py` and the others that name them.
  Keep: INV-1 to INV-3; a placeholder such as `<<PACKAGE>>` is not touched. Done when: as every
  cleaning task.

## 7. Stage 7: the integrity guard, alone

- [ ] 7.1 Test the guard's lines that will change · D-3 · DEC-3
  Files: `tests/test_check_test_integrity_present.py`, `EV/compare-7.md`
  Steps: 1. `PIN` for `SC/check_test_integrity.py`. 2. Run the mutation command of D-3 with its
  test files that name it; write the counts. 3. Write a test for each surviving mutant in a line that
  7.2 or 7.3 will change.
  Reuses: `tests/test_check_test_integrity.py`; the pinned `fermut`.
  Keep: the script and the existing tests unchanged; `.fermut/` removed. Done when: the new tests
  pass on the unchanged script and each such mutant is killed or named as unreachable.
- [ ] 7.2 Name the guard's constants and fix its small findings · D-2 · D-5 · DEC-1
  Files: `SC/check_test_integrity.py`
  Steps: `QA` for `PLR2004`, `B905` and `N818`. Reuses: the tests of 7.1.
  Keep: INV-1 to INV-3; standard library only (INV-2's test). Done when: as every cleaning task,
  for these codes.
- [ ] 7.3 Split the guard's complex functions · D-2 · D-5 · DEC-1
  Files: `SC/check_test_integrity.py`
  Steps: `QA` for `C901`, by D-5's structure row. Reuses: the tests of 7.1.
  Keep: INV-1 to INV-3; the order of the printed findings. Done when: as every cleaning task, and
  `make check-own-code`, which runs this script, is green.

## 8. Stage 8: `rulebook`

- [ ] 8.1 Test the lines of `rules.py` that will change · D-3 · DEC-3
  Files: `tests/test_rules_present.py`
  Steps: `PIN` for `rulebook/scripts/rules.py`, for the lines 8.2 and 8.3 will change.
  Reuses: the test files that name `rules.py`.
  Keep: the script and the existing tests unchanged. Done when: the new tests pass on the
  unchanged script.
- [ ] 8.2 Name the constants of `rules.py` and fix its small findings · D-2 · D-5 · DEC-1
  Files: `rulebook/scripts/rules.py`
  Steps: `QA` for `PLR2004`, `B904`, `DTZ011`, `E731` and `N818`. Reuses: the tests of 8.1.
  Keep: INV-1 to INV-3; exit codes 3 and 4 and every printed line; it runs on Python 3.11 with
  nothing else; `TID251` stays. Done when: as every cleaning task, for these codes.
- [ ] 8.3 Split the long functions of `rules.py` · D-2 · D-5 · DEC-1
  Files: `rulebook/scripts/rules.py`
  Steps: `QA` for `C901`, `PLR0912` and `PLR0915`, by D-5's structure row. Reuses: the tests of 8.1.
  Keep: INV-1 to INV-3; the help text of every subcommand (D-4's row); a structure code stays
  only by D-5's three routes. Done when: as every cleaning task, for these codes.

## 9. Stage 9: the git scripts and the two hook scripts

- [ ] 9.1 Clean the branch scripts · D-2 · D-3 · D-5 · DEC-1
  Files: `meaningfy-git-workflow/scripts/branch_state.py`, `…/census.py`, `…/closeout.py`
  Steps: the cleaning task. Reuses: `tests/test_branch_state.py`, `tests/test_branch_census.py`,
  the two `tests/test_branch_closeout*.py`.
  Keep: INV-1 to INV-3; `closeout.py` deletes only what it deleted. Done when: as every cleaning
  task.
- [ ] 9.2 Clean the stage feed and the stop gate · D-2 · D-3 · D-5 · DEC-1 · small 30
  Files: `epic-delivery/scripts/stage-feed.py`, `epic-delivery/scripts/stop-gate.py`
  Steps: the cleaning task. Reuses: `tests/test_stage_feed.py`, `tests/test_stop_gate.py`.
  Keep: INV-1 to INV-3; `BLE001` and `TID251` stay; a hook's exit code and output decide what a
  session may do. Done when: as every cleaning task.

## 10. Stage 10: the worktree claim, alone

- [ ] 10.1 Test the claim's lines that will change · D-3 · DEC-3
  Files: `tests/test_worktree_claim_present.py`, `EV/compare-10.md`
  Steps: as 7.1, for `meaningfy-git-workflow/scripts/worktree_claim.py` with the seven test
  files that name it.
  Reuses: `tests/test_worktree_claim.py` and the six others; the pinned `fermut`.
  Keep: the script and the existing tests unchanged. Done when: as 7.1.
- [ ] 10.2 Clean the claim · D-2 · D-5 · DEC-1
  Files: `meaningfy-git-workflow/scripts/worktree_claim.py`
  Steps: `QA` for every code in its key. Reuses: the tests of 10.1.
  Keep: INV-1 to INV-3; a live claim is never read as dead (issue 741); the help text of `take`,
  `release` and `show`; `TID251` stays. Done when: as every cleaning task.
- [ ] 10.3 Compare the claim with the installed release · D-9 · DEC-4 · small 0
  Files: `EV/compare-10.md`
  Steps: 1. Build the folder `NEW` of D-9. 2. Run D-9's first command for `OLD` and for `NEW`.
  3. Write the two results and each difference with its cause.
  Reuses: the scripts themselves, read-only (`--peek`); no script is written.
  Keep: nothing is claimed, merged, released or installed. Done when: the two results are equal
  on a base that is not red, or the error matrix's row was applied.

## 11. Stage 11: the hand-over check, alone

- [ ] 11.1 Test the hand-over check's lines that will change · D-3 · DEC-3
  Files: `tests/test_check_handover_present.py`, `EV/compare-11.md`
  Steps: as 7.1, for `epic-delivery/scripts/check-handover.py` with the two test files that
  name it.
  Reuses: `tests/test_handover.py`, `tests/test_check_handover_pr.py` (and their helper
  `tests/gh_fake.py`, which is no test file); the pinned `fermut`.
  Keep: the script and the existing tests unchanged. Done when: as 7.1.
- [ ] 11.2 Clean the hand-over check · D-2 · D-5 · DEC-1 · small 25
  Files: `epic-delivery/scripts/check-handover.py`
  Steps: `QA` for every code in its key. Reuses: the tests of 11.1.
  Keep: INV-1 to INV-3; the stage gate's verdicts. Done when: as every cleaning task.

## 12. Stage 12: the lead's automations, alone

- [ ] 12.1 Test the automation's lines that will change · D-3 · DEC-3
  Files: `tests/test_lead_automation_present.py`, `EV/compare-12.md`
  Steps: as 7.1, for `epic-delivery/scripts/lead-automation.py` with the two test files that
  name it.
  Reuses: `tests/test_lead_automation.py`, `tests/test_lead_without_orca_page.py`; the pinned
  `fermut`.
  Keep: the script and the existing tests unchanged. Done when: as 7.1.
- [ ] 12.2 Clean the automation · D-2 · D-5 · DEC-1 · small 15
  Files: `epic-delivery/scripts/lead-automation.py`
  Steps: `QA` for every code in its key. Reuses: the tests of 12.1.
  Keep: INV-1 to INV-3; the shell text it writes, byte for byte; `TID251` stays. Done when: as
  every cleaning task.
- [ ] 12.3 Compare the automation with the installed release · D-9 · DEC-4 · small 0
  Files: `EV/compare-12.md`
  Steps: 1. Build the folder `NEW` of D-9. 2. Run D-9's second command for `OLD` and for `NEW`.
  3. Write the two scripts' difference.
  Reuses: the script itself (`--form cron`, which only prints); no script is written.
  Keep: nothing is installed in cron or in Orca. Done when: the two printed scripts differ only
  in the folder, or the error matrix's row was applied.

## 13. Stage 13: the lead's precheck, alone, and the close

- [ ] 13.1 Test the precheck's lines that will change · D-3 · DEC-3
  Files: `tests/test_lead_precheck_present.py`, `EV/compare-13.md`
  Steps: as 7.1, for `epic-delivery/scripts/lead-precheck.py` with the three test files that
  name it.
  Reuses: `tests/test_lead_precheck.py`, `tests/test_lead_precheck_adversarial.py`,
  `tests/test_lead_automation.py`; the pinned `fermut`.
  Keep: the script and the existing tests unchanged. Done when: as 7.1.
- [ ] 13.2 Let the gate's probe pass with no listed file · D-10 · DEC-7 · small 0
  Files: `tests/test_own_code_gate.py`
  Steps: remove the line `assert listed` from
  `test_a_listed_file_is_held_to_the_rules_it_is_not_listed_for`.
  Reuses: the test as it is.
  Keep: every other line of the file; `assert unlisted` stays. Done when: the test passes with the
  keys as they are, and with every `PLR2004` removed from the keys in the working tree (then put
  back).
- [ ] 13.3 Clean the precheck · D-2 · D-5 · DEC-1
  Files: `epic-delivery/scripts/lead-precheck.py`
  Steps: `QA` for every code in its key; `overlay_branches`, `choose` and `main` by D-5's
  structure row. Reuses: the tests of 13.1.
  Keep: INV-1 to INV-3; the import of `skillery_roadmap` and its fallback; `BLE001` and `TID251`
  stay. Done when: as every cleaning task.
- [ ] 13.4 Compare the unattended scripts with the installed release · D-9 · DEC-4 · small 0
  Files: `EV/compare-13.md`
  Steps: 1. Build the folder `NEW` of D-9. 2. Run D-9's two commands for `OLD` and for `NEW`.
  3. Write the four results and each difference with its cause.
  Reuses: the scripts themselves, read-only (`--peek`, `--form cron`); no script is written.
  Keep: nothing is claimed, merged, released or installed. Done when: on a base that is not red,
  step 1's results are equal and step 2's differ only in the folder, or the error matrix's row
  was applied.
- [ ] 13.5 Write the close · D-4 · D-5 · DEC-1 · small 0
  Files: `EV/close.md`
  Steps: 1. List the keys of `ruff.toml` under `skills/`. 2. Write each row of the success measure
  of `proposal.md` with its figure and command, each key that stays with code and reason from the
  thirteen `EV/compare-*.md`, each script held back (D-7), and "no type check of `skills/`"
  as not done (RISK-6).
  Reuses: `EV/baseline.md`, the comparison files.
  Keep: no key or code added. Done when: every key under `skills/` is named in `EV/close.md` and
  `make validate` is green; the acceptance demo follows `epic-delivery`.

## Verification

`make validate` green on each stage's head, D-4's rows holding per stage, each scenario of
`features/own-code-shipped-scripts.feature` shown by the check it names, and the demo of the EPIC
accepted.
