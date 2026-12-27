# Comparison: stage 12

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = f56896ee, the tip of `develop` (the merge of
stage 11); the branch starts at 3daf8833, the merge of that tip into it, whose tree differs from
the base's in `handover.md` alone. The head is 35db8281 with this commit on top. The base values
were taken on 2026-12-27 on 3daf8833, before the first edit. No pull request was open when the
stage started, so the script is not held back (D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 7,528 collected: 7,439 passed, 59 skipped, 30 xfailed | 7,552 collected: 7,463 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 1 line, `M` for `lead-automation.py` | yes |
| Imports | | the `+++` line of `lead-automation.py` and no import line | yes |
| Help text | 1 call, exit 0, 1,663 bytes on stdout, none on stderr | 1 call, exit 0, the same bytes | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names nothing of its own: the one line it printed is the roadmap page, which `make roadmap`, run in the same step, renewed for the ticks of `tasks.md` | yes |
| List and silencers | 21 keys under `skills/` | 21 keys: one with fewer codes, two to one; the second command prints nothing | yes |
| What stays | | one row, under "What stays" below | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head, so no test the base ran is
skipped and there is no new skip. The head has 24 tests more, all passing, all in
`tests/test_lead_automation_present.py`. The head run was taken after `make bundles` and
`make roadmap`.

Imports: no import line is added or removed; the script imports what it imported at the base.

Help text: `python skills/epic-delivery/scripts/lead-automation.py --help`, the one call: the
parser defines no subcommand. The base's output and exit code were written to a folder before the
first edit; `diff -r` of the two folders prints nothing.

Files a scaffold copies: none; `quality/setup-manifest.json` does not name the script, so
`CHANGELOG.md` gets no line.

## Coverage and mutation (D-3)

By the builder of 12.1 on the unedited script (3daf8833), which has 195 lines. The repository has no
coverage settings file, so `patch = subprocess` (D-27) was given in a scratch file outside the
checkout, `--cov-config=/tmp/ocss-12.1/coveragerc`; no settings file changed.

The lines that 12.2 changes are the lines of Ruff's four `PLR2004` findings with the file's key
lifted (D-43): 69 (`os.name == "nt"`), 180 (`args.form == "cron"`), 188
(`flag != "--harness-cmd"`), 190 (`args.form == "cron"`). The same command names a fifth finding,
`TID251` at line 130 (`os.environ.get('PATH', '')`), which stays and is not changed (D-5).

The test files that use the script, by reading, not by name; the two that `tasks.md` names:

| Test file | How it uses the script |
|---|---|
| `tests/test_lead_automation.py` | starts it as a command (`sys.executable` and the script's path) and runs the printed shell text with `sh`; one test reads its source for the absence of `subprocess` and `os.system`; it never imports it |
| `tests/test_lead_without_orca_page.py` | reads its source as text in one test (each flag of the page's command is in the source); it neither starts nor imports it |

Neither holds a loader; the new file loads the script by path with `importlib.util`, the pattern of
`tests/test_check_handover_present.py`.

Coverage, the two files, 32 passed and 1 skipped (Windows only), 3 s:

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 12.1 | `lead-automation.py` | 0 of 69 statements (100 %) with `patch = subprocess`; without it all 69 (0 %, lines 20-195), since every test starts the script as a command | none |

Line 69 counts as run although its Windows branch never is on Linux: the two branches are one
statement. The mutation run, due in every case for an unattended script, is the proof for it.

Mutation, `fermut` 0.10.0, one run at a time, `.fermut/` removed after each. Each of the four lines
holds a mutant: 33 in all (69: 14; 180: 4; 188: 9; 190: 6), of which the type check skips two. Two
runs. `fermut`'s log reads `mutations generated count=702`; its report holds 374 outcomes.

Run 1, the existing tests:
`timeout 1700 .venv/bin/fermut run --no-cache --no-history --no-coverage --no-fail
--baseline-timeout 2400 --max-time 1500 --timeout 600 --python .venv/bin/python
skills/epic-delivery/scripts/lead-automation.py --tests tests/test_lead_automation.py --pytest-arg
tests/test_lead_without_orca_page.py --mutant 'lead-automation.py:<line>@'` for each of the four
lines, `--json /tmp/ocss-12.1/run1.json`.

Run 2, the new file alone:
`timeout 600 ... --timeout 600 --no-schemata --jobs 4 ... --tests
tests/test_lead_automation_present.py --mutant 'lead-automation.py:<line>@'` for the same four
lines, whole, so the 20 mutants that run 1 killed are taken again, `--json
/tmp/ocss-12.1/run2.json`.

| Run | Test files | Mutants selected | Killed | Survived | Skipped | Time |
|---|---|---|---|---|---|---|
| 1 | the two | the four lines, 31 | 20 | 11 | 343 of 374: 341 not selected, 2 by the type check | 8 s, the baseline 1.6 s |
| 2 | `tests/test_lead_automation_present.py` alone, `--no-schemata --jobs 4` | the four lines, 31 | 31 | 0 | 343 of 374: 341 not selected, 2 by the type check | 5 s, the baseline 0.3 s |

Run 1 killed every mutant of 180, 188 and 190, and three of 69 (the whole value as `None`,
`"p=python3"` as `""` and as `"XXp=python3XX"`). Its eleven survivors are all in line 69, the
Windows branch that no test reaches on Linux, and run 2 reads `killed` for each:

| Line, mutant | Killed by |
|---|---|
| 69, `==` as `!=` | `test_on_windows_the_fallback_is_a_braced_group_that_looks_in_scripts`, `test_on_windows_the_whole_precheck_text_of_a_plain_path`, `test_anywhere_else_the_fallback_is_python3` |
| 69, `"nt"` as `""` | the same three (case `os.name` as `""` of the third) |
| 69, `"nt"` as `"XXntXX"` | the two Windows tests |
| 69, `"{ "` as `""` | the two Windows tests |
| 69, `"{ "` as `"XX{ XX"` | the two Windows tests |
| 69, `"; }"` as `""` | the two Windows tests |
| 69, `"; }"` as `"XX; }XX"` | the two Windows tests |
| 69, the first `+` as `-` | the two Windows tests (a `TypeError`) |
| 69, the second `+` as `-` | the two Windows tests (a `TypeError`) |
| 69, `repo=quoted` dropped | the two Windows tests (a `KeyError`) |
| 69, `quoted` as `None` | the two Windows tests |

The two mutants the type check skips in both runs (188, the argument of `Path` as `None`; 190, the
argument of `sys.stdout.write` as `None`) cannot be run; each of those lines has other mutants
killed.

### Tests added

All 24 pass on the unedited script (3daf8833), none skipped on Linux; the file passes Ruff with no
key and no `noqa`. The script is loaded by path and called in this process (`precheck`, `main`);
it starts no command and no test starts one. `os.name` of the script's `os` and the `PATH` variable
are set for the time of each call.

| File | Tests | Pins | By |
|---|---|---|---|
| `tests/test_lead_automation_present.py` | 24 (8 functions) | line 69: where `os.name` is exactly `nt` the fallback is the braced group `{ p=<repo>/.venv/Scripts/python.exe; [ -x "$p" ] \|\| p=python3; "$p" -c "" >/dev/null 2>&1 \|\| p=python; }`, the repo quoted for the shell, and the whole `sh -c '...'` text of a plain path byte for byte; for any other name (`posix`, `java`, `NT`, empty) it is `p=python3`, the whole text pinned too; lines 180 and 190: the cron form prints the whole start script for one fixed set of arguments, byte for byte (a `PATH` with a space quoted, a `%` in the saved path written `\%` in the cron line only), and returns 0; the default form and `--form orca` print the two `orca automations create` blocks, the same bytes whatever the cron flags hold (empty or relative), and return 0; lines 180 to 188: the cron form ends with exit 2, nothing on stdout and the one line `lead-automation: --form cron needs <flag>` for the first flag that is absent or empty, in the order `--harness-cmd`, `--scripts-dir`, `--save-as`, or `lead-automation: <flag> must be an absolute path` for the first relative path, a relative `--scripts-dir` being refused before `--save-as` is looked at; line 188: `--harness-cmd` is never checked as a path (a relative path, a leading `NAME=value`, a single space) and is printed as given before the quoted prompt | mutation (3 functions kill the 11), reading (the rest) |

Not pinned, on purpose: the text of the two `orca automations create` blocks beyond their count,
which `tests/test_lead_automation.py` pins as argv and which 12.2 does not change; line 130 with
`PATH` unset, since `TID251` stays; the check of `--repo-path` at line 179, which the existing
tests hold.

## What changed, by code

By the builder of 12.2. The line numbers are the head's: the three constants add three lines, so
the base's 69, 130, 180, 188 and 190 are 72, 133, 183, 191 and 193.

- `PLR2004`: three named constants, values unchanged, on lines 48 to 50, right under
  `_WINDOWS_FALLBACK` and above their first uses: `_NT = "nt"`, compared with `os.name` in
  `precheck`; `_CRON = "cron"`, one constant for both comparisons with `args.form` in `main`;
  `_HARNESS_CMD = "--harness-cmd"`, compared with `flag` in `main`. The same strings where they
  are not compared (`choices=("orca", "cron")`, the flag tuple, `add_argument`, the help text and
  the error text) stay literal.

## What stays

| File | Code | Why it stays |
|---|---|---|
| `skills/epic-delivery/scripts/lead-automation.py` | `TID251` | D-5: line 133, `os.environ.get('PATH', '')`, is an environment read, and a single-file script has no module to read the environment through |

## The comparison with the installed release (D-9, task 12.3)

By the lead, after `make bundles`. `OLD` is the plugin cache
`$HOME/.claude/plugins/cache/meaningfy-skillery`, whose newest building and core folders are both
`5.4.0`; `NEW` is `/tmp/ocss-12/scripts`, holding `meaningfy-building/0` and `meaningfy-core/0` as
links to the checkout's `bundles/meaningfy-building` and `bundles/meaningfy-core`. D-9's second
command, for each folder `F` with `b` its newest building folder:

`.venv/bin/python <b>/skills/epic-delivery/scripts/lead-automation.py --repo-path <checkout>
--form cron --harness-cmd true --scripts-dir <F> --save-as /tmp/ocss-12/lead.sh`

| Run | Script | Exit | Printed | stderr |
|---|---|---|---|---|
| `OLD` | the release 5.4.0 | 0 | 1,843 bytes | none |
| `NEW`, before the first edit (3daf8833) | the checkout's | 0 | 1,783 bytes | none |
| `NEW`, at the head (35db8281) | the checkout's | 0 | 1,783 bytes, the same bytes as before the edit (`cmp`) | none |

The two printed scripts differ in one line, the `sh -c '...'` line of the precheck, and there only
in the folder `F`, which it names twice (60 bytes); with each folder written as `F` the two are the
same bytes (`cmp`). Nothing was written: the command only prints, and `/tmp/ocss-12/lead.sh` does
not exist afterwards. Nothing was installed in cron or in Orca. The release's source of the script
differs from the base's in line layout only (`diff` of the two files), so no behaviour change of
other work stands between the release and the base.
