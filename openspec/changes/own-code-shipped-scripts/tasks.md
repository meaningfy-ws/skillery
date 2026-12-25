> Derives from: the EPIC `own-code-shipped-scripts` in `proposal.md`

Each stage from 2 to 24 runs in two passes (D-7): pass 1 is step 1 of each of its Clean tasks and
ends in the pins pull request, merged with `make validate` green; pass 2 is their other steps and
the Delist task, and ends in the cleaning pull request. Paths: `EV` is this change's `evidence/`; `RUFF` and `MYPY`
are the two settings files of the lists (A-1; task 1.1 names them); `Q` is
`skills/project-setup/assets/templates/quality`, `TT` is `skills/project-setup/assets/templates`,
`PF` is `skills/epic-portfolio-review/scripts/portfolio`, `PS` is
`skills/platform-realisation/scripts/platform_state`, `ED` is `skills/epic-delivery/scripts`, `GW` is
`skills/meaningfy-git-workflow/scripts`, `SR` is `skills/session-retrospective/scripts`.

Impact: no task renames or removes a name another file imports (D-3 step 2), so no caller changes.
The planner ran no `impact`: the index was stale and the symbols a cleaning splits are private.
Task 1.1 runs it on the names shipped scripts import from each other.

Two task forms recur. Their lines are written once here and hold for every task of that form.

