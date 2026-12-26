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
