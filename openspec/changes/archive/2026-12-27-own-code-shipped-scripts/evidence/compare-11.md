# Comparison: stage 11

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = c4dd3c8f, the tip of `develop`; the head is
93f7e71d with this commit on top. The base values were taken on 2026-12-27 after the stage's two
commits, in a scratch checkout of c4dd3c8f itself (`/tmp/ocss-11/base`, a detached worktree with
the head's `.venv` linked in, removed afterwards), not before the first edit: the commands are the
same and the commit is the base, so the values are the base's. The one open pull request is the
stage's own, #1137, so the script is not held back (D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 7,513 collected: 7,434 passed, 49 skipped, 30 xfailed | 7,528 collected: 7,455 passed, 43 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 1 line, `M` for `check-handover.py` | yes |
| Imports | | the `+++` line of `check-handover.py` and no import line | yes |
| Help text | 1 call, exit 2, 131 bytes on stdout, none on stderr | 1 call, exit 2, the same bytes | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names nothing | yes |
| List and silencers | 22 keys under `skills/` | 21 keys: the key of `check-handover.py` removed; the second command prints nothing | yes |
| What stays | | no row: the stage's file has no key left | yes |

Tests: the head has 15 tests more, all passing, all in `tests/test_check_handover_present.py`. The
43 distinct skip lines of the head are 43 of the base's 47, so there is no new skip. The base's four
other skip lines are six tests of `tests/test_docs_site.py`, skipped with `needs the docs toolchain
(make install)` because the scratch checkout holds no installed docs toolchain; the head ran and
passed them, so no test the base ran is skipped: 7,434 + 15 + 6 = 7,455. Both runs kept their
temporary folder on the root filesystem. The head run was taken after `make bundles` and
`make roadmap`, which changed no file.

Imports: no import line is added or removed; the script imports what it imported at the base.

Help text: `python skills/epic-delivery/scripts/check-handover.py --help`, the one call: the
parser of `--pr` defines no subcommand. An argument that starts with `--` goes to that parser,
which prints its help and ends with exit 2 (`exit_on_error=False`, `SystemExit` caught), at the
base and at the head alike. The outputs and exit codes of both were written to two folders;
`diff -r` prints nothing.

What changed, by code:

- `N818`: `NotFound` is `NotFoundError`, with `NotFound = NotFoundError` right under the class;
  the raise site in `_gh` and the `except` line in `_raw` keep the old name (D-32). No path prints
  the name (D-48 (3)).
- `PLR2004`: five named constants, values unchanged: `_UNTICKED = " "` above `_delivered`, and
  `_HTTP_404 = "HTTP 404"`, `_ADDED = "added"`, `_MERGE_PARENTS = 2` and `_MERGED = "MERGED"`
  beside `GH_TIMEOUT`, above their first uses in `_gh`, `fetch_pr_change`, `_last_commit_files`
  and `check_pr`.

Files a scaffold copies: none; `quality/setup-manifest.json` does not name the script, so
`CHANGELOG.md` gets no line.

## Coverage and mutation (D-3)

By the builder of 11.1 on the unedited script (1460769a), with `patch = subprocess` in coverage's
settings file (D-27). The line numbers are the base's; the script has 336 lines there, 14 more
than `baseline.md` counted, by commits of other work (RISK-3, among them f23c9388).

The lines that 11.2 changes are the lines of Ruff's six findings with the file's key lifted (D-43):
134 (`N818`, the class line of `NotFound`); 75, 166, 224, 243, 263 (`PLR2004`: `" "`, `"HTTP 404"`,
`"added"`, `2`, `"MERGED"`). `baseline.md` counted four findings on the older script. The raise
site of `NotFound` (166) and its `except` line (191) are left (D-32). No other file under `skills/`,
`tools/` or `tests/` names `NotFound` of this script but `tests/test_check_handover_pr.py:283`,
which the alias keeps true.

The test files that use the script, by reading, not by name; the two that `tasks.md` names:

| Test file | How it uses the script |
|---|---|
| `tests/test_handover.py` | imports it by path and starts it as a command |
| `tests/test_check_handover_pr.py` | imports it by path and starts it as a command, with the fake `gh` of `tests/gh_fake.py` on `PATH` |
| `tests/gh_fake.py` | the helper of the second; names the script in its docstring; no test file |

Coverage, the two files, 88 passed, 7 s:

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 11.1 | `check-handover.py` | 66 of 198 statements (67 %): 161, 192, 201-202, 217, 220, 227-228, 239-248, 257-286, 290-310, 315 | 243 and 263 |

Coverage does not see the script where the tests start it as a command (`check_pr`, `_main_pr`),
so the mutation run, due in every case for an unattended script, is the proof for 243 and 263 too.

Mutation, `fermut` 0.10.0, one run at a time, `.fermut/` removed after each. Of the six lines that
change, five hold a mutant: 75, 166, 224, 243, 263 (39 mutants, of which the type check skips
three). Line 134, the class line, holds none: `fermut` refuses the selector
`check-handover.py:134@` with `no mutant matches`, so it is not selected. Three runs; the third
since the second gave no result.

Run 1, the existing tests:
`.venv/bin/fermut run --no-cache --no-history --no-coverage --no-fail --baseline-timeout 2400
--max-time 1500 --timeout 600 --python .venv/bin/python
skills/epic-delivery/scripts/check-handover.py --tests tests/test_handover.py --pytest-arg
tests/test_check_handover_pr.py --mutant 'check-handover.py:<line>@'` for each of the five lines,
`--json /tmp/ocss-11.1/run1.json`.

Runs 2 and 3, the new file alone:
`... --max-time 1500 --timeout 600 --no-schemata [--jobs 4] ... --tests
tests/test_check_handover_present.py --mutant 'check-handover.py:<line>@'` for 166, 224 and 243:
every line with a survivor of run 1, whole, so the 23 mutants of those lines that run 1 killed are
taken again.

| Run | Test files | Mutants selected | Killed | Survived | Skipped | Time |
|---|---|---|---|---|---|---|
| 1 | the two | the five lines, 36 | 32 | 4 | 697 of 733: 694 not selected, 3 by the type check | 21 s, the baseline 6 s |
| 2 | `tests/test_check_handover_present.py` alone, `--no-schemata` | the three lines | no result | | | ended by the builder's `timeout 600`: after a green baseline of 0.3 s `fermut` started 17 of 29 mutants in 3 s and wrote no further line; no JSON written |
| 3 | the same, with `--jobs 4` | the three lines, 27 | 27 | 0 | 706 of 733: 704 not selected, 2 by the type check | 4 s |

Run 1 killed every mutant of 75 and 263, and all but four of the others. Each of its four survivors
is in a line that changes, and run 3 reads `killed` for each:

| Line, mutant | Killed by |
|---|---|
| 166, the error's `message` as `None` | `test_a_failed_gh_call_raises_its_stderr_as_the_message` (case exit 1, `Bad gateway (HTTP 502)`) |
| 224, `f"{base}/tasks.md"` as `""` | `test_a_pull_request_that_adds_tasks_or_design_is_no_stage` (case `tasks.md` added) |
| 224, `f"{base}/design.md"` as `""` | the same test (case `design.md` added) |
| 243, `<` as `!=` | `test_the_last_commit_is_the_last_one_with_fewer_than_two_parents` (case a commit of three parents after the note) |

The three mutants the type check skips in run 1 (75, the returned value as `None`; 224, the
argument of `any` as `None`; 243, the argument of `len` as `None`) cannot be run; each of those
lines has other mutants killed.

### Tests added

All 15 pass on the unedited script (1460769a); the file passes Ruff with no key and no `noqa`.
No test starts `gh` or reads the network: `subprocess.run` of the script, or its `_gh`, is replaced
by a canned answer.

| File | Tests | Pins | By |
|---|---|---|---|
| `tests/test_check_handover_present.py` | 15 (6 functions) | line 166: a failed `gh` call raises its stripped stderr as the message, `gh exited <n>` when stderr is blank, as `NotFound` exactly when the message holds `HTTP 404`; line 134: `NotFound` is an `OSError`, `_raw` alone turns it into `None` and raises any other failure as a plain `OSError`, `pr_view` lets it through, and `main` ends a pull request that does not exist with exit 2 and the one line `cannot read PR #540: <message>` on stderr, the class's name not printed; line 224: a pull request that adds `tasks.md` or `design.md` is no stage and its note is not read, one that only modifies them is; line 243: the last commit is the head when it has one parent, else the last commit of the pull request with fewer than two parents (none, one; two and three are merges), else the head | mutation (3 functions kill the 4), reading (the rest: line 134, which holds no mutant) |

Not pinned, on purpose: the `__name__` of the class, which is `NotFound` today and which D-5's
fix for `N818` changes; no path of the script prints it, since `_raw` catches the exception and
`_main_pr` catches every other `OSError` and prints its text.
