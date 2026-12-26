# Comparison of stage 6

The comparison of design.md (the comparison report), run on 2026-12-26 with Python 3.14.3, Ruff
0.17.5 and mypy 1.20.2 (the `.venv` of the worktree, for both sides). Base: 13a7bc77, the stage's
base and the merge base with `origin/develop`, in a git worktree made for the run under the
temporary directory and removed after it. Head: 364ff48a plus the uncommitted files of tasks 6.5
and 6.6 (this file excepted): the changelog line and `evidence/close.md`.

| Row | Base | Head | Equal |
|---|---|---|---|
| Lint on the repository | exit 0; text sha256 `24083aa3…9e8e97c2`; JSON sha256 `272db925…6675d805` | exit 0; the same two sums | yes |
| Generators | exit 0; `git status --porcelain` the same before and after (nothing) | exit 0; `git status --porcelain` the same before and after (nothing) | yes |
| Tests | 6509 collected: 6441 passed, 45 skipped, 23 xfailed | 6514 collected: 6452 passed, 39 skipped, 23 xfailed | yes: 5 tests added, none lost, skipped not higher |
| Existing tests changed | none | none | yes |

The lint and generator rows of the head were run on 364ff48a with a clean tree, before the files
of 6.5 and 6.6 were written; the test row of the head was run with them.

The base skipped 6 tests more than the head (45 against 39), and passed 6 fewer beyond the 5
added. The base ran in the temporary worktree and the head in the worktree of the branch; which 6
tests skipped there, and why, was not examined (the run did not print the skip reasons, and the
worktree is removed). 39 skipped is the figure of every stage before.

The 5 added tests are in the one new file of task 6.1, `tests/test_roadmap_present.py`: 4 test
functions, one of them with two cases, written and passing on the base before any product change.
It reuses the builders of `tests/test_roadmap.py` by import.

Two outputs of the area, compared by hand beside the rows above, with the code of the base and of
the head on the tree of the head (`cmp`, equal each time): the page that
`python -m tools.roadmap --repo . --out <file>` writes (102,058 bytes); the text of
`python -m tools.roadmap next --repo .` (73 bytes) and of `next --json` (248 bytes); the text of
`--help` and of `next --help`.

## The lists after area 5

Area 5 is `tools/roadmap/`: `cli.py`, `derive.py`, `diagrams.py`, `page.py`, `queue.py`,
`view.py`, `__init__.py` and `__main__.py`. At the base, with the entries of the area removed,
Ruff reported 17 findings in 5 files and mypy 54 errors in 3 files.

- The Ruff list: the 5 keys of area 5 are deleted (`derive.py` in task 6.2; `cli.py`,
  `diagrams.py`, `page.py` in task 6.3; `queue.py` in task 6.4); `view.py`, `__init__.py` and
  `__main__.py` had none. No file of area 5 is left on it.
- The type list: the 3 sections of area 5 are deleted (`derive` in task 6.2, `diagrams` in task
  6.3, `queue` in task 6.4). No section of a file of `tools/` is left, so task 6.5 deleted and
  restored none, and changed neither settings file.
- Entries kept in area 5: none.
- The keys of the earlier areas stay as `compare-3.md` and `compare-4.md` name them: 6 keys
  holding 7 codes (`tools/outcome_upload.py`, `tools/repo_lint/contract.py`,
  `tools/scenarios/approvals.py`, `compare.py`, `home.py`, `run.py`). Each code still fails:
  `ruff check tools` with those 6 keys removed reports 7 findings, one per code kept.
  `evidence/close.md` lists them with their reasons.
- Codes added to the section of a listed caller: none, at the head or during the stage.
- A clean caller that failed and was fixed in its task: `tools/roadmap/cli.py` in task 6.4.
  `queue.startable` takes the typed document, and `_source_errors` returns the document or none,
  so `cli._next` tests `errors or doc is None` (the document is none only with errors: the same
  path).
- Added since the base: no key in the Ruff settings (the diff against 13a7bc77 is the 5 deleted
  keys); no section and no code in the type settings (the diff is the 3 deleted sections).
- The template's lasting line for `**/config_resolver.py` stays; it is no entry.

## Imports added in `tools/`

For INV-6: `from typing import TypedDict` in `tools/roadmap/derive.py`, and `Sequence` from
`collections.abc` in place of `typing` in `tools/roadmap/cli.py`. Both are of the standard
library; the imports inside the package stay relative, and no file of the area imports another
package of `tools/`.

## Left unchanged

- No line with a finding was left unchanged.
- Two places have no test and no finding, and are untouched: `cli.main` (one line, `return
  run()`) and `tools/roadmap/__main__.py` (3 statements); no test starts `python -m tools.roadmap`
  as a process. Every other line of the package is run by a test at the head (`derive.py`,
  `diagrams.py`, `page.py`, `queue.py` and `view.py` at 100 percent).
- `view.py`, `__init__.py`, `__main__.py`, `page.css`, `page.js` and the package's `README.md`
  are untouched.

## Behaviour notes

- `derive.py` holds record types (`TypedDict`) for the parsed roadmap file, as
  `roadmap-schema.yaml` describes it (`Doc`, `Initiative`, `Epic`, `Group`, `Issue`), where the
  planned row says `dict[str, object]`, as in the stages before. An optional key sits in a
  subclass with `total=False`, which is valid on Python 3.10. `schema_errors` takes `object`: it
  runs before the shape is known.
- `_source_errors` returns the document or none, with the errors. `drift_errors`, `main` and
  `cli._next` test `errors or doc is None`; the document is none only when the file cannot be
  read, and that case has an error.
- `_gate_score` keeps the match of the last run line instead of searching the line a second
  time, and tests `not score or not verdict`, which is the same condition.
- `_group_errors` was too complex: its first loop is the private function `_group_kinds`. The
  statements keep their order, so the messages keep theirs.
- `_epic_row` took seven arguments: it takes a private frozen dataclass (`_Rows`: the repository
  folder, the changes, the finished ids and the repository name), built once in `view`, its one
  caller.
- `diagrams.bar_length` reads `UNITS.get(row.appetite or "", 1)`: no appetite still gives 1,
  since neither none nor the empty text is a key.
- `queue.startable` tests `folder is not None` in the delivering branch and in the gated branch,
  where the folder is read. An EPIC in either position has an open folder (`derive.position`
  gives `candidate` without one), so no item changes; before, such an input raised `TypeError`
  or `AttributeError`.
- The compared texts are named constants in the module that compares them, above their first
  use. Every name that `lead-precheck.py` and `portfolio/adapters/roadmap.py` read is kept, and
  `derive.RoadmapError`.

## Gates at the head

- `make lint`: exit 0. `make check-own-code`: exit 0 (`ruff check`, `ruff format --check`,
  `mypy` with no issue in 63 source files, and the guard).
- The test row above is the run of the whole suite at the head.
