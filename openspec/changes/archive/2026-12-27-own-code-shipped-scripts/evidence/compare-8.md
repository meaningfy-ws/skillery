# Comparison: stage 8

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 37e02ffb, which is `origin/develop`; the head is
8602aec9 with this commit on top. The base values were taken on 2026-12-26 before the first edit,
on 37e02ffb itself. No pull request was open when the stage started, so the script is not held
back (D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,991 collected: 6,902 passed, 59 skipped, 30 xfailed | 7,028 collected: 6,939 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 1 line, `M` for `rulebook/scripts/rules.py` | yes |
| Imports | | one changed line and four added `from e`, see below | yes |
| Help text | 16 calls, each exit 0 | 16 calls, each exit 0, the same bytes | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names nothing | yes |
| List and silencers | 24 keys under `skills/` | 24 keys: the key of `rules.py` goes from 9 codes to 1; the second command prints nothing | yes |
| What stays | | `rulebook/scripts/rules.py`, `TID251`: a single-file script has no module to read the environment through (D-5) | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head, so no test the base ran is
skipped and there is no new skip. The head has 37 tests more, all passing, all in
`tests/test_rules_present.py`. Both runs used their own `--basetemp`.

Imports: `from datetime import date, timedelta` becomes `from datetime import date, datetime,
timedelta`, the standard library, for the local date of `DTZ011`. The four other lines the command
prints are no imports: they are the raises that gained `from e` (`B904`).

Help text: `python skills/rulebook/scripts/rules.py --help`, and the same with each of the 15
subcommands its parser defines before `--help`: `load`, `check`, `lint`, `where`, `search`, `cite`,
`override`, `add`, `update`, `confirm`, `approve`, `retire`, `renumber`, `stats`, `reported`. The
base's 16 outputs and exit codes were written to files before the first edit; `diff -r` of the two
folders prints nothing.

What changed, by code (findings counted with the repository's settings, which also count compared
strings):

- `PLR2004`: 32 named constants in the file over 54 comparisons, values unchanged: 13 in the
  constants block, 7 above `_scalar` for the note format, 12 after `_OPERATOR` for `stats`.
- `B904`: `from e` at the four raises, in `cmd_add`, `cmd_renumber`, `_fetch` and `cmd_stats`. Each
  raises `Refused` or `EnvError` under `main`'s `try`, which prints one line, so no traceback text
  changes.
- `DTZ011`: `datetime.now().astimezone().date()` at three sites, the local date as before.
- `E731`: six lambdas bound to a name (`err`, `warn`, `with_checks`, `both`, `same`, `bump`) are a
  `def` of the same name in the same place.
- `N818`: `Usage` is `UsageError` and `Refused` is `RefusedError`, each with the old name as an
  alias and every raise site and `except` clause left (D-32). No path prints either name: the
  script holds no `type(x).__name__`, and `main` catches both.
- `C901`, `PLR0912`, `PLR0915`: eleven private functions extracted, each above the function it
  came from, statements in their order.

| Function | `C901`, `PLR0912`, `PLR0915` before | After | Extracted |
|---|---|---|---|
| `lint` | 34, 31, 54 | 3, 0, 11 | `_note_lint`, `_notes_lint`, `_links_lint`, `_cycles_lint`, `_weak_exception_lint`, `_activity_lint` |
| `_precedence_lint` | 15, 14, under | 7, 6, 12 | `_dead_lint` |
| `_commit` | 13, under, under | 10, 8, 28 | `_write_note` |
| `cmd_stats` | 27, 26, 67 | 10, 10, 33 | `_count_calls`, `_usage`, `_usage_flags` |
| `build_parser` | under, under, 58 | 2, 1, 38 | `_add_write_commands` |

The text moved unchanged but for two functions of `cmd_stats`: `_count_calls` counts into a local
and returns it, and `_usage_flags` fills a local list and returns it; the caller adds each to its
own. The findings of `lint` are still appended to one list through the same two functions, called
in the order the blocks stood.

Files a scaffold copies: none; `quality/setup-manifest.json` does not name `rules.py`, so
`CHANGELOG.md` gets no line.

## Coverage (D-3)

By the builder of 8.1 on the unedited script (37e02ffb), with the two test files that use it,
`tests/test_rulebook.py` and `tests/test_rules_first_routing.py` (D-37), and `patch = subprocess`
in coverage's settings file, as in stages 5 to 7 (D-27); 258 tests passed. `rules.py` is not one
of the five unattended scripts and coverage saw it, so no mutation run was made. The line numbers
are the base's. "The lines that change" are the findings of Ruff with the key lifted, the bodies of
the five functions of the table above and the class lines of the two exceptions.

| Task | File | Lines missed | Of which in lines the tasks change |
|---|---|---|---|
| 8.2, 8.3 | `rules.py` | 36 of 944: 141, 151, 153, 174, 179, 189, 563, 569-570, 605, 699-701, 709, 726, 734-736, 765, 778, 992-993, 1014, 1019, 1030, 1041, 1136, 1175-1176, 1222-1223, 1269-1270, 1316, 1402, 1411 | 7: 563, 569, 570, 992, 1316, 1402, 1411 |

All 7 run under the new file. Line 993, a `return 0` after the retry loop of `cmd_add`, cannot be
reached and does not change.

### Tests added

`tests/test_rules_present.py`: 15 test functions, 37 cases, all passing on the unedited script,
all through `main` in the test's process. The tester's file, `tests/test_rules_adversarial.py`,
came after the Tests row was taken (D-39); the full gates run it.

| Test | Pins | By |
|---|---|---|
| `test_lint_warns_about_a_beaten_rule` (3 cases) | 563, 569-570 of `_precedence_lint` | coverage |
| `test_an_id_taken_twice_while_writing_exits_4` | 991-992 (`PLR2004`, `B904`), exit 4 and its line | coverage |
| `test_stats_flags_a_rule_from_its_threshold_on` (5) | 1402, 1411, and the limits 5, 3 and 2 with one below each | coverage, reading |
| `test_stats_with_a_since_that_is_not_a_number_of_days_exits_2` | 1316, exit 2 and its line | coverage |
| `test_lint_of_the_fixture_vault_prints_these_lines_in_this_order` | the whole output and exit 1 of `lint` | reading |
| `test_stats_of_the_fixture_vault_prints_these_lines_in_this_order` | the whole output of `cmd_stats` | reading |
| five tests of `_commit` (`add`, a dry run, a write that adds a lint error, an update of `do`, a repository `add`) | the printed lines and their order, exit 4 | reading |
| `test_main_turns_an_exception_into_its_exit_code_and_line` (3) | `Usage`, `Refused` and `EnvError` give exits 2, 4 and 3 | reading |
| `test_the_parser_offers_the_subcommands_in_this_order`, `test_a_subcommand_parses_to_these_values` (15) | `build_parser`: order, defaults, destinations, function per subcommand | reading |
| `test_the_clock_defaults_to_the_local_date` | the default of `--today` (`DTZ011`) | reading |
