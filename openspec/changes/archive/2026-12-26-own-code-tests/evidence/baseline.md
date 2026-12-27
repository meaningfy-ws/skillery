# Baseline: own-code-tests, task 1.1

Measured on 2026-12-26 at `94d78959` (merge base with `origin/develop`: `aa679509`), with
`ruff 0.17.5`. "Test file" is a tracked file under `tests/` that has its own key in
`[lint.per-file-ignores]` of the root `ruff.toml`. The counts come from one throwaway reading of
`ruff.toml` with `tomllib`; no script is kept.

## The assumptions of D-1

| Id | Verdict | Command | Output |
|---|---|---|---|
| A-1 | holds | `tomllib` reading of `ruff.toml`: the keys that start with `tests/`, less `tests/**/*.py`, compared with `git ls-files tests` | 132 keys; not a tracked file: `[]`; with `*`, `?` or `[`: `[]`; with no code: `[]`; a value that is not a whole rule code: `[]` |
| A-2 | holds | the same reading: `extend-exclude`, and the keys that start with `tests/fixtures` or `tests/scenarios` | `extend-exclude: ['tests/fixtures', 'tests/scenarios']`; keys under them: `[]` |
| A-3 | holds | `PT018` deleted from the key of `tests/test_progress.py` in the working tree, then `make check-own-code`, then the guard's line of the target alone | see below |
| A-4 | holds | `grep -n config_resolver ruff.toml` | `54:"**/config_resolver.py" = ["TID251"]  # the one module that reads the environment` |
| A-5 | holds | `make -n format` | `. .venv/bin/activate && ruff format tools skills tests` |
| A-6 | holds | the reading of A-1 | 132 test files have a key (range 118 to 144; 131 at planning) |

### A-3 in detail

Before the deletion, `make check-own-code` exits 0: `All checks passed!`, `623 files already
formatted`, and the guard prints nothing.

With `PT018` deleted from the key of `tests/test_progress.py`:

- `make check-own-code` exits 2 at its first command, `ruff check tools skills tests`: `Found 1
  error.` (one `PT018` in `tests/test_progress.py`). The target stops there, so it runs neither the
  format check nor the guard, and prints `gate config changed` 0 times. This is what D-2 expects: the
  finding is fixed before the gate is green.
