# Comparison: own-code-tests, stage 3

## Task 3.1: Ruff's safe fixes applied

Base `3fc1cb7c`, `ruff 0.17.5`. Its files: the 43 test files whose key holds one of `I001`,
`RUF100`, `F401`, `SIM117`, `F541`, `E401`, `SIM905` (none is one of the four of D-6, case 2). The
codes were deleted from the keys first (D-2). Command: `ruff check --fix --fixable
I001,RUF100,F401,SIM117,F541,E401,SIM905 <41 files>`, safe fixes only, run until it fixed nothing
(pass 1: `67 fixed, 1 remaining`; pass 2: no fix), then `make format` (`3 files reformatted`).

The command departs from D-5's row, which reads `--select <codes> --fix`. With `--select` every
other rule is switched off for the run, so `RUF100` takes each `noqa` of another rule for unused: it
reports 36 where the gate's own rule set reports 22, and its fix would delete 14 working directives
(13 of `E402`, 1 of `BLE001`), after which `E402` would fail in files not listed for it. `--fixable`
keeps the configured rule set and limits the fix to the task's codes.

| Count over the 43 files (D-4) | Before | After |
|---|---|---|
| Test functions | 1,563 | 1,563 |
| Asserted clauses | 3,476 | 3,476 |
| `assert` statements | 3,417 | 3,417 |
| Findings of the seven codes, the gate's rule set, keys emptied of them | 70 | 5 |

Per file: the number of test functions and the number of asserted clauses are equal in all 43. No
file was put back by the error matrix. 41 test files changed; the two files below are unchanged.

Findings before, per code, in the 41 files fixed: `I001` 27, `RUF100` 17, `SIM117` 11, `F401` 7,
`F541` 1, `E401` 1, `SIM905` 1 (65); the 5 others are the `RUF100` of
`tests/test_linkml_neo4j_integration.py`, kept. The 7 `F401` fixed are imports of `os` (2), `sys`,
`stat`, `pytest` and `pathlib.Path` (2); none is a fixture.

Edits by hand, 2:

- `tests/test_scenario_record.py`, `test_second_call_is_refused_while_the_lock_is_held`: the one
  `SIM117` Ruff left (6 at planning) is joined into one `with` of three contexts, in the same order.
- `tests/test_lead_precheck_adversarial.py`: the `I001` fix merged the two imports from
  `test_lead_precheck` into one block that keeps `# noqa: F401`, and dropped the words `(the
  fixture)` of the second; `# the fixture` is put back on the line of `world`. The import of the
  fixture stays (task 3.2).

Comments: a comparison of the comment tokens of each file with the base finds 17 `# noqa: E402`
gone, the directives `RUF100` reports as unused, and the one above; no other comment changed.

`ruff.toml`: the task's codes left the key of 41 files, and 19 of those keys, left with no code, are
deleted; no key and no code is added, and the settings outside `[lint.per-file-ignores]` are equal
(compared with the base by `tomllib`).

### Codes kept

| File | Rule | Case | Kept | Why |
|---|---|---|---|---|
| `tests/test_docs_site_adversarial.py` | `F401`, `RUF100` | D-5's trap of the safe codes; D-6, case 1 | the import of `published` and `# noqa: F401  (published is a fixture)` | `published` is a fixture. The `noqa` stands on the closing line of the import block, so `F401` fires on the line of `published` and `RUF100` on the directive; Ruff's fix would delete both, and the tests would fail with `fixture 'published' not found`. Task 3.2 renames the fixture (`F811` is in the key), which removes both findings. Not edited |
| `tests/test_linkml_neo4j_integration.py` | `RUF100` | D-6, case 1 | four `# noqa: BLE001`, one with its reason, and `# noqa: PT011 — driver-specific constraint-violation type` | The four are reported only because the file's key lists `BLE001` (for the read at line 55, which has no directive); the fix would delete four working directives and put four more findings behind the key. They stop being reported when task 3.3 takes `BLE001` out of the key. `PT011` is not selected, so its directive is unused for good; it carries the reason for the `B017` of the same line, which 3.3 decides. Not edited; for task 3.3 to drop `RUF100` with `BLE001` and `B017` |

The four files of D-6, case 2 hold none of the seven codes.

### The runs

`python -m pytest <41 files> -q -rs -n auto`: the 40 test files changed and
`tests/test_platform_state_demo.py`, which imports `tests/platform_fake.py` beside four files of
the task. Exit 0: `2514 passed, 14 skipped, 22 xfailed in 51.57s`; none deselected. Log:
`.gates/task-3.1-pytest.log`.