- **Clean** `<scripts>` with `<tests>` · D-2 · D-3 · DEC-1 · DEC-3.
  Steps: 1. Pin each script (D-2), in pass 1. 2. Clean it (D-3). 3. Leave what cannot be fixed
  (D-5) and name it in the hand-back.
  Reuses: the named test files. Keep: INV-1, INV-2, INV-3; no existing test changed.
  Done when: D-2's two finding commands report nothing in the task's scope but held findings (the
  scope is every finding, unless the title narrows it to Ruff's, to a split or to types), D-3
  step 4 leaves no survivor on a changed line but a waived one, D-3 step 5 holds and the script's
  tests pass.
- **Delist** · D-4 · DEC-1 · small 0. Files: `RUFF`, `MYPY`, `EV/pinning.md`.
  Steps: 1. Remove the stage's files from the lists, except for a held rule. 2. Write the stage's
  rows: mutants, survivors on listed lines, tests added, survivors waived with their reason, and
  under "Held" each held finding. 3. Run `make bundles` (the setup manifest hashes the scaffold's
  checks; generated), then `make validate`.
  Reuses: the lists of `own-code-gate` DEC-3; `make bundles`. Keep: the settings above the lists.
  Done when: neither list names the stage's files beyond held rules, and `make validate` is green.

## 1. Stage 1: confirm the assumptions and the method

- [ ] 1.1 Measure the baselines again and confirm A-1 to A-8 · D-1 · DEC-6
  Files: `EV/baseline.md`
  Steps: 1. Read the two lists and write, per file under `skills/`, its listed rules and its lowest
  Python (the version its skill or its own text states, else 3.11). 2. Check each assumption against
  the archived change it waits on, and write the verdict beside it. 3. Run `impact` on the names a
  shipped script imports from another. 4. Count the tests that pass.
  Reuses: `EV/baseline.md`, the planner's table. Keep: no code changed.
  Done when: each assumption but A-4 reads "holds" or "fails: <what>". On one "fails", or a HIGH
  impact, stop: the lead revises the PLAN or asks for a re-shape before stage 2.
- [ ] 1.2 Try the pin on the largest and the slowest script · D-2 · DEC-3
  Files: `EV/pinning.md`
  Steps: 1. Run D-2 steps 1 and 2 on `skills/rulebook/scripts/rules.py` and on
  `Q/check_records.py`. 2. Record per script the minutes, the mutants, the survivors on listed lines
  and how many of those cannot be observed.
  Reuses: `fermut`, as `TT/tests/mutate_changed.py` calls it. Keep: no code changed.
  Done when: both rows exist and A-4 has its verdict. A run over 60 minutes after sharding, or more
  unobservable than observable survivors, fails A-4: stop as in 1.1; nothing is cleaned.
- [ ] 1.3 Add the test of the imports and the paths · D-3 · DEC-1 · small 0
  Files: `tests/test_shipped_scripts_unchanged.py`
  Steps: 1. Write `test_third_party_imports`: per tracked `.py` under `skills/`, the modules it
  imports from outside the standard library and its own folder equal a table in the test. 2. Write
  `test_paths`: the 70 paths of the table exist and no other `.py` is tracked under `skills/`.
  Reuses: new, because no test holds INV-2 or INV-3. Keep: the table as measured before stage 2.
  Done when: both pass, and each fails on a tried change (an added `import yaml`, a renamed file).

## 2. Stage 2: `service-reliability`

- [ ] 2.1 Clean `decide_action.py`
  Files: `skills/service-reliability/scripts/decide_action.py`, `tests/test_devops_action_policy.py`
- [ ] 2.2 Delist, then try the gate once
  Steps, after the form's: add `if len(sys.argv) == 7: pass` to the delisted script, see
  `make validate` fail naming the file, the line and `PLR2004`, discard the line, and record it in
  `EV/pinning.md`. Not seen: A-1 fails; stop.

## 3. Stage 3: `development-style`

- [ ] 3.1 Clean `progress.py`
  Files: `skills/development-style/scripts/progress.py`, `tests/test_progress.py`
- [ ] 3.2 Delist

## 4. Stage 4: `stack-operations`

- [ ] 4.1 Clean `check_stack.py`
  Files: `skills/stack-operations/scripts/check_stack.py`, `tests/test_devops_check_stack.py`
- [ ] 4.2 Delist

## 5. Stage 5: `linkml-engineering`

- [ ] 5.1 Clean the two generators
  Files: `skills/linkml-engineering/scripts/linkml_neo4j/gen_neo4j_constraints.py`,
  `skills/linkml-engineering/scripts/linkml_neo4j/gen_neomodel.py`, `tests/test_linkml_neo4j_generators.py`
- [ ] 5.2 Delist

## 6. Stage 6: `product-discovery`

- [ ] 6.1 Clean `prepare_model.py`
  Files: `skills/product-discovery/assets/template/scripts/prepare_model.py`, `tests/test_prepare_model.py`
- [ ] 6.2 Clean `check_draft_trace.py`
  Files: `skills/product-discovery/scripts/check_draft_trace.py`, `tests/test_draft_trace.py`
- [ ] 6.3 Delist
- [ ] 6.4 Name `prepare_model.py` in the changelog, as 14.8: a prototype copies it · DEC-1 · small 0
  Files: `CHANGELOG.md`

## 7. Stage 7: `formal-reasoning`

- [ ] 7.1 Clean `check_env.py` and `run_rules.py`
  Files: `skills/formal-reasoning/scripts/check_env.py`, `skills/formal-reasoning/scripts/run_rules.py`,
  `tests/test_formal_reasoning.py`
- [ ] 7.2 Delist

## 8. Stage 8: `test-suite-care`

- [ ] 8.1 Clean `overlap.py` and `phase_times.py`
  Files: `skills/test-suite-care/scripts/overlap.py`, `skills/test-suite-care/scripts/phase_times.py`,
  `tests/test_test_suite_care.py`
- [ ] 8.2 Clean `refresh_map.py`
  Files: `skills/test-suite-care/scripts/refresh_map.py`, `tests/test_test_suite_care.py`
- [ ] 8.3 Delist

## 9. Stage 9: `session-retrospective`

- [ ] 9.1 Clean `session_digest.py`: Ruff findings and its two long functions
  Files: `SR/session_digest.py`, `tests/test_session_retrospective.py`
- [ ] 9.2 Clean `session_digest.py`: types
  Files: `SR/session_digest.py`, `tests/test_session_retrospective.py`
- [ ] 9.3 Clean `epic_report.py`: Ruff findings and its two long functions
  Files: `SR/epic_report.py`, `tests/test_session_retrospective.py`
- [ ] 9.4 Clean `epic_report.py`: types
  Files: `SR/epic_report.py`, `tests/test_session_retrospective.py`
- [ ] 9.5 Clean `agent_audit.py`
  Files: `SR/agent_audit.py`, `tests/test_session_retrospective.py`
- [ ] 9.6 Delist

## 10. Stage 10: contract suites of `portfolio`

Each task of stages 10 and 12: · D-6 · DEC-2. Steps: 1. Write the suite's tests from the port's
methods (D-6). 2. Add one test class per implementation of D-6's row. 3. Add the wrong-kind test.
Reuses: the shape in the docstring of `Q/check_port_contracts.py`, and the fakes where they are.
Keep: no port, adapter or fake changed. Done when: every class of the row passes and the wrong-kind
test is reported as an expected failure.

- [ ] 10.1 Write the suite of `SpineReader`
  Files: `tests/portfolio_contracts.py`, `tests/test_portfolio_contracts.py`
- [ ] 10.2 Write the suite of `GitHistory`
  Files: `tests/portfolio_contracts.py`, `tests/test_portfolio_contracts.py`
- [ ] 10.3 Write the suite of `RoadmapReader`
  Files: `tests/portfolio_contracts.py`, `tests/test_portfolio_contracts.py`

## 11. Stage 11: `portfolio`

- [ ] 11.1 Clean the adapters
  Files: `PF/adapters/git.py`, `PF/adapters/roadmap.py`, `tests/test_portfolio_adapters.py`
- [ ] 11.2 Clean the spine adapter and the models
  Files: `PF/adapters/spine.py`, `PF/models.py`, `tests/test_portfolio_adapters.py`
- [ ] 11.3 Clean the services
  Files: `PF/services/references.py`, `PF/services/status.py`, `tests/test_portfolio_services.py`
- [ ] 11.4 Clean the tickets service and the command
  Files: `PF/services/tickets.py`, `skills/epic-portfolio-review/scripts/portfolio_facts.py`,
  `tests/test_portfolio_facts.py`
- [ ] 11.5 Delist

## 12. Stage 12: contract suites of `platform_state`

- [ ] 12.1 Write the suite of `PlatformTool`
  Files: `tests/platform_contracts.py`, `tests/test_platform_contracts.py`
- [ ] 12.2 Write the suite of `ReferenceSource`
  Files: `tests/platform_contracts.py`, `tests/test_platform_contracts.py`
- [ ] 12.3 Write the suite of `RowStore`
  Files: `tests/platform_contracts.py`, `tests/test_platform_contracts.py`
- [ ] 12.4 Write the suite of `Scanner`
  Files: `tests/platform_contracts.py`, `tests/test_platform_contracts.py`

## 13. Stage 13: `platform_state`

- [ ] 13.1 Clean the NocoDB adapter
  Files: `PS/adapters/nocodb.py`, `tests/test_platform_adapter_nocodb.py`
- [ ] 13.2 Clean the Appsmith adapter
  Files: `PS/adapters/appsmith.py`, `tests/test_platform_adapter_appsmith.py`
- [ ] 13.3 Clean the n8n adapter
  Files: `PS/adapters/n8n.py`, `tests/test_platform_adapter_n8n.py`
- [ ] 13.4 Clean the command line
  Files: `PS/cli.py`, `tests/test_platform_state_cli.py`
- [ ] 13.5 Clean the demo use case
  Files: `PS/demo.py`, `tests/test_platform_state_demo.py`
- [ ] 13.6 Clean the models
  Files: `PS/models.py`, `tests/test_platform_state_models.py`
- [ ] 13.7 Clean the secret gate
  Files: `PS/secrets.py`, `tests/test_platform_state_secrets.py`
- [ ] 13.8 Clean the services
  Files: `PS/services.py`, `tests/test_platform_state_capture.py`, `tests/test_platform_state_load.py`
- [ ] 13.9 Delist, after `make platform-roundtrip` passes on the cleaned adapters
  Reuses: that target (`Makefile`; by hand, needs Docker and `PLATFORM_SECRET`). Where Docker is
  absent the stage stops and reports.

## 14. Stage 14: the scaffold's records checks

- [ ] 14.1 Clean `check_records.py`
  Files: `Q/check_records.py`, `tests/test_check_records.py`
- [ ] 14.2 Clean `render_records.py`
  Files: `Q/render_records.py`, `tests/test_render_records.py`
- [ ] 14.3 Clean `flip_records.py`
  Files: `Q/flip_records.py`, `tests/test_flip_records.py`
- [ ] 14.4 Clean `check_page.py`
  Files: `Q/check_page.py`, `tests/test_check_page.py`
- [ ] 14.5 Clean `derive_importlinter.py`
  Files: `Q/derive_importlinter.py`, `tests/test_derive_importlinter.py`
- [ ] 14.6 Clean `project_specs.py`
  Files: `Q/project_specs.py`, `tests/test_project_specs.py`
- [ ] 14.7 Delist
- [ ] 14.8 Name the stage's files in the changelog · DEC-1 · small 0
  Files: `CHANGELOG.md`
  Steps: under `[Unreleased]`, name each changed file a scaffold copies and say that
  `make check-setup` reports it as different until the project upgrades (RISK-2).
  Reuses: the changelog entry of `own-code-gate` for its reformatting. Keep: other entries.
  Done when: every file this stage changed that a scaffold or a prototype copies is named.

## 15. Stage 15: the scaffold's other checks

- [ ] 15.1 Clean `artefact_checks.py`
  Files: `Q/artefact_checks.py`, `tests/test_artefact_checks.py`
- [ ] 15.2 Clean `check_contracts.py` and `external_sources.py`
  Files: `Q/check_contracts.py`, `Q/external_sources.py`, `tests/test_quality.py`
- [ ] 15.3 Clean `check_fit.py`
  Files: `Q/check_fit.py`, `tests/test_check_fit.py`
- [ ] 15.4 Clean `check_port_contracts.py`
  Files: `Q/check_port_contracts.py`, `tests/test_port_contracts.py`
- [ ] 15.5 Clean `check_profile.py` and `check_setup.py`
  Files: `Q/check_profile.py`, `Q/check_setup.py`, `tests/test_conformance.py`
- [ ] 15.6 Clean `check_style.py`
  Files: `Q/check_style.py`, `tests/test_check_style.py`
- [ ] 15.7 Delist
- [ ] 15.8 Name the stage's files in the changelog, as 14.8 · DEC-1 · small 0
  Files: `CHANGELOG.md`

## 16. Stage 16: the scaffold's templates

- [ ] 16.1 Clean `stage_use_cases.py`
  Files: `TT/docs/stage_use_cases.py`, `tests/test_stage_use_cases.py`
- [ ] 16.2 Clean the test templates
  Files: `TT/test-queue/test_lanes.py`, `TT/tests/conftest.py`, `tests/test_project_setup_templates.py`
- [ ] 16.3 Clean the example steps
  Files: `TT/tests/feature/test_example.py`, `tests/test_project_setup_templates.py`
  Reuses: `_run_scaffold` of that test file, which renders the template; no test runs its steps.
  The pin is the error matrix's second row: a new test in that file renders a project and runs
  `python -m pytest tests/feature/test_example.py` in it. Where `pytest_bdd` is absent, stop and
  report.
- [ ] 16.4 Clean `changed.py`
  Files: `TT/tests/changed.py`, `tests/test_test_suite_care.py`
- [ ] 16.5 Clean `mutate_changed.py`
  Files: `TT/tests/mutate_changed.py`, `tests/test_mutate_changed.py`
- [ ] 16.6 Clean `config_resolver.py`
  Files: `skills/project-setup/assets/settings/config_resolver.py`, `tests/test_config_resolver.py`
  Reuses: new test file, because no test names this template.
- [ ] 16.7 Delist
- [ ] 16.8 Name the stage's files in the changelog, as 14.8 · DEC-1 · small 0
  Files: `CHANGELOG.md`

## 17. Stage 17: the integrity guard, alone

- [ ] 17.1 Clean `check_test_integrity.py`: Ruff findings
  Files: `Q/check_test_integrity.py`, `tests/test_check_test_integrity.py`
- [ ] 17.2 Clean `check_test_integrity.py`: types
  Files: `Q/check_test_integrity.py`, `tests/test_check_test_integrity.py`
- [ ] 17.3 Delist
- [ ] 17.4 Name the file in the changelog, as 14.8 · DEC-1 · small 0
  Files: `CHANGELOG.md`
- [ ] 17.5 Validate a fresh scaffold · DEC-1 · small 0
  Files: `EV/acceptance.md`
  Steps: 1. Scaffold a project into a temporary folder with `skills/project-setup/scripts/scaffold.sh`
  and the arguments `_run_scaffold` of `tests/test_project_setup_templates.py` passes. 2. Run
  `make install` and `make validate` in it. 3. Record the commands and the result.
  Reuses: `scaffold.sh`. Keep: nothing of the temporary project is committed.
  Done when: `make validate` is green there; red: the error matrix's sixth row for the last
  cleaned check.

## 18. Stage 18: `rulebook`

- [ ] 18.1 Clean `rules.py`: Ruff findings other than size
  Files: `skills/rulebook/scripts/rules.py`, `tests/test_rulebook.py`
- [ ] 18.2 Clean `rules.py`: split `cmd_stats`, `lint` and `build_parser`
  Files: `skills/rulebook/scripts/rules.py`, `tests/test_rulebook.py`
- [ ] 18.3 Clean `rules.py`: types
  Files: `skills/rulebook/scripts/rules.py`, `tests/test_rulebook.py`
- [ ] 18.4 Delist

## 19. Stage 19: the git scripts

- [ ] 19.1 Clean `branch_state.py`
  Files: `GW/branch_state.py`, `tests/test_branch_state.py`
- [ ] 19.2 Clean `census.py`
  Files: `GW/census.py`, `tests/test_branch_census.py`
- [ ] 19.3 Clean `closeout.py`
  Files: `GW/closeout.py`, `tests/test_branch_closeout.py`
- [ ] 19.4 Delist

## 20. Stage 20: the worktree claim, alone

- [ ] 20.1 Clean `worktree_claim.py`
  Files: `GW/worktree_claim.py`, `tests/test_worktree_claim.py`
- [ ] 20.2 Delist

## 21. Stage 21: the two hook scripts

- [ ] 21.1 Clean `stage-feed.py`
  Files: `ED/stage-feed.py`, `tests/test_stage_feed.py`
- [ ] 21.2 Clean `stop-gate.py`
  Files: `ED/stop-gate.py`, `tests/test_stop_gate.py`
- [ ] 21.3 Delist

## 22. Stage 22: the hand-over check, alone

- [ ] 22.1 Clean `check-handover.py`
  Files: `ED/check-handover.py`, `tests/test_handover.py`, `tests/test_check_handover_pr.py`
- [ ] 22.2 Delist

## 23. Stage 23: the lead's automations, alone

- [ ] 23.1 Clean `lead-automation.py`
  Files: `ED/lead-automation.py`, `tests/test_lead_automation.py`
- [ ] 23.2 Delist

## 24. Stage 24: the lead's precheck, alone

- [ ] 24.1 Clean `lead-precheck.py`
  Files: `ED/lead-precheck.py`, `tests/test_lead_precheck.py`, `tests/test_lead_precheck_adversarial.py`
- [ ] 24.2 Delist

## 25. Stage 25: the close

- [ ] 25.1 Measure the success measure · DEC-1 · DEC-2 · small 0
  Files: `EV/measure.md`
  Steps: 1. Count, on the closing commit, each row of the EPIC's success measure with the method of
  `EV/baseline.md`. 2. List the held findings of `EV/pinning.md` beside the Ruff row.
  Reuses: `EV/baseline.md`. Keep: no code changed.
  Done when: each row has its figure, and the tests that pass are not fewer than in 1.1.
- [ ] 25.2 Run one unattended delivery on a test item · DEC-4 · small 0
  Files: `EV/acceptance.md`
  Steps: 1. After `make bundles`, stage the closing commit's scripts as an installed release: copy
  `bundles/meaningfy-building` to `$S/meaningfy-building/<VERSION>` and `bundles/meaningfy-core` to
  `$S/meaningfy-core/<VERSION>`, `$S` a temporary folder. 2. Render the start script: `python
  ED/lead-automation.py --form cron --repo-path <scratch checkout> --github <scratch repository>
  --harness-cmd '<headless command>' --scripts-dir $S --save-as $S/lead.sh`. The owner names the
  scratch repository, its test item and the headless command, which must load its plugins from `$S`
  (closing round). 3. The owner runs `sh $S/lead.sh` once and watches, as the `@manual` scenario of
  `tests/features/own-code-shipped-scripts.feature` says, and ends the run at the lead's merge step.
  4. Record that it started, claimed its worktree and reached its merge step, and from `$S/lead.sh.log`
  and the session's transcript the path of each script that ran.
  Reuses: `lead-automation.py`'s cron form. Keep: the test item is not merged.
  Done when: the three steps are recorded as seen and every recorded path is under `$S`; on a
  difference, the error matrix's last row.

## Verification

`make validate` green on the closing commit, `EV/measure.md` against the EPIC's success measure, and
the owner's demo with `EV/acceptance.md`.
