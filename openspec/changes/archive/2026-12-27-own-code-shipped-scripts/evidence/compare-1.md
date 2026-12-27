# Comparison: stage 1

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = eaeb3aff, which is `origin/develop`; the head is
888de736 with this commit on top. The base values were taken on 2026-12-26 from a checkout of
eaeb3aff, after the cleaning and not before the first edit: the commit is fixed, so the values
are the same.

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,327 collected: 6,243 passed, 61 skipped, 23 xfailed | 6,411 collected: 6,333 passed, 55 skipped, 23 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 10 lines, each starts with `M` | yes |
| Imports | | `tomllib` moved inside the import block of `progress.py` and `run_rules.py` (a reorder); no other import line added or removed | yes |
| Help text | exit 0 for each | same exit code and bytes for the 8 changed scripts with a parser, and for `progress.py show` and `progress.py set` | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names no generated file | yes |
| List and silencers | 60 keys under `skills/` | 52 keys: 8 removed, 2 with fewer codes; one comment line added above the key of `phase_times.py`; the second command prints nothing | yes |
| What stays | | the table below | yes |

Tests: the 48 skip lines of the head are all among the 52 of the base, so no test the base ran is
skipped and there is no new skip. The base ran in a temporary checkout without the docs
toolchain, which skipped 6 tests of `tests/test_docs_site.py` that the head runs. The head's run
first reported 6,331 passed and 2 failed, both the freshness of `docs/development/roadmap.html`
after the ticked boxes of `tasks.md`; after `make roadmap` the two pass, and the figure above
counts them. A run before that one failed on the machine's temporary folder (`could not create
numbered dir`, `No space left on device`) and is not counted; the counted run used its own
`--basetemp`.

Help text: `prepare_model.py` and `check_stack.py` build no argument parser and are not in the
row. The other lines the Imports command prints hold the word `import` or `from` in a message, a
comment or a `raise … from`, and are no import.

What stays in the keys of the stage's 11 files:

| File under `skills/` | Code | Reason |
|---|---|---|
| `service-reliability/scripts/decide_action.py` | `BLE001` | stays by D-5 |
| `stack-operations/scripts/check_stack.py` | `BLE001` | stays by D-5 |
| `test-suite-care/scripts/phase_times.py` | `SIM115` | the plugin's two files stay open from `pytest_configure` to `pytest_unconfigure`; Ruff accepts an `open` outside a `with` only through an `ExitStack` that is itself in a `with`, so no form keeps the behaviour and passes. The file is unchanged |

Files a scaffold copies, named in the `CHANGELOG.md` line: `gen_neo4j_constraints.py`
(`project-setup`'s `scaffold.sh`) and `prepare_model.py` (the prototype of `product-discovery`).

## Mutation runs (D-3)

Where coverage sees none of a script's lines, the mutation run takes its place.

| Task | Script under `skills/` | Command | Mutants | Killed | Survived | Skipped | Errored | Time |
|---|---|---|---|---|---|---|---|---|
| 1.3 | `product-discovery/assets/template/scripts/prepare_model.py` | D-3's (D-11), `--tests tests/test_prepare_model.py`, before the cleaning | 488 | 273 | 51 | 159 (`ty`) | 5 | 1,733 s |
| 1.4 | `formal-reasoning/scripts/check_env.py` | D-3's (D-11), `--tests tests/test_formal_reasoning.py`, before the cleaning, `--python` a copy of the environment with `clingo` 5.8.3 | 110 | 38 | 58 | 14 (`ty`) | 0 | 26 s |
| 1.4 | `formal-reasoning/scripts/run_rules.py` | the same | 1,190 | 569 | 256, and 7 timed out | 240 (`ty`) | 118 | 599 s |
| 1.5 | `test-suite-care/scripts/overlap.py` | D-3's (D-11), `--tests tests/test_test_suite_care.py`, before the cleaning | 368 | 244 | 60 | 64 (`ty`) | 0 | 231 s |
| 1.5 | `test-suite-care/scripts/phase_times.py` | the same | 121 | 80 | 25 | 16 (`ty`) | 0 | 71 s |
| 1.5 | `test-suite-care/scripts/refresh_map.py` | the same | 256 | 129 | 72 | 55 (`ty`) | 0 | 322 s |

Task 1.3: coverage with `tests/test_prepare_model.py` reported 171 of 171 lines missed with 47
tests passing, since the tests start the script as a child process. Of the 51 surviving mutants
one is in a line the task changes: line 25, the text of the reserved domain names, changed at its
two ends. `tests/test_prepare_model_present.py` kills it. The other 50 are in lines 56 to 269 that
the task does not change, and are left.

Task 1.4: coverage with `tests/test_formal_reasoning.py` reported every line of both scripts as
missed (child process). The environment of this checkout has neither `clingo` nor `swipl`: 12 of
the 31 tests pass and 19 skip. The mutation runs used a copy of the environment with `clingo`
added (23 pass, the 8 that need `swipl` skip). "Errored" is the tool's "too slow to decide" under
load, counted neither as killed nor as survived.

- `check_env.py`: the task changes lines 50 and 61; 7 mutants survived there.
  `tests/test_check_env_present.py` states the label of each missing engine and what `--need`
  returns.
- `run_rules.py`: the task restructures the checks of `load_tests` (lines 164 to 169, 16 survived,
  3 undecided) and the Prolog findings of `lint` (lines 133 to 138, 2 undecided), and renames or
  names a constant in lines that only `swipl` reaches (268, 292, 293; 30 survived).
  `tests/test_run_rules_present.py` states the refusal text of each check, the order of the
  findings, and what the script does with the version line, exit code and error stream of a
  stand-in `swipl`, so it needs no engine. A line that only names a constant or the renamed
  exception gets no test of its own where a test runs it (D-3).

Task 1.5: coverage with `tests/test_test_suite_care.py` reported every line of the three scripts
as missed (child process), with 53 tests passing.

- `overlap.py`: the task changes lines 32, 53, 65, 106, 107 and 152; 2 mutants survived there
  (the advice text of line 65, the `call` half of line 106). `tests/test_overlap_present.py`
  states the whole error stream and that only a passed call counts.
- `phase_times.py`: the task changes no line; `SIM115` stays in its key. The two files stay open
  from `pytest_configure` to `pytest_unconfigure`, and Ruff accepts an `open` outside a `with`
  only through an `ExitStack` that is itself in a `with`, so no form keeps the behaviour and
  passes. `tests/test_phase_times_present.py`, written before this was found, states that both
  files are closed at unconfigure (3 of the 8 survivors of lines 41 to 49) and is kept.
- `refresh_map.py`: the task changes lines 36, 45, 56, 57, 62, 64, 96 and 112; 7 mutants survived
  there (the `ERROR` half of line 45, the two messages of lines 57 and 62).
  `tests/test_refresh_map_present.py` states each.
