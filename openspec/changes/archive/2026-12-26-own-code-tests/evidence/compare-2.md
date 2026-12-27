# Comparison: own-code-tests, stage 2

## Task 2.2: the tests' environment reads routed

Base `ffa396d6`, `ruff 0.17.5`. Its files: the 26 test files whose key holds `TID251` in
`baseline.md`, less the four of D-6, case 2. Each read of `os.environ` becomes a call of
`environment()` of `tests/config_resolver.py`, at the place of the read, by hand; then `make format`
(2 files reformatted). No file of the 26 assigns to `os.environ` or mutates it, so cases 1 and 4 of
D-6 do not arise.

| Count over the 26 files (D-4) | Before | After |
|---|---|---|
| Test functions | 972 | 972 |
| Asserted clauses | 2,505 | 2,505 |
| `assert` statements | 2,467 | 2,467 |
| Uses of `os.environ` | 75 | 3 |
| Calls of `environment()` | 0 | 72 |

Per file: the number of test functions and the number of asserted clauses are equal in all 26. No
file was put back by the error matrix. 25 files changed; `tests/test_stop_gate.py` is unchanged.

Read at import time before and after, 3: `REQUIRE` of `tests/test_formal_reasoning.py`, `RUFF` of
`tests/test_project_setup_templates.py` and `needs_antora` of `tests/test_stage_use_cases.py`. The
other 69 calls stand inside the function that held the read, so each child process receives the
environment of the moment of the call, as before (INV-2).

Edits beside the read, each forced by it:

- `import os` is deleted in the 11 files that no longer use `os` (`F401`, D-5's row of the safe
  codes, by hand): `test_branch_census`, `test_branch_tools_adversarial`, `test_docs_site`,
  `test_formal_reasoning`, `test_portfolio_adapters`, `test_portfolio_facts`, `test_pr_trace`,
  `test_quiet_gate`, `test_scenario_adversarial`, `test_stage_feed`, `test_use_case_spec`.
  `tests/test_pr_trace.py` and `tests/test_scenario_adversarial.py` list `F401`, so Ruff did not
  report theirs; it is deleted all the same.
- `tests/test_use_case_spec.py`: the local variable `environment` of `openspec()` is renamed `env`
  (two lines), because it would hide the imported function.

`ruff.toml`: `TID251` left the key of 23 files, and 6 of those keys, left with no code, are deleted
(`test_derive_importlinter`, `test_docs_site`, `test_model_targets`, `test_portfolio_facts`,
`test_prepare_model`, `test_worktree_setup`); no key and no code is added, and the settings outside
`[lint.per-file-ignores]` are equal (compared with the base by `tomllib`).

### `TID251` kept

Line coverage of the run below (`--cov=tests`) shows, per call of `environment()`, whether its
statement was executed. All were but one; two more reads were never routed because no run here
reaches them.

| File | Rule | Case | Read kept | Why no run proves it |
|---|---|---|---|---|
| `tests/test_stop_gate.py` | `TID251` | D-6, cases 1 and 3 | `os.environ["SystemRoot"]` in `test_windows_folder_of_another_owner_is_not_trusted` | skipped: `the Windows owner check`; no marker runs it here. Not edited. Also case 1: on Windows `os.environ` is case-insensitive and `dict(os.environ)` holds upper-case keys, so `environment()["SystemRoot"]` would raise `KeyError`; D-7's "a copy serves all three" does not hold for this read |
| `tests/test_stage_use_cases.py` | `TID251` | D-6, case 3 | `os.environ.items()` in the helper `make` | only the three tests skipped by `set RUN_ANTORA=1 to build the site` call it. Edit undone; the read of `needs_antora`, at import time, is routed |
| `tests/stubs.py` | `TID251` | D-6, case 3, by analogy | `os.environ["SYSTEMROOT"]` in `bare_env`, in the branch `if WINDOWS` | a helper, not a test function: the function runs, the branch does not on Linux. Edit undone; the two other reads of the file are routed. For the lead to confirm or route |

The four files of D-6, case 2 are untouched and keep their keys.

### The runs

`python -m pytest <30 files> -q -rs -n auto --cov=tests`: the 25 test files of the task and the
test files that import `tests/stubs.py` or `tests/gh_fake.py`, which imports it
(`test_lead_automation`, `test_lead_precheck_adversarial`, `test_merge_ready`, `test_stubs` beside
those of the task). Exit 0: `1706 passed, 32 skipped, 22 xfailed in 244.53s`.

The `-rs` summary (cases): `clingo not installed` (11), `swipl not on PATH` (8), `set RUN_ANTORA=1
to build the site` (3), `the Windows owner check` (3), `the Windows paths` (3), `the Windows process
check` (2), `Windows only: a claim records its process's start time` (1), `Windows only: a venv with
Scripts/python.exe and the python3 Store stub` (1). Each is a condition of the machine; none is new:
the same reasons and case counts stand for these files in `compare-1.md`, fix 1.

The marker run: `python -m pytest tests/test_mutate_changed.py -q -m mutation`: `2 passed, 38
deselected`. Every routed read of that file was already executed in the default run.

After the two edits were undone: `python -m pytest tests/test_stage_use_cases.py tests/test_stubs.py
tests/test_quiet_gate.py -q -rs -n auto`: `56 passed, 3 skipped` (the three of `RUN_ANTORA`).

`ruff check <the 26 files>`: `All checks passed!`.

## The suite, base and head (D-4)

The suite of `make validate` (`.gates/stage-2.log`) on the head, and the same figure of stage 1's gate
on the base (the head of stage 1, `ed3dd100`, whose tree equals the base `a94f1241` but for the
roadmap page and notes). The head holds the two new tests of task 2.1.

| Commit | Collected | Passed | Skipped | Xfailed | Time |
|---|---|---|---|---|---|
| base | 6314 | 6252 | 39 | 23 | not kept |
| head e4271357 | 6316 | 6254 | 39 | 23 | 332 s |

Passed rose by 2 (the new tests), skipped did not rise: the row of D-4 holds.
