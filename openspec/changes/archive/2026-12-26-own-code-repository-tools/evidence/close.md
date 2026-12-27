# The close: own-code-repository-tools

Task 6.6, measured on 2026-12-26 at 364ff48a plus the uncommitted files of tasks 6.5 and 6.6, with
Ruff 0.17.5, mypy 1.20.2 and Python 3.14.3 (the `.venv` of the worktree). The baseline is
`evidence/baseline.md`: the Ruff list at b1120c93 (task 1.1) and the type list at f6222825 (task
1.3). Each command is run from the root of the repository.

**Result.** The six stages were reached. The type list holds no module of `tools/`. The Ruff list
holds 6 files of `tools/`, each named below with its codes and its reason. `lint.py` defines one
function, the entry point.

## The success table of `proposal.md`, measured again

| Measure | Baseline | At the close | Command |
|---|---|---|---|
| Files of `tools/` on the Ruff list | 35 keys holding 93 codes, of 51 files | **6** keys holding 7 codes, of 63 files; each is named below | `grep -c '^"tools/' ruff.toml` prints 6; the baseline: `git show b1120c93:ruff.toml \| grep -c '^"tools/'` prints 35 |
| Modules of `tools/` on the type list | 32 sections holding 97 codes; 409 errors in 32 files before the list | **0** sections; `make check-own-code` runs the type check and `mypy` reports no issue in 63 source files | `grep -c '^\[mypy-tools' mypy.ini` prints 0; the baseline: `git show f6222825:mypy.ini \| grep -c '^\[mypy-tools'` prints 32; `make check-own-code` exits 0 |
| Check functions in `repo_lint/lint.py` | 110 functions in 2,711 lines | **1** function in 439 lines: `main`, the entry point; the file holds the three lists of checks and the re-exported names, and no check function is still listed | `grep -c '^def ' tools/repo_lint/lint.py` prints 1; the baseline: `git show b1120c93:tools/repo_lint/lint.py \| grep -c '^def '` prints 110 |
| Output of `make lint` on the repository and on each lint fixture, before and after each area | recorded per pull request | **5 of 5** comparisons equal (stages 1, 2, 3, 4 and 6): same exit code 0, same sha256 of the text and of the JSON at base and head; stage 5 moved functions only and its body comparison is equal (129 of 129 function bodies). The lint fixtures run in the test row | `REPO_LINT_DATE=2026-01-01 python -m tools.repo_lint --json <f>` at each base and head: the Lint row of `compare-1.md` to `compare-4.md` and `compare-6.md`; the body command of `compare-5.md` |
| Bytes written by each generator | recorded per pull request | **0** files changed by the generators at the head of stages 1, 2, 3, 4 and 6; the one exception recorded is the roadmap page, which follows the ticks of `tasks.md` and not the code (`compare-2.md`) | `make bundles skill-inventory artefact-overview roadmap`, then `git status --porcelain` the same before and after: the Generators row of each comparison report |
| Tests collected, and tests skipped | 6309 collected, 39 skipped (the base of stage 1, `compare-1.md`) | **6514** collected (6452 passed, 23 xfailed) and **39** skipped at the head of stage 6: collected not lower, skipped not higher; each stage's own pair of figures is equal or better in its report | `python -m pytest tests/ -q -n auto`: the Tests row of `compare-6.md`, and of each report before it |

The Ruff baseline of the proposal's table (34 of 50 files, 404 type errors) is of 2026-12-25; task
1.1 and task 1.3 measured 35 keys and 32 sections, and the table above uses those.

Not used to reach it, checked on the whole change with
`git diff b1120c93 -- tools | grep -E '^\+.*(noqa|type: ignore|\bAny\b|cast\()'`: 2 lines, both
prose (a comment and a docstring of the lint that hold the word "Any"). No `noqa`, no
`type: ignore`, no `Any` annotation and no `cast` was added. No rule or error code is switched off
outside the lists (`test_type_settings_are_the_planned_ones` passes). The comparison reports
record, per stage, that no existing test changed but the two edits the design excepts
(`compare-1.md`, `compare-5.md`) and that `tools/` imports no new package.

## Files still listed

The Ruff list, 6 files and 7 codes. Each has no fix that keeps behaviour and the existing tests.
The reasons are those of `compare-3.md` and `compare-4.md`; each code still fails today
(`ruff check tools` with the 6 keys removed reports these 7 findings and no other).

| File | Code | Reason | Stage |
|---|---|---|---|
| `tools/scenarios/home.py` | `PLR0913` | `scratch_home` takes six arguments; `run.py` and the existing tests pass them, and no existing test may change | 3 |
| `tools/scenarios/home.py` | `BLE001` | the keep step catches every exception to fail closed and print the class name; a narrower catch lets a login stay in a kept folder | 3 |
| `tools/scenarios/approvals.py` | `PLR0913` | `decide` takes ten keyword arguments; the existing tests call it with them | 3 |
| `tools/scenarios/compare.py` | `PLR0913` | `compare` takes eight arguments; `commands.py` and the existing tests call it with them, and a call outside the module may not change | 3 |
| `tools/scenarios/run.py` | `BLE001` | after a paid session, whatever fails in the measure or the keep step, the final line is written; a narrower catch loses the record of a paid run | 3 |
| `tools/outcome_upload.py` | `PLR0913` | `runs_command` takes six positional arguments; the existing tests call it with them | 3 |
| `tools/repo_lint/contract.py` | `DTZ011` | `_run_date` reads the local day with `date.today()`; the day a due date is compared with is the day of the person who runs the lint, and the tests replace `contract.date` | 4 |

The type list: no module of `tools/` is listed. Areas 1, 2 and 5 left both lists whole.

The template's lasting line for `**/config_resolver.py` is no entry of a file (assumptions A-1
and A-3 of the baseline).

## Stages not reached

None. Stages 1 to 5 are merged (pull requests #1100, #1104, #1107, #1116 and #1120); stage 6 is on
`feature/own-code-repository-tools`, and its pull request is the lead's to open.

Left open by the plan, not by a stage: the CI step that runs mypy on Python 3.11 is unproved while
the validate workflow is off (the open todo of `tasks.md`, issue #1101).

## The component row for the owner's reading

Task 1.5 wrote one draft row, since `tests/test_code_records.py` existed when
`tools/config_resolver.py` was created:

`architecture/modules/architecture/examples/components.csv`, line 28, row **C-27**,
"Configuration reader", `status` `draft`, `package` `tools/config_resolver.py`, `runs_on` DN-1,
confirmed by `pytest tests/test_code_records.py`. Its `read_by` and `read_on` cells are empty.

The row is the owner's to read, as they read the rows of `own-code-architecture`; it becomes
present at that reading. No agent wrote `read_by` or ran `make page-read`, and row C-26 is
unchanged. A draft row keeps the records checks green, so the archive does not wait for the
reading.
