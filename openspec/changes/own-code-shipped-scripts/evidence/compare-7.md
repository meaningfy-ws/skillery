# Comparison: stage 7

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = b9ec2375, which is `origin/develop`; the head is
834db80f with this commit on top. The base values were taken on 2026-12-26 before the first edit,
on b9ec2375 itself. No pull request was open when the stage started, so the script is not held
back (D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,767 collected: 6,678 passed, 59 skipped, 30 xfailed | 6,849 collected: 6,760 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 1 line, `M` for `check_test_integrity.py` | yes |
| Imports | | none changed: the command prints the `+++` line only | yes |
| Help text | | the script builds no argument parser; six calls compared, see below | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names `quality/setup-manifest.json` only | yes |
| List and silencers | 25 keys under `skills/` | 24 keys: 1 removed; the second command prints nothing | yes |
| What stays | | nothing: the key of the stage's one file is gone | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head, so no test the base ran is
skipped and there is no new skip. The head has 82 tests more, all passing, all in
`tests/test_check_test_integrity_present.py`. Both runs used their own `--basetemp`; the head run
was taken after `make bundles` and `make roadmap`. The tester's file,
`tests/test_check_test_integrity_adversarial.py`, came after this row was taken and adds 142
passing tests more (D-36); the full gates run them.

The command line: the guard reads `sys.argv` itself (INV-3, covered by its tests under INV-1). The
lead also ran the head's script and the base's, from the same folder, with six argument lists: none,
`--help`, `--settings`, `--settings origin/develop`, `origin/develop` and `nosuchref`. Each pair
gives the same exit code (1, 2, 0, 0, 1, 2) and the same bytes.

What changed, by code:

- `PLR2004`: 19 named constants in the file, in its constants block above every use, over 29
  comparisons, values unchanged (`PRESENT` at 8 sites, `ARCHIVE_FOLDER`, `PARAMETRIZE` and
  `SETTINGS_FLAG` at 2 each, 15 at one). This repository's settings also count compared strings.
- `B905`: `strict=False` at the four `zip` calls (`makefile_findings`, `first_difference`, `table`,
  `main`).
- `N818`: `Unreadable` is `UnreadableError`, with the old name as an alias and every raise site
  left (D-32). No path prints the name: the script holds no `type(x).__name__`, every raise is
  reached inside `main`'s `try`, which prints the message only, and `check_fit.py`, which imports
  `Unreadable`, catches it in its own `try`.
- `C901`: `tests_of` hands the loop that counts bindings, text unchanged, to `_bindings` right
  above it, called where the loop stood; no early return was added. `tests_of` goes from 14 to 9.

Files a scaffold copies: the one file, as `scripts/quality/check_test_integrity.py` in
`quality/setup-manifest.json`. The `CHANGELOG.md` line names it.

## Coverage and mutation runs (D-3)

All runs were made by the builder of 7.1 on the unedited script (`b9ec2375`), with
`tests/test_check_test_integrity.py` alone (D-33). The line numbers are the base's. "The lines that
change" are the 35 findings of Ruff with the key lifted, the body of `tests_of` (586 to 654) and the
class line of `Unreadable` (754).

### Coverage

Coverage with `patch = subprocess` in its settings file, as in stages 5 and 6 (D-27); 398 tests
passed in 48 s.

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 7.2, 7.3 | `check_test_integrity.py` | 7 of 505: 559, 761-762, 764, 806, 864-865 | 0 |

Line 806 is the `continue` under line 805, which changes: the tests run line 805 and it is never
true. Its two mutants survived run 2 and got a test (below).

### Mutation runs

Three runs of `fermut` 0.10.0, one at a time, `.fermut/` removed after each. `$TMPDIR` was not set
in the builder's shell; it was `/tmp/ocss-7.1` for these runs.

| Run | Selection | Killed | Survived | Skipped | Errored | Wall time |
|---|---|---|---|---|---|---|
| 1 | every mutant | 242 | 8 | 1,885: 1,818 time-budget, 67 `ty` | 140 | 28 min 55 s |
| 2 | the lines that change with a mutant run 1 left undecided | 163 | 23 | 2,089: 1,866 unselected, 200 time-budget, 23 `ty` | 0 | 29 min 05 s |
| 3 | the survivors, with the new test file added | 55 | 4 | 2,216 unselected | 0 | 3 min 47 s |

Run 1, the command of D-33:

    .venv/bin/fermut run --no-cache --no-history --no-coverage --no-fail --baseline-timeout 2400 --max-time 1500 --python .venv/bin/python skills/project-setup/assets/templates/quality/check_test_integrity.py --tests tests/test_check_test_integrity.py --json $TMPDIR/check_test_integrity.py.json

`2275 mutants — killed: 242, survived: 8, timeout: 0, skipped: 1885 (time-budget 1818, ty 67), equivalent: 0, errored: 140 | score: 96.8%`

The 140 errors all read `too slow to decide: <n> tests began in 168 s under load; raise --timeout
or lower --jobs`: 20 workers on a machine with a load average near 30. Of the 8 survivors, 2 are in
lines that change (369 and 850); the 6 others (lines 72, 420, 814 twice, 818 twice) are left. In
the lines that change, run 1 killed 26, and left 354 not started and 31 errored.

Run 2, the same command with `--jobs 10 --timeout-factor 6` added (run 1's own advice), the report
at `$TMPDIR/run2.json`, and 69 selectors, one per line that changes with a mutant not started or
errored in run 1, each `--mutant 'check_test_integrity.py:<line>@'`. The mutant id holds a byte
offset, not a line; the printed row holds `<path>:<line>@<offset>`, which `--mutant` also matches.

`2275 mutants — killed: 163, survived: 23, timeout: 0, skipped: 2089 (unselected 1866, time-budget 200, ty 23), equivalent: 0, errored: 0 | score: 87.6%`

200 mutants in the lines that change were still not started, so the runs for them stopped there
(D-33), and their lines got a test by reading: 89, 287, 297, 345, 362, 368, 404, 570, 572, 850, 880,
881, 888, and 35 lines of `tests_of` between 589 and 654 (144 of the 200).

Run 3, run 2's command with `--pytest-arg tests/test_check_test_integrity_present.py` added, the
report at `$TMPDIR/run3.json`, and 17 selectors, one per place of a survivor,
`--mutant 'check_test_integrity.py:<line>@<offset>'`. A selector takes every mutant at its place,
so 59 ran: the 25 survivors and 34 others.

`2275 mutants — killed: 55, survived: 4, timeout: 0, skipped: 2216 (unselected 2216), equivalent: 0, errored: 0 | score: 93.2%`

### The survivors in the lines that change

25 survivors, 2 of run 1 and 23 of run 2: 22 are killed in run 3, 3 are equivalent. The tests are in
`tests/test_check_test_integrity_present.py`; a name in brackets is the case of a parametrised test.

| Line | Mutant | How it ended |
|---|---|---|
| 87 | `held and (itself or …)` → `(itself or …)` | killed by `test_a_makefile_variable_by_its_assignment_sign` [first-is-added] |
| 89 | `… != "?" or not held` → `… != "?"` | killed by the same test [first-is-conditional] |
| 284 | `>` → `>=` | killed by `test_a_spec_of_an_open_change_by_its_path` |
| 284 | `>` → `!=` | killed by the same test |
| 284 | `4` → `5` | killed by the same test |
| 284 | `4` → `3` | killed by the same test |
| 284 | `4` → `0` | killed by the same test |
| 284 | `4` → `-4` | killed by the same test |
| 287 | `parts[2]` → `parts[3]` | killed by the same test |
| 369 | `status == "planned" and realised_by in archived` → `realised_by in archived` | killed by `test_a_records_table_row_by_its_status` [draft-of-an-archived-change-realised] |
| 404 | `status == "draft" and not read_on` → `not read_on` | killed by the same test [planned-emptied-reading] |
| 456 | `"tests" in … and re.fullmatch(…)` → `"tests" in …` | killed by `test_a_helper_in_the_tests_folder_is_read_for_contracts` |
| 456 | the same → `re.fullmatch(…)` | killed by `test_a_test_named_file_outside_a_tests_folder_is_no_test_file` |
| 456 | `parts[:-1]` → `parts[:]` | equivalent: the last part is the file name, which the same condition requires to match `test_*.py` or `*_test.py`, so it is never `tests` |
| 466 | `"skipif" in text and "which(" in text` → `"which(" in text` | killed by `test_a_skip_that_names_which_is_no_exempt_skipif` |
| 466 | `"skipif"` → `""` | killed by the same test |
| 570 | `isinstance(mark, ast.Call) and getattr(…) == "parametrize"` → `isinstance(mark, ast.Call)` | killed by `test_a_mark_without_cases` [other-mark] |
| 570 | `getattr(mark.func, "attr", "")` → `getattr(mark.func, "attr", None)` | equivalent: the value is only compared with `"parametrize"`, and neither default equals it |
| 645 | `startswith("Test")` → `startswith("")` | killed by `test_a_class_not_named_as_a_test_class_holds_no_test` and `test_the_tests_of_a_file` [plain] |
| 805 | `"archive"` → `""` | killed by `test_a_design_directly_in_the_archive_folder_lifts_nothing` |
| 805 | `"archive"` → `"XXarchiveXX"` | killed by the same test |
| 850 | `len(parts) > 3 and parts[:2] == (…)` → `parts[:2] == (…)` | killed by `test_settings_a_changed_file_named_as_the_changes_folder_is_read` |
| 850 | `>` → `!=` | killed by the same test |
| 850 | `>` → `>=` | equivalent: it differs only for a changed path of three parts, `openspec/changes/<name>`, where `<name>` is a file; a file is no change folder, so no `design.md` or decisions log is read for that name |
| 850 | `parts[:2]` → `parts[:-2]` | killed by `test_settings_a_file_deep_in_an_open_change_makes_its_lines_lift` |

The fourth survivor of run 3, line 570 `""` → `"fermut"`, was not started in run 2; it is
equivalent for the reason of the line 570 row above.

### Run 4, after the split (task 7.3)

By the lead on 834db80f, the head's script with both test files, since the builder's one run
stopped before any mutant (`fermut` refuses a run when one selector matches nothing, and its list
held the `def` line). Run 2's command with `--pytest-arg tests/test_check_test_integrity_present.py`
and 37 selectors, one per line of `_bindings` and `tests_of` that `fermut list` gives a mutant
(lines 609 to 677 of the head), in 10 min 38 s:

`2290 mutants — killed: 136, survived: 19, timeout: 0, skipped: 2135 (unselected 2106, ty 29), equivalent: 0, errored: 0  | score: 87.7%`

All 155 mutants of the two functions were decided, so the 144 that run 2 never started are now
run. The three lines the split adds (the `def` line, `return bindings`, and the call
`bindings = _bindings(tree)`) have no surviving mutant. The 19 survivors are in lines whose
text the stage does not change, 11 in the loop that moved to `_bindings` and 8 in lines of
`tests_of` that did not move; D-3 leaves a mutant in a line that does not change (D-35):

| Line (head) | Survivors |
|---|---|
| 614 | `+=` → `-=`; `None` → `""`; `2` → `3`, `1`, `-2` |
| 615 | `""` → `None`, `"fermut"` |
| 616 | `None` → `""`; `2` → `3`, `1`, `-2` |
| 642 | `None` → `""` |
| 646 | `values` → `None` |
| 651 | `""` → `None`, `"fermut"` |
| 652 | `continue` → `break` |
| 657 | `1` → `-1` |
| 673 | `values` → `None` |
| 676 | `False` → `None` |

### Tests added

`tests/test_check_test_integrity_present.py`: 15 test functions, 82 cases, all passing on the
unedited script. Beside the tests named above, by reading: `test_the_first_line_that_differs` (297),
`test_only_a_present_decision_with_a_file_has_a_page` (345), the other cases of
`test_a_records_table_row_by_its_status` (362, 368, 404), of `test_a_mark_without_cases` (570, 572)
and of `test_the_tests_of_a_file` (586 to 654), and
`test_the_command_pairs_each_finding_with_its_own_lift` (880, 881, 888).
