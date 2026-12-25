# Baseline: own-code-shipped-scripts

## The planner's measurement, 2026-12-25, at 3408cc60

Taken before `own-code-gate` is delivered, so before its reformatting and its lists. Task 1.1
replaces this section's figures with the lists as delivered and keeps this one for comparison.

Method:

- Scope: `git ls-files 'skills/**/*.py'`, 70 files, 13,989 lines, in 14 skills.
- Ruff 0.17.5, `skills/project-setup/assets/templates/root/ruff.toml.tmpl` rendered for Python 3.11
  with the UI line removed, `--no-cache`.
- mypy 1.20.2 with the `[mypy]` section of `mypy.ini.tmpl` for Python 3.11, without the pydantic
  plugin, with `ignore_missing_imports = True` and `types-PyYAML`. Each single script was checked
  alone from its folder; `portfolio`, `platform_state` and `linkml_neo4j` each as one package. The
  gate may count differently (A-2).
- A function is "fully annotated" when every parameter but `self` and `cls` and the return are.

| Measure | Figure |
|---|---|
| Ruff findings | 601 in 60 files; 78 with an automatic fix |
| Ruff, by rule | `PLR2004` 396, `UP045` 32, `TID251` 20, `C901` 20, `N818` 19, `E731` 16, `RUF100` 12, `PLR0913` 9, `E702` 9, `B023` 8, `BLE001` 7, `PLR0912` 7, `B905` 7, `B904` 5, `PLR0915` 5, `N803` 5, 11 other rules 24 |
| Files the formatter would change | 64 of 70 |
| Strict type errors | 1,148 in 51 files |
| Type errors, by code | `no-untyped-call` 436, `no-untyped-def` 319, `type-arg` 152, `var-annotated` 55, `index` 34, `arg-type` 33, `union-attr` 29, `attr-defined` 21, `operator` 18, `no-any-return` 17, other codes 34 |
| Files with a finding of either tool | 63; of both, 48 |
| Functions fully annotated | 500 of 877 |
| Functions over 50 lines | 10: `session_digest.py` `parse_stream` 143 and `digest` 76; `rules.py` `cmd_stats` 78, `lint` 71 and `build_parser` 66; `epic_report.py` `aggregate` 63 and `write_signals` 57; `closeout.py` `plan` 58; `platform_state/services.py` `load` 57; `gen_neo4j_constraints.py` `_class_constraints` 52 |
| Existing `noqa` and `type: ignore` comments | 16 lines |
| Ports and implementations | 7 ports, 19 implementations (`design.md` D-6); the eighth, `ConfigResolverABC`, is out by DEC-2 |

Third-party imports per file (INV-2), all other files import the standard library and their own
folder only: `lead-precheck.py` and `portfolio/adapters/roadmap.py`: `skillery_roadmap`, `yaml`;
`check_env.py`, `run_rules.py`: `clingo`; `gen_neo4j_constraints.py`: `click`, `linkml`;
`gen_neomodel.py`: `click`, `jinja2`, `linkml`; `prepare_model.py`: `linkml`, `linkml_runtime`,
`yaml`; `check_draft_trace.py`, `decide_action.py`, `check_stack.py`: `yaml`; `check_records.py`,
`render_records.py`: `linkml`, `linkml_runtime`; `test_lanes.py`, `phase_times.py`: `pytest`;
`conftest.py` (template): `hypothesis`, `pytest`; `test_example.py` (template): `pytest_bdd`.

The mutation tool, tried: `fermut` 0.10.0 on `decide_action.py` with
`tests/test_devops_action_policy.py`: 177 mutants, 112 killed, 36 survived, 29 skipped, 11 s. On a
throwaway script whose only tests start it as a process, 18 of 19 mutants were killed, so a test
that runs a script as a command does kill its mutants. Each run left a `.fermut/` folder at the
repository root.

## Per file

Ruff findings, the rules they belong to, strict type errors. Paths are under `skills/`.

