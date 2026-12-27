# Comparison: stage 6

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = fcb684d9, which is `origin/develop`; the head is
f7c647ca with this commit on top. The base values were taken on 2026-12-26 before the first edit,
on fcb684d9 itself. No pull request was open when the stage started, so no script is held back
(D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,764 collected: 6,675 passed, 59 skipped, 30 xfailed | 6,767 collected: 6,678 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 9 lines, each starts with `M` | yes |
| Imports | | one changed: `from datetime import date` is `from datetime import datetime` in `check_page.py`, the standard library; the other lines the command prints are no imports | yes |
| Help text | | `external_sources.py --help`: same bytes and exit code; the lead compared it, and the builder also `fetch --help` and `paths --help`. The other eight scripts build no argument parser | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names `quality/setup-manifest.json` only | yes |
| List and silencers | 34 keys under `skills/` | 25 keys: 9 removed; the second command prints nothing | yes |
| What stays | | nothing: no key of the stage's nine files is left | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head, so no test the base ran is
skipped and there is no new skip. The head has 3 tests more, all passing: one each in
`tests/test_check_profile_present.py`, `tests/test_check_style_present.py` and
`tests/test_external_sources_present.py`. Both runs used their own `--basetemp`. The head run was
taken after `make bundles`; it showed 6,676 passed and 2 failed, both on the roadmap page
(`docs/development/roadmap.html: stale`), which the ticks of `tasks.md` make stale. After
`make roadmap` the two pass, run alone, which gives the 6,678; the full gates run the whole suite
again on the head.

Imports: the lines the command prints beside the one above are `raise UnreadableError(...) from
error` (four, the renamed exception), one docstring of `check_setup.py` holding the word `from`,
and the removed `noqa` line of `external_sources.py`.

What changed, by code:

- `PLR2004`: named constants in the file of each, above the first use, values unchanged. This
  repository's settings also count compared strings, so the findings were more than
  `evidence/baseline.md` gives: 19 in the three files of 6.1, 20 in those of 6.2, 13 in those of
  6.3.
- `DTZ011` in `check_page.py`: `datetime.now().astimezone().date()`, still the local date.
- `N818` leaves all four keys that held it. `Unreadable` of `check_profile.py`, of `check_style.py`
  and of `check_setup.py` is `UnreadableError`, and `InputErrors` and `Refused` of
  `derive_importlinter.py` are `InputError` and `RefusedError`, each with the old name as an
  alias. No path prints one of these names: in each script every raise is inside `main`'s `try`,
  which prints the message only. The three `type(error).__name__` lines of `check_setup.py` print
  the name of the caught `OSError`, `ValueError` or import error, never of `Unreadable`; and
  `check_setup.py` catches `check_profile.Unreadable`, which the alias serves, and prints its
  text. Task 6.2's *Keep* line expected `N818` might stay in `check_setup.py`; by D-5's test it
  does not (D-30).
- `B905` in `check_style.py`: `strict=False`.
- `C901` in `check_setup.py`: `problems` hands two blocks, statements in their order, to
  `_pin_findings` and `_script_findings` in the same file; no early return was added.
- `RUF100` in `external_sources.py`: the unused `noqa` comment is removed.

Files a scaffold copies: all nine. Six are in `quality/setup-manifest.json`, as
`scripts/quality/<name>`; `scaffold.sh` copies `test_lanes.py` to `tests/unit/test_lanes.py` (with
the test queue), `changed.py` to `tests/changed.py` and `mutate_changed.py` to
`tests/mutate_changed.py`. No placeholder line changed. The `CHANGELOG.md` line names each.

## Coverage runs (D-3)

Coverage with `patch = subprocess` in its settings file, as in stage 5 (D-27), by each builder on
the unedited scripts with the test files that name them; no mutation run was needed. The line
numbers are the base's. The templates are run from rendered copies, so their rows unite the lines
run over the copies.

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 6.1 | `check_page.py` | 5 of 85: 62, 108-109, 115-119 | 0 |
| 6.1 | `check_profile.py` | 4 of 143: 81-82, 132, 155 | 1: 155, the raise for an unknown tier |
| 6.1 | `check_style.py` | 4 of 145: 23-25, 167 | 1: 167, the raise in `walk_error` |
| 6.2 | `check_setup.py` | 11 of 241: 70-71, 119, 211-212, 255-256, 267, 284, 305-306 | 0 |
| 6.2 | `derive_importlinter.py` | 2 of 156: 268, 309 | 0 |
| 6.2 | `external_sources.py` | 3 of 86: 31-32, 152 | 1: 31, the line of the removed `noqa` |
| 6.3 | `test_lanes.py` | 0 of 27 | 0 |
| 6.3 | `changed.py` | 2 of 68: 93-94 | 0 |
| 6.3 | `mutate_changed.py` | 2 of 79: 121-122 | 0 |

Three test files of the present behaviour were added, one test each, committed before the cleaning
(530eb776): `tests/test_check_profile_present.py`, `tests/test_check_style_present.py` and
`tests/test_external_sources_present.py`. Each builder ran its test on the unedited script, where
it passed.