- The guard's own line, `python skills/project-setup/assets/templates/quality/check_test_integrity.py
  --settings origin/develop`, exits 0 and prints one line: `ruff.toml:197: gate config changed:
  lifted by D-3`. The finding is reported and lifted; it does not fail the guard.
- `ruff format --check tools skills tests`: `623 files already formatted`.

Which lines lift it (the guard's `decision()` applied to each line of the two files of this change):
`design.md:31` and `design.md:40` (D-2), and `evidence/decisions-log.md:31` (delivery decision D-3,
which names `ruff.toml`). The guard prints the first it finds, a line the branch added, hence `D-3`;
the line of D-2 lifts as well. This change is the one the pull request belongs to, because the branch
changed `evidence/decisions-log.md` against the merge base (`own-code-gate`, delivery decisions D-3
and D-4).

After the code was put back: `git status --short` prints nothing.

## Files per code

132 files, 28 codes, 275 pairs of file and code.

| Code | Files | Code | Files | Code | Files | Code | Files |
|---|---|---|---|---|---|---|---|
| `PT018` | 106 | `RUF100` | 10 | `E741` | 3 | `E401` | 1 |
| `TID251` | 30 | `F401` | 7 | `BLE001` | 2 | `E402` | 1 |
| `I001` | 27 | `E731` | 4 | `F811` | 2 | `F541` | 1 |
| `PLR0913` | 20 | `PLR0912` | 4 | `SIM105` | 2 | `N802` | 1 |
| `B905` | 15 | `SIM117` | 4 | `B006` | 1 | `SIM109` | 1 |
| `N812` | 12 | `UP031` | 4 | `B007` | 1 | `SIM112` | 1 |
| `C901` | 10 | `DTZ011` | 3 | `B017` | 1 | `SIM905` | 1 |

`TID251` without the four files of D-6: 26. The four of D-6 hold `TID251` (4) and `C901` (1).
Seven keys name a file that is not `test_*.py`: `tests/gh_fake.py`, `tests/platform/fixtures.py`,
`tests/platform/roundtrip.py`, `tests/platform_fake.py`, `tests/prototype/browser_gate.py`,
`tests/prototype/conftest.py`, `tests/stubs.py`.

## The keys

| File | Codes |
|---|---|
| `tests/gh_fake.py` | PLR0913 |
| `tests/platform/fixtures.py` | TID251 |
| `tests/platform/roundtrip.py` | C901, TID251 |
| `tests/platform_fake.py` | N802, RUF100 |
| `tests/prototype/browser_gate.py` | TID251 |
| `tests/prototype/conftest.py` | TID251 |
| `tests/stubs.py` | TID251 |
| `tests/test_acceptance_run_rules_text.py` | PT018 |
| `tests/test_architecture_coverage_text.py` | B905, PT018 |
| `tests/test_architecture_targets.py` | PT018 |
| `tests/test_artefact_checks.py` | PT018 |
| `tests/test_artefact_governance_text.py` | PT018 |
| `tests/test_branch_census.py` | I001, PLR0913, PT018, TID251 |
| `tests/test_branch_closeout.py` | I001, PT018, TID251 |
| `tests/test_branch_closeout_adversarial.py` | I001, PT018, TID251 |
| `tests/test_branch_state.py` | PT018 |
| `tests/test_branch_tools_adversarial.py` | I001, PLR0913, PT018, SIM117, TID251, UP031 |
| `tests/test_bundle_gen.py` | PT018 |
| `tests/test_bundle_pages_text.py` | PT018 |
| `tests/test_check_fit.py` | PLR0913, PT018 |
| `tests/test_check_handover_pr.py` | I001, PLR0913, PT018 |
| `tests/test_check_page.py` | DTZ011, PT018 |
| `tests/test_check_records.py` | PLR0913, PT018 |
| `tests/test_check_style.py` | PT018 |
| `tests/test_check_test_integrity.py` | B905, PLR0913, PT018 |
| `tests/test_closed_families_properties.py` | I001, RUF100 |
| `tests/test_code_records.py` | C901, PLR0912 |
| `tests/test_commit_style.py` | PT018 |
| `tests/test_conformance.py` | PLR0913, PT018 |
| `tests/test_dep_skills_adversarial.py` | PT018 |
| `tests/test_derive_importlinter.py` | PT018, TID251 |
| `tests/test_development_style.py` | B905 |
| `tests/test_devops_check_stack.py` | PT018 |
| `tests/test_devops_templates.py` | PT018 |
| `tests/test_docs_site.py` | TID251 |
| `tests/test_docs_site_adversarial.py` | F401, F811, RUF100 |
| `tests/test_external_skills_adversarial.py` | PT018 |
| `tests/test_flip_records.py` | B905 |
| `tests/test_formal_reasoning.py` | PT018, TID251 |
| `tests/test_gate_text.py` | PT018 |
| `tests/test_generic_task_profiles.py` | PT018 |
| `tests/test_handover.py` | PT018 |
| `tests/test_langfuse_route.py` | N812, PT018 |
| `tests/test_lead_automation.py` | B905, I001, PT018 |
| `tests/test_lead_economy_text.py` | PT018 |
| `tests/test_lead_precheck.py` | I001, PLR0913, PT018, TID251 |
| `tests/test_lead_precheck_adversarial.py` | F811, I001, PT018 |
| `tests/test_lead_without_orca_page.py` | PT018 |
| `tests/test_linkml_neo4j_generators.py` | PT018 |
| `tests/test_linkml_neo4j_integration.py` | B017, BLE001, RUF100 |
| `tests/test_lint_contract.py` | PT018, SIM905 |
| `tests/test_merge_ready.py` | F401, I001, PT018 |
| `tests/test_misplaced_contract_scenario.py` | PT018 |
| `tests/test_model_targets.py` | TID251 |
| `tests/test_mutate_changed.py` | PT018, TID251, UP031 |
| `tests/test_nightly_workflow.py` | PT018 |
| `tests/test_no_package_facts.py` | PT018 |
| `tests/test_offer_sources.py` | PT018 |
| `tests/test_outcome_upload.py` | N812, PT018 |
| `tests/test_phase_opponents.py` | PT018 |
| `tests/test_plan_method_text.py` | PT018 |
| `tests/test_plan_shape.py` | PLR0913, PT018 |
| `tests/test_platform_adapter_appsmith.py` | C901, PLR0912, PT018 |
| `tests/test_platform_adapter_n8n.py` | C901, PLR0913, PT018 |
| `tests/test_platform_adapter_nocodb.py` | C901, E402, PLR0912, PT018 |
| `tests/test_platform_fixtures.py` | PT018 |
| `tests/test_platform_state_capture.py` | I001 |
| `tests/test_platform_state_cli.py` | I001 |
| `tests/test_platform_state_demo.py` | PT018 |
| `tests/test_platform_state_load.py` | I001 |
| `tests/test_platform_state_models.py` | RUF100 |
| `tests/test_platform_state_secrets.py` | I001, PT018 |
| `tests/test_port_contracts.py` | PT018 |
| `tests/test_portfolio_adapters.py` | I001, PT018, RUF100, TID251 |
| `tests/test_portfolio_facts.py` | PT018, TID251 |
| `tests/test_portfolio_services.py` | PT018, RUF100 |
| `tests/test_portfolio_templates.py` | PT018 |
| `tests/test_pr_trace.py` | F401, TID251 |
| `tests/test_prepare_model.py` | TID251 |
| `tests/test_progress.py` | B905, PT018 |
| `tests/test_project_setup_templates.py` | B905, I001, PT018, TID251 |
| `tests/test_project_specs.py` | PT018, SIM109 |
| `tests/test_quality.py` | C901, DTZ011, I001, PLR0913, PT018 |
| `tests/test_quality_adversarial.py` | BLE001, I001, PT018, SIM105 |
| `tests/test_quality_properties.py` | I001, PT018, RUF100 |
| `tests/test_quiet_gate.py` | I001, PT018, TID251 |
| `tests/test_release_projection.py` | PT018 |
| `tests/test_render_records.py` | UP031 |
| `tests/test_repo_lint_budget.py` | PLR0913, PT018 |
| `tests/test_repo_lint_negative.py` | PT018 |
| `tests/test_requirements_catalogue.py` | C901, PLR0912, PT018 |
| `tests/test_roadmap.py` | F541, PLR0913, PT018 |
| `tests/test_roadmap_cli.py` | I001, PT018 |
| `tests/test_roadmap_diagrams.py` | B905, I001 |
| `tests/test_roadmap_page.py` | I001, PT018 |
| `tests/test_roadmap_queue.py` | PT018 |
| `tests/test_rulebook.py` | DTZ011, E401, E731, I001, PT018, TID251, UP031 |
| `tests/test_rules_first_routing.py` | PT018 |
| `tests/test_sales_assets.py` | PT018 |
| `tests/test_sales_write_policy.py` | C901 |
| `tests/test_scenario_adversarial.py` | E731, F401, N812, PT018, TID251 |
| `tests/test_scenario_affected.py` | C901, N812, PT018, RUF100 |
| `tests/test_scenario_approvals.py` | I001, PT018 |
| `tests/test_scenario_baseline.py` | N812, PT018 |
| `tests/test_scenario_cli.py` | E741, F401, N812, PT018 |
| `tests/test_scenario_compare.py` | B006, N812, PLR0913, PT018 |
| `tests/test_scenario_home.py` | F401, N812, PT018, SIM117 |
| `tests/test_scenario_home_adversarial.py` | B007, N812, PLR0913, PT018, SIM117 |
| `tests/test_scenario_home_attacks.py` | N812, PT018, SIM105 |
| `tests/test_scenario_layout.py` | PT018 |
| `tests/test_scenario_measure.py` | PLR0913, PT018 |
| `tests/test_scenario_record.py` | E741, PT018, SIM117 |
| `tests/test_scenario_scores.py` | PLR0913, PT018, TID251 |
| `tests/test_scenario_session.py` | E731, F401, N812, PT018 |
| `tests/test_scenario_upload.py` | N812, PT018 |
| `tests/test_session_retrospective.py` | B905, E731, E741, PLR0913, PT018 |
| `tests/test_shape_kind.py` | PT018 |
| `tests/test_skill_inventory.py` | PT018 |
| `tests/test_skill_types.py` | PT018 |
| `tests/test_stage_feed.py` | PLR0913, PT018, TID251 |
| `tests/test_stage_use_cases.py` | PT018, TID251 |
| `tests/test_stop_gate.py` | I001, PT018, SIM112, TID251 |
| `tests/test_test_strategy.py` | B905 |
| `tests/test_test_suite_care.py` | B905, PT018 |
| `tests/test_trigger_cases.py` | B905, PT018 |
| `tests/test_trigger_run.py` | PT018 |
| `tests/test_ui_testing_rows.py` | B905, C901 |
| `tests/test_use_case_form.py` | B905, PT018, RUF100 |
| `tests/test_use_case_spec.py` | I001, PT018, TID251 |
| `tests/test_workflow_criteria_adversarial.py` | B905, PT018 |
| `tests/test_worktree_claim.py` | PT018, TID251 |
| `tests/test_worktree_setup.py` | PT018, TID251 |
