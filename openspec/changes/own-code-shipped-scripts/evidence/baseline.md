# Baseline: own-code-shipped-scripts

## The baseline of the PLAN, 2026-12-26, at f933a866 (the merge of `develop`)

This section is the baseline. The section of 2026-12-25 below is kept for comparison only: it was
taken before the gate existed, and its type figures used other settings.

Method:

- Scope: `git ls-files 'skills/**/*.py'`, 70 files, 16,698 lines after the gate's reformatting, in
  14 skills.
- The list: the keys of `[lint.per-file-ignores]` in the root `ruff.toml` that start with `skills/`.
- The findings: Ruff 0.17.5, `ruff check skills --config ruff.toml --config
  'lint.per-file-ignores = {"**/config_resolver.py" = ["TID251"]}'`, which lifts the debt keys and
  keeps the template's one lasting line.
- Types, for DEC-1 only: mypy 1.20.2 with the root `mypy.ini`, one run per single script from its
  folder and one per package (`portfolio`, `platform_state`, `linkml_neo4j`), 50 runs. A script that
  imports its neighbour is counted in both runs, so the sum is an upper bound.

| Measure | Figure |
|---|---|
| Files with a key | 60 of 70; 10 have none |
| Findings the keys hide | 596, of which 79 have an automatic fix |
| By rule | `PLR2004` 399, `UP045` 32, `TID251` 20, `C901` 20, `N818` 19, `E731` 16, `RUF100` 12, `PLR0913` 9, `B023` 8, `BLE001` 7, `PLR0912` 7, `B905` 7, `I001` 6, `B904` 5, `PLR0915` 5, `N803` 5, `UP035` 4, `DTZ011` 4, `E741` 2, `N802` 2, `N806` 2, `SIM115` 2, `SIM105` 1, `SIM108` 1, `SIM905` 1 |
| By skill | `project-setup` 147, `session-retrospective` 103, `rulebook` 84, `meaningfy-git-workflow` 66, `platform-realisation` 58, `epic-delivery` 38, `formal-reasoning` 33, `epic-portfolio-review` 17, `stack-operations` 14, `product-discovery` 13, `test-suite-care` 12, `development-style` 5, `linkml-engineering` 3, `service-reliability` 3 |
| Structure findings (`C901`, `PLR0912`, `PLR0913`, `PLR0915`) | 41 in 16 files |
| Files whose key holds `PLR2004` alone | 15 |
| Files with a code that stays (D-5) | `TID251` 12, `BLE001` 7, both 2, `N802` 1: 18 files; `N818` is in 16 keys and stays where the name is printed |
| Type check of `skills/` in the gate | none: `mypy.ini` has `files = tools`, and `test_type_settings_are_the_planned_ones` fails on any other section |
| Strict type errors, were `skills/` checked | 3 when run as one command, which stops on duplicate module names; 1,793 over the 50 runs (upper bound), in 60 files; `no-untyped-call` 709, `no-untyped-def` 527, `type-arg` 199 |
| Ports and implementations | 7 ports, 18 pairs of port and implementation (`design.md` D-6), found again by search on this commit |
| Open pull requests that change a Python file under `skills/` | none (`gh pr list`, 2026-12-26) |
| Tools installed and pinned in `requirements-quality.txt` | `ruff==0.17.5`, `coverage==7.17.3`, `pytest-cov==7.1.0`, `fermut==0.10.0` |

The keys, with the file's lines and the number of test files that name it (a search for the file's
name in `tests/`); every listed file is named by at least one:

| File under `skills/` | Lines | Codes | Tests |
|---|---|---|---|
| `development-style/scripts/progress.py` | 196 | I001, PLR2004 | 4 |
| `epic-delivery/scripts/check-handover.py` | 322 | N818, PLR2004 | 3 |
| `epic-delivery/scripts/lead-automation.py` | 195 | PLR2004, TID251 | 2 |
| `epic-delivery/scripts/lead-precheck.py` | 662 | BLE001, C901, N818, PLR0913, PLR2004, TID251 | 3 |
| `epic-delivery/scripts/stage-feed.py` | 135 | BLE001, PLR2004, TID251 | 2 |
| `epic-delivery/scripts/stop-gate.py` | 274 | BLE001, PLR2004, SIM105 | 1 |
| `epic-portfolio-review/scripts/portfolio/adapters/git.py` | 104 | PLR2004, TID251 | 75 |
| `epic-portfolio-review/scripts/portfolio/adapters/roadmap.py` | 40 | BLE001, PLR2004 | 26 |
| `epic-portfolio-review/scripts/portfolio/adapters/spine.py` | 116 | PLR2004 | 10 |
| `epic-portfolio-review/scripts/portfolio/models.py` | 83 | N818 | 37 |
| `epic-portfolio-review/scripts/portfolio/services/references.py` | 119 | E741 | 44 |
| `epic-portfolio-review/scripts/portfolio/services/status.py` | 121 | PLR2004 | 57 |
| `epic-portfolio-review/scripts/portfolio/services/tickets.py` | 34 | PLR2004 | 3 |
| `epic-portfolio-review/scripts/portfolio_facts.py` | 40 | RUF100 | 2 |
| `formal-reasoning/scripts/check_env.py` | 69 | PLR2004 | 1 |
| `formal-reasoning/scripts/run_rules.py` | 417 | B023, C901, I001, N818, PLR2004 | 1 |
| `linkml-engineering/scripts/linkml_neo4j/gen_neo4j_constraints.py` | 218 | PLR2004 | 3 |
| `meaningfy-git-workflow/scripts/branch_state.py` | 218 | UP035, UP045 | 5 |
| `meaningfy-git-workflow/scripts/census.py` | 255 | B023, PLR2004, RUF100, UP035 | 3 |
| `meaningfy-git-workflow/scripts/closeout.py` | 309 | B023, C901, PLR0912, PLR0913, PLR2004, RUF100, UP035, UP045 | 2 |
| `meaningfy-git-workflow/scripts/worktree_claim.py` | 566 | B904, PLR0913, PLR2004, TID251, UP035, UP045 | 7 |
| `platform-realisation/scripts/platform_state/adapters/appsmith.py` | 456 | PLR0913, PLR2004, TID251 | 11 |
| `platform-realisation/scripts/platform_state/adapters/n8n.py` | 443 | PLR2004, TID251 | 10 |
| `platform-realisation/scripts/platform_state/adapters/nocodb.py` | 770 | C901, PLR2004, TID251 | 13 |
| `platform-realisation/scripts/platform_state/cli.py` | 203 | BLE001, I001, PLR2004 | 38 |
| `platform-realisation/scripts/platform_state/demo.py` | 54 | PLR2004 | 23 |
| `platform-realisation/scripts/platform_state/models.py` | 173 | N818, PLR2004 | 37 |
| `platform-realisation/scripts/platform_state/secrets.py` | 246 | I001, PLR2004, TID251 | 2 |
| `platform-realisation/scripts/platform_state/services.py` | 369 | I001, PLR0913, PLR2004, SIM108 | 15 |
| `product-discovery/assets/template/scripts/prepare_model.py` | 278 | I001, N818, PLR2004, SIM905 | 2 |
| `product-discovery/scripts/check_draft_trace.py` | 171 | C901, N818, PLR2004 | 1 |
| `project-setup/assets/settings/config_resolver.py` | 59 | N802 | 1 |
| `project-setup/assets/templates/docs/stage_use_cases.py` | 89 | PLR2004 | 2 |
| `project-setup/assets/templates/quality/artefact_checks.py` | 63 | PLR2004 | 1 |
| `project-setup/assets/templates/quality/check_contracts.py` | 102 | PLR2004 | 3 |
| `project-setup/assets/templates/quality/check_fit.py` | 119 | PLR2004, TID251 | 3 |
| `project-setup/assets/templates/quality/check_page.py` | 136 | DTZ011, PLR2004 | 2 |
| `project-setup/assets/templates/quality/check_port_contracts.py` | 328 | PLR2004 | 2 |
| `project-setup/assets/templates/quality/check_profile.py` | 194 | N818, PLR2004 | 4 |
| `project-setup/assets/templates/quality/check_records.py` | 304 | B023, C901, PLR2004 | 6 |
| `project-setup/assets/templates/quality/check_setup.py` | 343 | C901, N818, PLR2004 | 2 |
| `project-setup/assets/templates/quality/check_style.py` | 230 | B905, N818, PLR2004 | 3 |
| `project-setup/assets/templates/quality/check_test_integrity.py` | 892 | B905, C901, N818, PLR2004 | 3 |
| `project-setup/assets/templates/quality/derive_importlinter.py` | 309 | N818, PLR2004 | 3 |
| `project-setup/assets/templates/quality/external_sources.py` | 152 | PLR2004, RUF100 | 2 |
| `project-setup/assets/templates/quality/flip_records.py` | 149 | B905, N818, PLR2004 | 5 |
| `project-setup/assets/templates/quality/project_specs.py` | 343 | PLR2004 | 5 |
| `project-setup/assets/templates/quality/render_records.py` | 95 | PLR2004 | 4 |
| `project-setup/assets/templates/test-queue/test_lanes.py` | 89 | PLR2004 | 1 |
| `project-setup/assets/templates/tests/changed.py` | 120 | PLR2004 | 36 |
| `project-setup/assets/templates/tests/mutate_changed.py` | 136 | PLR2004 | 2 |
| `rulebook/scripts/rules.py` | 1,559 | B904, C901, DTZ011, E731, N818, PLR0912, PLR0915, PLR2004, TID251 | 28 |
| `service-reliability/scripts/decide_action.py` | 65 | BLE001, C901, PLR2004 | 1 |
| `session-retrospective/scripts/agent_audit.py` | 466 | B905, C901, E731, PLR2004 | 1 |
| `session-retrospective/scripts/epic_report.py` | 666 | B023, C901, E731, E741, N803, N806, PLR0912, PLR0913, PLR0915, PLR2004, RUF100 | 1 |
| `session-retrospective/scripts/session_digest.py` | 610 | C901, PLR0912, PLR0913, PLR0915, PLR2004, TID251 | 1 |
| `stack-operations/scripts/check_stack.py` | 194 | BLE001, PLR2004 | 2 |
| `test-suite-care/scripts/overlap.py` | 164 | N818, PLR2004 | 1 |
| `test-suite-care/scripts/phase_times.py` | 88 | SIM115 | 1 |
| `test-suite-care/scripts/refresh_map.py` | 125 | N818, PLR2004 | 1 |

Not measured again: the mutation trial of 2026-12-25 below (`fermut` 0.10.0 is still the pin), and
each script's lowest Python, which task 1.1 records.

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