The `-rs` summary (cases): `the Windows paths` (3), `the Windows owner check` (3), `checkmake not on
PATH` (3), `ls-lint not on PATH` (2), `vale not on PATH` (1), `Windows only: a claim records its
process's start time` (1), `Windows only: a venv with Scripts/python.exe and the python3 Store stub`
(1). Each is a condition of the machine, in a file where only the import block changed. The twelve
test functions edited in their body (the 11 of `SIM117`, of which 10 by Ruff, and the one of
`E401`) are in other files and ran and passed; the `SIM905` and the `F541` stand at module level
and run at import. So D-6, case 3 does not arise.

`make check-own-code`: exit 0 (`All checks passed!`, `628 files already formatted`, mypy `no issues
found in 52 source files`, the guard `ruff.toml:121: gate config changed: lifted by D-2`). Log:
`.gates/task-3.1-check-own-code.log`.

## Task 3.2: the naming and redefinition findings removed

Base `1066e158`, `ruff 0.17.5`. Its files: the 18 test files whose key holds one of `F811`, `N812`,
`N802`, `E741`, `E731` (none is one of the four of D-6, case 2), with the `F401` and `RUF100` task
3.1 left in `tests/test_docs_site_adversarial.py`. Six more files change because a renamed name is
defined or imported there: `tests/test_docs_site.py` and `tests/test_lead_precheck.py` (the
fixtures' own files) and the four importers of `fake_gate`, `tests/test_platform_state_capture.py`,
`_cli.py`, `_load.py` and `_secrets.py`. The codes were deleted from the keys first (D-2).

| Count (D-4) | The 18 files, before | after | The 24 files, before | after |
|---|---|---|---|---|
| Test functions | 582 | 582 | 767 | 767 |
| Asserted clauses | 1,347 | 1,347 | 1,609 | 1,609 |
| `assert` statements | 1,325 | 1,325 | 1,582 | 1,582 |
| Findings of the task's codes, keys emptied of them | 75 | 0 | | |

Per file: the number of test functions, their names, and the number of asserted clauses are equal
in all 24. No test function is renamed and no file was put back by the error matrix. The comment
tokens of each file are equal to the base.

Findings before, per code: `F811` 27, `N812` 18, `E741` 15, `E731` 11, `N802` 1, `F401` 1,
`RUF100` 1. The edits, by D-5's rows:

- `F811`, `F401`, `RUF100`, the two imported fixtures. A text search of `tests/` for `import
  .*<old>` and for the import blocks of the two modules finds one importer each. `published` of
  `tests/test_docs_site.py` and `world` of `tests/test_lead_precheck.py` become
  `@pytest.fixture(name="<old>")` on `published_fixture` and `world_fixture`;
  `tests/test_docs_site_adversarial.py` and `tests/test_lead_precheck_adversarial.py` import those
  names. Tests still ask for `published` and `world`. In `tests/test_docs_site_adversarial.py` the
  directive `# noqa: F401  (published is a fixture)` moves from the closing line of the import
  block, where it suppressed nothing, to the line of `published_fixture`, where the import needs
  it; that removes its `F401` and `RUF100`. The `noqa` of the other importer stays as it was.
- `N802`: the helper `FakeGate` of `tests/platform_fake.py` becomes `fake_gate`, in its file and
  in the four test files that import it (4 imports, 7 calls). It is no test function.
- `N812`, 18 imports in 13 files: where the module's own name is free in the file the alias is
  dropped (`from tools.scenarios import compare as C` becomes `from tools.scenarios import
  compare`; so `langfuse_route`, `trigger_upload`, `outcome_upload`, `affected`, `baseline`,
  `compare`, `upload`, `run`, `session`). In the three files of `home`, where two use `home` as a
  variable, the alias `H` becomes `scenario_home`. Each new name was checked against the names
  bound in its file before the edit; none clashes.
- `E741`, 15 in 3 files: the variable `l` becomes `ln`, in the comprehension or the two lines
  that hold it.
- `E731`, 11 in 4 files: `ruff check --fix --unsafe-fixes --fixable E731`; each lambda becomes a
  `def` of the same name, in place.

Then `ruff check --fix --fixable I001` on the 24 files (7 import blocks sorted again after the
renames) and `make format` (`12 files reformatted`, all among the 24). The renames of the fixtures
and of `FakeGate` were made with the symbol rename of the language server; the aliases and `l` by
hand.

`ruff.toml`: the task's codes left the key of 18 files, and 12 of those keys, left with no code,
are deleted; no key and no code is added, and the settings outside `[lint.per-file-ignores]` are
equal (compared with the base by `tomllib`).

### Codes kept

None: no key under `tests/` holds `F811`, `N812`, `N802`, `E741` or `E731`, and
`tests/test_docs_site_adversarial.py` has no key. `tests/test_linkml_neo4j_integration.py` keeps
`RUF100` as task 3.1 left it, for task 3.3.

### The runs

`python -m pytest <23 files> -q -rs -n auto`: the 24 files less the helper `tests/platform_fake.py`,
whose four importers are among them. Exit 0: `1205 passed, 3 skipped, 1 xfailed in 20.07s`; none
deselected. Log: `.gates/task-3.2-pytest.log`.

The `-rs` summary: `the Windows paths` (3), in `tests/test_lead_precheck.py`, as in task 3.1; no
line of those three functions changed. Every function edited in its body ran and passed, so D-6,
case 3 does not arise.

`make check-own-code`: exit 0 (`All checks passed!`, `628 files already formatted`, mypy `no issues
found in 52 source files`, the guard `ruff.toml:121: gate config changed: lifted by D-2`). Log:
`.gates/task-3.2-check-own-code.log`.

## Task 3.3: the remaining rules

Before: 82 findings in 15 rules in the test files with a key (the four files of D-6, case 2 apart;
`PT018` and `TID251` are kept by stages 1 and 2 and not counted). Removed: 70. Kept: 12, listed
below. `ruff.toml`: 38 test keys deleted, 4 shortened, none and no code added (56 test keys before,
18 after). 42 test files edited.

### Files per rule

| Rule | Removed | Edit (row of D-5) | Files |
|---|---|---|---|
| `B905` | 21 | `strict=False` added to `zip` | `test_architecture_coverage_text` (2), `test_check_test_integrity`, `test_development_style`, `test_flip_records` (2), `test_lead_automation`, `test_progress`, `test_project_setup_templates`, `test_roadmap_diagrams`, `test_session_retrospective` (2), `test_test_strategy` (2), `test_test_suite_care`, `test_trigger_cases`, `test_ui_testing_rows` (3), `test_use_case_form`, `test_workflow_criteria_adversarial` |
| `DTZ011` | 5 | `date.today()` to `datetime.now().astimezone().date()` (the same local date) | `test_check_page`, `test_quality`, `test_rulebook` (3) |
| `UP031` | 5 | Ruff's fix (`--fix --unsafe-fixes --fixable UP031,UP032`), one by hand | `test_branch_tools_adversarial` (2), `test_mutate_changed`, `test_render_records`, `test_rulebook` (by hand) |
| `SIM105` | 3 | Ruff's fix: `contextlib.suppress` | `test_scenario_home_attacks` (2), `test_quality_adversarial` |
| `BLE001` | 1 | none of its own: gone with the `SIM105` fix, see the note | `test_quality_adversarial` |
| `SIM109` | 1 | `body in (use_case, origin)` | `test_project_specs` |
| `B007` | 1 | loop variable `args` to `_args` | `test_scenario_home_adversarial` |
| `E402` | 2 | the path insert written as one expression before the two imports, `ROOT` after them | `test_platform_adapter_nocodb` |
| `B006` | 1 | no mutable default; the call counter is a module-level `itertools.count` | `test_scenario_compare` |
| `PLR0913` | 17 | helper only: the optional tail of the arguments is a private frozen dataclass in the same file, taken as `**name`; callers keep their keywords | `test_branch_census`, `test_conformance` (2), `test_lead_precheck`, `test_plan_shape`, `test_platform_adapter_n8n`, `test_quality` (`run_main`), `test_repo_lint_budget`, `test_roadmap`, `test_scenario_compare` (2), `test_scenario_home_adversarial`, `test_scenario_measure`, `test_scenario_scores`, `test_session_retrospective` (2), `test_stage_feed` |
| `C901`, `PLR0912` | 9, 4 | helper only: private functions extracted in the same file, statements in their order | `test_code_records` (`problems`), `test_platform_adapter_appsmith` (`open`), `test_platform_adapter_n8n` (`run`), `test_platform_adapter_nocodb` (`route`), `test_quality` (`manifest_problems`), `test_requirements_catalogue` (`validate`), `test_sales_write_policy` (`_matches`), `test_scenario_affected` (`apply_edit`), `test_ui_testing_rows` (`check_rows`) |

Two `PLR0913` helpers took positional arguments in their tail, so their callers changed to keywords
with the same values: `_sub` in `test_session_retrospective` (11 calls, `brief=`) and `_agent` in
`test_repo_lint_budget` (11 calls, `effort=`, `tools=`). In `test_scenario_compare` the two dataclass
defaults `MODELS` and `LIMITS` are dicts, so they are given by `field(default_factory=lambda: ...)`:
the same shared object as before.

### For the lead to judge

`test_quality_adversarial.py`: Ruff's `SIM105` fix turns `try: ... except Exception: pass` into
`with contextlib.suppress(Exception):`. `BLE001` no longer reports it, because no `except` clause is
left; the exception is as blind as before. No exception could be named in its place: a probe run
showed the call (`fetch` with `id="../escaped"`) raises nothing today. The key is deleted. If this
counts as hiding `BLE001`, undo the hunk and restore the key `["BLE001", "SIM105"]`.

### Codes kept

| File | Code | D-6 case | Reason |
|---|---|---|---|
| `tests/gh_fake.py` | `PLR0913` | 1 | `stage_scenario` has 6 arguments, each used by callers in three other files; a dataclass for one argument groups nothing |
| `tests/test_branch_tools_adversarial.py` | `PLR0913` | 1 | `test_inv4_no_two_live_claims_and_strict_kinds_over_dirty`: the arguments are fixtures and parameters (D-5's trap) |
| `tests/test_check_fit.py` | `PLR0913` | 1 | `test_fit_of_a_change`: the same |
| `tests/test_check_handover_pr.py` | `PLR0913` | 1 | `test_only_a_stage_pr_is_checked`: the same |
| `tests/test_check_records.py` | `PLR0913` | 1 | `test_new_relation_dangling_fails`: the same |
| `tests/test_check_test_integrity.py` | `PLR0913` | 1 | two test functions (lines 737, 749): the same |
| `tests/test_quality.py` | `PLR0913` | 1 | `test_an_invalid_entry_exits_2_naming_the_entry_and_the_field`: the same |
| `tests/test_linkml_neo4j_integration.py` | `B017` | 3 | the test is skipped here also with `-m docker` (`7 skipped`, Docker daemon not reachable), so no run names the exception |
| `tests/test_linkml_neo4j_integration.py` | `BLE001` | 1 | `_docker_available` (line 55): several exceptions possible (no `docker` module, no daemon) |
| `tests/test_linkml_neo4j_integration.py` | `RUF100` | 3 | 5 findings without the key: four are the `# noqa: BLE001` of lines 100 to 140, reported only because the key lists `BLE001`; the fifth is the `noqa: PT011` of line 175. All five lines are inside the skipped test functions; the file is not edited |
| `tests/test_stop_gate.py` | `SIM112` | 3 | `os.environ["SystemRoot"]` in a Windows-only test, skipped here |

The `RUF100` of `test_linkml_neo4j_integration.py` that the task names is therefore not removed: it
can go only together with `BLE001`, on a machine with Docker.

### D-4 counts (before / after)

All 42 edited test files: test functions 1715 / 1715, asserted clauses 3613 / 3613, `assert`
statements 3558 / 3558; per file equal in every column, the sets of test function names equal, the
skip and xfail marks equal, the comment tokens equal. Six files have assert statements whose text
changed, each time the finding itself inside the assert: `test_architecture_coverage_text` (2, `zip`),
`test_ui_testing_rows` (1, `zip`), `test_check_page` (1, the date), `test_quality` (1, the date),
`test_rulebook` (2, the date and the f-string), `test_mutate_changed` (1, `.format`).

| File | Tests | Clauses | Asserts |
|---|---|---|---|
| `test_architecture_coverage_text` | 9 / 9 | 15 / 15 | 15 / 15 |
| `test_branch_census` | 39 / 39 | 65 / 65 | 65 / 65 |
| `test_branch_tools_adversarial` | 50 / 50 | 130 / 130 | 127 / 127 |
| `test_check_page` | 15 / 15 | 24 / 24 | 24 / 24 |
| `test_check_test_integrity` | 125 / 125 | 166 / 166 | 166 / 166 |
| `test_code_records` | 2 / 2 | 2 / 2 | 2 / 2 |
| `test_conformance` | 48 / 48 | 109 / 109 | 108 / 108 |
| `test_development_style` | 18 / 18 | 22 / 22 | 22 / 22 |
| `test_flip_records` | 9 / 9 | 23 / 23 | 23 / 23 |
| `test_lead_automation` | 19 / 19 | 62 / 62 | 62 / 62 |
| `test_lead_precheck` | 67 / 67 | 104 / 104 | 103 / 103 |
| `test_mutate_changed` | 25 / 25 | 60 / 60 | 60 / 60 |
| `test_plan_shape` | 43 / 43 | 57 / 57 | 56 / 56 |
| `test_platform_adapter_appsmith` | 33 / 33 | 43 / 43 | 43 / 43 |
| `test_platform_adapter_n8n` | 40 / 40 | 56 / 56 | 53 / 53 |
| `test_platform_adapter_nocodb` | 38 / 38 | 75 / 75 | 74 / 74 |
| `test_progress` | 11 / 11 | 37 / 37 | 37 / 37 |
| `test_project_setup_templates` | 200 / 200 | 669 / 669 | 663 / 663 |
| `test_project_specs` | 29 / 29 | 61 / 61 | 61 / 61 |
| `test_quality` | 91 / 91 | 176 / 176 | 166 / 166 |
| `test_quality_adversarial` | 100 / 100 | 123 / 123 | 118 / 118 |
| `test_render_records` | 9 / 9 | 24 / 24 | 24 / 24 |
| `test_repo_lint_budget` | 36 / 36 | 80 / 80 | 77 / 77 |
| `test_requirements_catalogue` | 29 / 29 | 63 / 63 | 62 / 62 |
| `test_roadmap` | 91 / 91 | 162 / 162 | 160 / 160 |
| `test_roadmap_diagrams` | 10 / 10 | 26 / 26 | 26 / 26 |
| `test_rulebook` | 157 / 157 | 450 / 450 | 443 / 443 |
| `test_sales_write_policy` | 5 / 5 | 7 / 7 | 7 / 7 |
| `test_scenario_affected` | 11 / 11 | 16 / 16 | 16 / 16 |
| `test_scenario_compare` | 30 / 30 | 60 / 60 | 60 / 60 |
| `test_scenario_home_adversarial` | 39 / 39 | 67 / 67 | 63 / 63 |
| `test_scenario_home_attacks` | 43 / 43 | 51 / 51 | 47 / 47 |
| `test_scenario_measure` | 5 / 5 | 15 / 15 | 15 / 15 |
| `test_scenario_scores` | 36 / 36 | 40 / 40 | 40 / 40 |
| `test_session_retrospective` | 73 / 73 | 189 / 189 | 188 / 188 |
| `test_stage_feed` | 28 / 28 | 70 / 70 | 69 / 69 |
| `test_test_strategy` | 25 / 25 | 25 / 25 | 25 / 25 |
| `test_test_suite_care` | 32 / 32 | 90 / 90 | 90 / 90 |
| `test_trigger_cases` | 5 / 5 | 18 / 18 | 18 / 18 |
| `test_ui_testing_rows` | 9 / 9 | 13 / 13 | 12 / 12 |
| `test_use_case_form` | 10 / 10 | 45 / 45 | 45 / 45 |
| `test_workflow_criteria_adversarial` | 21 / 21 | 23 / 23 | 23 / 23 |

### Runs

Task gate, once. `python -m pytest <54 files> -q -rs -n auto -p no:cacheprovider`: the 42 edited
files, the files that import a helper from one of them, `test_own_code_gate.py`,
`test_linkml_neo4j_integration.py` and `test_stop_gate.py`. Exit 0, `3400 passed, 13 skipped, 22
xfailed`. Log: `.gates/task-3.3-pytest.log`. The 13 skips are tests for Windows
(`test_lead_automation.py:188`, `test_lead_precheck.py:944`, `:965`, `:993`,
`test_stop_gate.py:498`, `:507`, `:514`) and for tools not on the path (`test_quality.py:993`,
`:999`, `:1021`, `:1027`, `:1037`, `:1612`). No hunk of the diff is inside one of these functions,
so D-6, case 3 does not arise for an edit.

`make check-own-code`: exit 0 (`All checks passed!`, `628 files already formatted`, mypy `no issues
found in 52 source files`, the guard `ruff.toml:121: gate config changed: lifted by D-2`). Log:
`.gates/task-3.3-check-own-code.log`.

One run before the gate failed and was fixed: `test_scenario_compare.py` did not import (a dict as a
dataclass default); the `default_factory` above is the fix.
