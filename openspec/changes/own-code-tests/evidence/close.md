# Close: the Ruff list for the tests

Written by task 3.4 on 2026-12-26, with Ruff 0.17.5 (the gate's pin), on the working tree over
`ec79fb57`. Sources: `baseline.md`, `compare-1.md`, `compare-2.md`, `compare-3.md`. Task 3.4 found
no key left with no code and deleted none; it edited no test file and not `ruff.toml`.

## The success measure

| Measure | Baseline | At the close | Command or source |
|---|---|---|---|
| Test files with a key on the Ruff list | 132 keys (`baseline.md`, A-1) | 18 keys, each named below with rule and reason; 87 at the base of stage 3 (`3fc1cb7c`) | `tomllib` reading of `ruff.toml`: the keys that start with `tests/`, less `tests/**/*.py`. Keys with no code: `[]`; with `*`, `?` or `[`: `[]`; keys or codes added since `3fc1cb7c`: none |
| Test functions per file | recorded before each task | equal in every file. Stage 3: 76 test files changed, 2444 / 2444 | `ast` count per file, `3fc1cb7c` against the tree; stages 1 and 2: `compare-1.md`, `compare-2.md` |
| Asserted clauses per file | recorded before each task | not lower in any file. Stage 3: 5122 / 5122 clauses, 5044 / 5044 `assert` statements, equal per file | the same count; stage 1 raised the `assert` statements and kept the clauses (`compare-1.md`) |
| Full suite: collected, passed, skipped | stage 1 base `aa679509`: 6309, 6241, 45. Stage 2 base: 6314, 6252, 39 | stage 1 head `0ebe62ff`: 6309, 6241, 45. Stage 2 head `e4271357`: 6316, 6254, 39 (two new tests). Stage 3 head `0d915aaa` (`make validate` PASS): 6265 passed, 39 skipped, 23 xfailed, skipped not higher than the 39 of stage 2 (no test added or removed here; the passed count moved with develop, merged in) | `compare-1.md`, `compare-2.md`; stage 3: the lead's run |
| Files changed outside `tests/`, `ruff.toml`, `CHANGELOG.md` and this change's folder | none | stage 3: `docs/development/roadmap.html` only, the generated page allowed by D-10 | `git diff --name-only 3fc1cb7c HEAD -- . ':!tests' ':!openspec/changes/own-code-tests'` |

Rules on the test keys: 28 at the base of stage 3, 8 now (`PT018` 6 files, `TID251` 7, `PLR0913` 7,
`C901` 1, `B017` 1, `BLE001` 1, `RUF100` 1, `SIM112` 1).

`make check-own-code` on this tree: exit 0, log `.gates/task-3.4-check-own-code.log`.

## The keys that stay

Every key of `ruff.toml` that names a file under `tests/`, 18 in all. The case is the case of D-6.

| Key | Rule | Case | Reason | Source |
|---|---|---|---|---|
| `tests/gh_fake.py` | `PLR0913` | 1 | `stage_scenario` has 6 arguments, each used by callers in three other files; a dataclass for one argument groups nothing | `compare-3.md` |
| `tests/platform/fixtures.py` | `TID251` | 2 | one of the four files the default suite does not run; no task edits it | `compare-2.md` |
| `tests/platform/roundtrip.py` | `C901`, `TID251` | 2 | the same | `compare-2.md` |
| `tests/prototype/browser_gate.py` | `TID251` | 2 | the same | `compare-2.md` |
| `tests/prototype/conftest.py` | `TID251` | 2 | the same | `compare-2.md` |
| `tests/stubs.py` | `TID251` | 3, by analogy | `os.environ["SYSTEMROOT"]` in `bare_env`, in the branch `if WINDOWS`, which does not run on Linux | `compare-2.md` |
| `tests/test_branch_tools_adversarial.py` | `PLR0913` | 1 | `test_inv4_no_two_live_claims_and_strict_kinds_over_dirty`: the arguments are fixtures and parameters | `compare-3.md` |
| `tests/test_check_fit.py` | `PLR0913` | 1 | `test_fit_of_a_change`: the same | `compare-3.md` |
| `tests/test_check_handover_pr.py` | `PLR0913` | 1 | `test_only_a_stage_pr_is_checked`: the same | `compare-3.md` |
| `tests/test_check_records.py` | `PLR0913` | 1 | `test_new_relation_dangling_fails`: the same | `compare-3.md` |
| `tests/test_check_test_integrity.py` | `PLR0913` | 1 | two test functions: the same | `compare-3.md` |
| `tests/test_formal_reasoning.py` | `PT018` | 3 | 3 assertions in tests skipped here (`swipl not on PATH`, `clingo not installed`) | `compare-1.md`, Fix 1 |
| `tests/test_lead_precheck.py` | `PT018` | 3 | 1 assertion in a Windows-only test | `compare-1.md`, Fix 1 |
| `tests/test_linkml_neo4j_integration.py` | `B017` | 3 | the test is skipped here also with `-m docker` (Docker daemon not reachable), so no run names the exception | `compare-3.md` |
| | `BLE001` | 1 | `_docker_available`: several exceptions possible | `compare-3.md` |
| | `RUF100` | 3 | the four `# noqa: BLE001` are reported only while the key lists `BLE001`, the fifth is a `noqa: PT011`; all in skipped tests | `compare-3.md` |
| `tests/test_quality.py` | `PLR0913` | 1 | `test_an_invalid_entry_exits_2_naming_the_entry_and_the_field`: fixtures and parameters | `compare-3.md` |
| | `PT018` | 3 | 1 assertion in a test skipped here (`ls-lint not on PATH`) | `compare-1.md`, Fix 1 |
| `tests/test_stage_use_cases.py` | `PT018` | 3 | 2 assertions in a test skipped without `RUN_ANTORA=1` | `compare-1.md`, Fix 1 |
| | `TID251` | 3 | `os.environ.items()` in the helper `make`, called only by the three tests skipped without `RUN_ANTORA=1` | `compare-2.md` |
| `tests/test_stop_gate.py` | `PT018` | 3 | 3 assertions in Windows-only tests | `compare-1.md`, Fix 1 |
| | `SIM112` | 3 | `os.environ["SystemRoot"]` in a Windows-only test | `compare-3.md` |
| | `TID251` | 1 and 3 | the same read, in the same Windows-only test | `compare-2.md` |
| `tests/test_worktree_claim.py` | `PT018` | 3 | 2 assertions in Windows-only tests | `compare-1.md`, Fix 1 |

Not a file key and not counted: `"tests/**/*.py" = ["PLR2004"]`, the standing exemption of the gate
(literal expected values), which this change does not touch.

## What a later change could remove

On a machine with Docker, `B017`, `BLE001` and `RUF100` of `test_linkml_neo4j_integration.py`
together; on Windows, the `PT018`, `SIM112` and `TID251` of the Windows-only tests; with `swipl`,
`clingo`, `ls-lint` and Antora installed, the remaining `PT018`. This change opens no issue for them.