| File | Ruff | Rules | Types |
|---|---|---|---|
| `development-style/scripts/progress.py` | 4 | PLR2004 | 5 |
| `epic-delivery/scripts/check-handover.py` | 4 | N818 PLR2004 | 2 |
| `epic-delivery/scripts/lead-automation.py` | 5 | PLR2004 TID251 | 7 |
| `epic-delivery/scripts/lead-precheck.py` | 15 | BLE001 C901 N818 PLR0913 PLR2004 TID251 UP017 | 43 |
| `epic-delivery/scripts/stage-feed.py` | 7 | BLE001 PLR2004 TID251 | 10 |
| `epic-delivery/scripts/stop-gate.py` | 9 | BLE001 PLR2004 SIM105 | 21 |
| `epic-portfolio-review/scripts/portfolio/adapters/git.py` | 2 | PLR2004 TID251 | 0 |
| `epic-portfolio-review/scripts/portfolio/adapters/roadmap.py` | 2 | BLE001 PLR2004 | 0 |
| `epic-portfolio-review/scripts/portfolio/adapters/spine.py` | 4 | PLR2004 | 0 |
| `epic-portfolio-review/scripts/portfolio/models.py` | 1 | N818 | 1 |
| `epic-portfolio-review/scripts/portfolio/services/references.py` | 1 | E741 | 0 |
| `epic-portfolio-review/scripts/portfolio/services/status.py` | 1 | PLR2004 | 0 |
| `epic-portfolio-review/scripts/portfolio/services/tickets.py` | 1 | PLR2004 | 0 |
| `epic-portfolio-review/scripts/portfolio_facts.py` | 5 | RUF100 | 8 |
| `formal-reasoning/scripts/check_env.py` | 2 | PLR2004 | 10 |
| `formal-reasoning/scripts/run_rules.py` | 30 | B023 C901 N818 PLR2004 | 49 |
| `linkml-engineering/scripts/linkml_neo4j/gen_neo4j_constraints.py` | 3 | PLR2004 | 5 |
| `linkml-engineering/scripts/linkml_neo4j/gen_neomodel.py` | 0 | | 9 |
| `meaningfy-git-workflow/scripts/branch_state.py` | 5 | UP035 UP045 | 1 |
| `meaningfy-git-workflow/scripts/census.py` | 6 | B023 PLR2004 RUF100 UP035 | 2 |
| `meaningfy-git-workflow/scripts/closeout.py` | 21 | B023 C901 I001 PLR0912 PLR0913 PLR2004 RUF100 UP035 UP045 | 3 |
| `meaningfy-git-workflow/scripts/worktree_claim.py` | 35 | B904 PLR0913 PLR2004 TID251 UP035 UP045 | 20 |
| `platform-realisation/scripts/platform_state/adapters/appsmith.py` | 8 | PLR0913 PLR2004 TID251 | 33 |
| `platform-realisation/scripts/platform_state/adapters/n8n.py` | 6 | PLR2004 TID251 | 21 |
| `platform-realisation/scripts/platform_state/adapters/nocodb.py` | 18 | C901 PLR2004 TID251 | 46 |
| `platform-realisation/scripts/platform_state/cli.py` | 4 | BLE001 PLR2004 | 6 |
| `platform-realisation/scripts/platform_state/demo.py` | 1 | PLR2004 | 2 |
| `platform-realisation/scripts/platform_state/models.py` | 2 | N818 PLR2004 | 2 |
| `platform-realisation/scripts/platform_state/secrets.py` | 8 | PLR2004 TID251 | 0 |
| `platform-realisation/scripts/platform_state/services.py` | 9 | I001 PLR0913 PLR2004 SIM108 | 1 |
| `product-discovery/assets/template/scripts/prepare_model.py` | 7 | I001 N818 PLR2004 SIM905 | 2 |
| `product-discovery/scripts/check_draft_trace.py` | 6 | C901 N818 PLR2004 | 14 |
| `project-setup/assets/settings/config_resolver.py` | 2 | N802 | 9 |
| `project-setup/assets/templates/docs/stage_use_cases.py` | 2 | PLR2004 | 0 |
| `project-setup/assets/templates/quality/artefact_checks.py` | 2 | PLR2004 | 0 |
| `project-setup/assets/templates/quality/check_contracts.py` | 1 | PLR2004 | 14 |
| `project-setup/assets/templates/quality/check_fit.py` | 3 | PLR2004 TID251 | 5 |
| `project-setup/assets/templates/quality/check_page.py` | 6 | DTZ011 PLR2004 | 2 |
| `project-setup/assets/templates/quality/check_port_contracts.py` | 7 | PLR2004 | 46 |
| `project-setup/assets/templates/quality/check_profile.py` | 10 | N818 PLR2004 | 27 |
| `project-setup/assets/templates/quality/check_records.py` | 15 | B023 C901 PLR2004 | 18 |
| `project-setup/assets/templates/quality/check_setup.py` | 7 | C901 N818 PLR2004 | 50 |
| `project-setup/assets/templates/quality/check_style.py` | 9 | B905 N818 PLR2004 | 36 |
| `project-setup/assets/templates/quality/check_test_integrity.py` | 32 | B905 C901 N818 PLR2004 | 146 |
| `project-setup/assets/templates/quality/derive_importlinter.py` | 13 | N818 PLR2004 | 9 |
| `project-setup/assets/templates/quality/external_sources.py` | 3 | PLR2004 RUF100 | 19 |
| `project-setup/assets/templates/quality/flip_records.py` | 5 | B905 N818 PLR2004 | 2 |
| `project-setup/assets/templates/quality/project_specs.py` | 10 | PLR2004 | 11 |
| `project-setup/assets/templates/quality/render_records.py` | 2 | PLR2004 | 5 |
| `project-setup/assets/templates/test-queue/test_lanes.py` | 5 | PLR2004 | 0 |
| `project-setup/assets/templates/tests/changed.py` | 8 | PLR2004 | 0 |
| `project-setup/assets/templates/tests/conftest.py` | 0 | | 1 |
| `project-setup/assets/templates/tests/feature/test_example.py` | 0 | | 3 |
| `project-setup/assets/templates/tests/mutate_changed.py` | 2 | PLR2004 | 0 |
| `rulebook/scripts/rules.py` | 84 | B904 C901 DTZ011 E731 N818 PLR0912 PLR0915 PLR2004 TID251 | 86 |
| `service-reliability/scripts/decide_action.py` | 3 | BLE001 C901 PLR2004 | 4 |
| `session-retrospective/scripts/agent_audit.py` | 16 | B905 C901 E731 PLR2004 | 66 |
| `session-retrospective/scripts/epic_report.py` | 60 | B023 C901 E702 E731 E741 N803 N806 PLR0912 PLR0913 PLR0915 PLR2004 RUF100 | 128 |
| `session-retrospective/scripts/session_digest.py` | 36 | C901 PLR0912 PLR0913 PLR0915 PLR2004 TID251 | 81 |
| `stack-operations/scripts/check_stack.py` | 14 | BLE001 PLR2004 | 21 |
| `test-suite-care/scripts/overlap.py` | 5 | N818 PLR2004 | 20 |
| `test-suite-care/scripts/phase_times.py` | 2 | SIM115 | 8 |
| `test-suite-care/scripts/refresh_map.py` | 5 | N818 PLR2004 | 8 |

With no finding of either tool: `portfolio/ports.py`, `portfolio/render.py`,
`portfolio/services/report.py`, `platform_state/__init__.py`, `platform_state/adapters/repository.py`,
`platform_state/port.py`, `project-setup/assets/templates/tests/unit/test_smoke.py`.

Not measured: the templates that hold `<<PACKAGE>>` (`tests/changed.py`, `tests/conftest.py`,
`tests/feature/test_example.py`, `tests/mutate_changed.py`, `tests/unit/test_smoke.py`) were type
checked as they are, not rendered; coverage; the mutation tool on any script but `decide_action.py`.
