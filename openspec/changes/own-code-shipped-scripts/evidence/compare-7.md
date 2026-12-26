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

### Tests added

`tests/test_check_test_integrity_present.py`: 15 test functions, 82 cases, all passing on the
unedited script. Beside the tests named above, by reading: `test_the_first_line_that_differs` (297),
`test_only_a_present_decision_with_a_file_has_a_page` (345), the other cases of
`test_a_records_table_row_by_its_status` (362, 368, 404), of `test_a_mark_without_cases` (570, 572)
and of `test_the_tests_of_a_file` (586 to 654), and
`test_the_command_pairs_each_finding_with_its_own_lift` (880, 881, 888).
