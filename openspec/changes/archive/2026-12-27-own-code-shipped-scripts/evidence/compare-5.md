# Comparison: stage 5

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 9a95f94c, which is `origin/develop`; the head is
7018cfd7 with this commit on top. The base values were taken on 2026-12-26 before the first edit,
on 9a95f94c itself. No pull request was open when the stage started, so no script is held back
(D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,745 collected: 6,656 passed, 59 skipped, 30 xfailed | 6,764 collected: 6,675 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 9 lines, each starts with `M` | yes |
| Imports | | none added, removed or moved; the one line the command prints is no import | yes |
| Help text | | none of the nine scripts builds an argument parser: each reads `sys.argv` itself, so its tests cover the command line under INV-1 | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names `quality/setup-manifest.json` only | yes |
| List and silencers | 42 keys under `skills/` | 34 keys: 8 removed, 1 with fewer codes; the second command prints nothing | yes |
| What stays | | the table below | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head, so no test the base ran is
skipped and there is no new skip. The head has 19 tests more, all passing: 15 in
`tests/test_project_specs_present.py` and 4 in `tests/test_artefact_checks_present.py`. Both runs
used their own `--basetemp`. The head run was taken after `make bundles`: before it, the tests
that compare a scaffold with `quality/setup-manifest.json` fail on each changed check
(`versions: differs from 5.4.0`), which is why a builder's own run of
`tests/test_project_setup_templates.py` and `tests/test_conformance.py` was red (D-27).

Imports: the line the command prints is `raise RefusedError(f"{path}: cannot parse") from error` in
`flip_records.py`, which holds the word `from`.

What stays in the keys of the stage's 9 files:

| File | Code | Reason |
|---|---|---|
| `skills/project-setup/assets/templates/quality/check_fit.py` | `TID251` | stays by D-5: an environment read in a single-file script; its line is untouched |

The keys of the other eight files leave the list. In `check_records.py`, `C901` is fixed for
`check`: its row loop moves, statements in their order, to `_row_failures` in the same file, and
the import of LinkML stays inside `check`; `B023` is fixed by binding `base` as a default argument
of `target`, whose two closures are called only inside the same turn of the loop, so the value is
the one they read before. In `flip_records.py`, `B905` is `strict=False`, and `N818` leaves the
key: the exception is `RefusedError` and `Refused` is its alias. No path prints the name: every
raise is inside `run`, `main` catches it and prints its text only, the script holds no
`type(x).__name__` and no `repr` of it, and no other file or test reaches `flip_records.Refused`.
The 40 `PLR2004` findings of the nine files are named constants in the file of each, above the
first use, with the value unchanged.

Files a scaffold copies: all nine. Eight are in `quality/setup-manifest.json`, as
`scripts/quality/<name>`; `stage_use_cases.py` is copied to `docs/stage_use_cases.py` by
`scaffold.sh`. The `CHANGELOG.md` line names each.

## Coverage runs (D-3)

The tests start most of these scripts as child processes, so the plain coverage run of D-3 sees
none or few of their lines. Coverage with `patch = subprocess` in its settings file sees a script
started with `sys.executable`, and took the place of the mutation run here (D-27). The figures are
of the base; the line numbers are the base's.

| Task | File | Lines missed | Of which in lines the task changes | How measured |
|---|---|---|---|---|
| 5.1 | `check_records.py` | 6 of 182: 102, 122-123, 188, 289-290 | 0 | child processes |
| 5.1 | `render_records.py` | 4 of 51: 60-61, 72-75 | 0 | child processes |
| 5.1 | `flip_records.py` | 3 of 102: 81, 138-139 | 0 | child processes |
| 5.2 | `project_specs.py` | 125 of 211 | 8: 235, 247, 261, 263, 309, 315, 322, 323 | in the tests' process |
| 5.2 | `stage_use_cases.py` | 6 of 67: 37, 65-66, 82-84 | 0 | child processes, by the lead |
| 5.2 | `artefact_checks.py` | 16 of 34 | 1: 49 | in the tests' process |
| 5.3 | `check_contracts.py` | 3 of 61: 49, 98, 102 | 0 | in the tests' process |
| 5.3 | `check_port_contracts.py` | 8 of 156: 78, 83, 111, 113, 174-175, 314-315 | 0 | child processes, by the lead |
| 5.3 | `check_fit.py` | 0 of 70 | 0 | child processes, by the lead |

Lines 122-123 of `check_records.py` run under `python -S` in `test_missing_linkml_exits_2`, where
coverage cannot load; they are unchanged. The figures of `project_specs.py` and
`artefact_checks.py` are of the plain run, which leaves out what their child processes run; each
line it reports as missed among those the task changes got a test all the same.

Two test files of the present behaviour were added, committed before the cleaning (03bf3f44):
`tests/test_project_specs_present.py`, 15 tests, and `tests/test_artefact_checks_present.py`, 4
tests. Both pass on the scripts as they were at 9a95f94c, in a checkout of that commit.
