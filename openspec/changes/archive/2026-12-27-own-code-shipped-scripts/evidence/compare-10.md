# Comparison: stage 10

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 8f84c342; the head is 27b0529d with this commit
on top. The base values were taken on 2026-12-26 before the first edit, on 8f84c342 itself. No pull
request was open when the stage started, so the script is not held back (D-7). `develop` moved
during the stage by one commit of other work (f23c9388, the hand-over check and the merge-ready
script); it is not merged into the branch, so the base stays.

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 7,208 collected: 7,119 passed, 59 skipped, 30 xfailed | 7,244 collected: 7,155 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 1 line, `M` for `worktree_claim.py` | yes |
| Imports | | see below | yes |
| Help text | 4 calls, each exit 0 | 4 calls, each exit 0, the same bytes | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names nothing | yes |
| List and silencers | 22 keys under `skills/` | 22 keys: one with fewer codes, six to two; the second command prints nothing | yes |
| What stays | | two rows, below | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head, so no test the base ran is
skipped and there is no new skip. The head has 36 tests more, all passing, all in
`tests/test_worktree_claim_present.py`. Both runs kept their temporary folder on the root
filesystem. The head run was taken after `make bundles` and before `make roadmap`: two tests of the
roadmap page failed on the page made stale by the ticks of `tasks.md`, and pass after
`make roadmap`; they are counted as passed.

Imports: `from typing import Callable, Optional` becomes `from collections.abc import Callable`, the
standard library (`UP035`, `UP045`); `typing` is no longer imported. The line that raises the lock
error gains `from error`, which the command also prints; it is no import.

Help text: `python skills/meaningfy-git-workflow/scripts/worktree_claim.py --help` and the same
with `take`, `release` and `show`, the three subcommands its parser defines. The base's outputs and
exit codes were written to files before the first edit; `diff -r` of the two folders prints
nothing.

What stays:

| File | Code | Reason (D-5) |
|---|---|---|
| `meaningfy-git-workflow/scripts/worktree_claim.py` | `PLR0913` | `decide` takes nine arguments and the tests call it, in `tests/test_worktree_claim.py` and `tests/test_branch_tools_adversarial.py`: its signature is kept |
| `meaningfy-git-workflow/scripts/worktree_claim.py` | `TID251` | the three environment reads on two lines: a single-file script has no module to read the environment through |

What changed, by code:

- `PLR2004`: five named constants, values unchanged, each above its first use: `_NT = "nt"`
  (the line that sets `WINDOWS`), `_ZOMBIE = "Z"` (`pid_alive`), `_CLAUDE = "claude"` (two sites of
  `_is_claude`), `_TAKE = "take"` and `_RELEASE = "release"` (`main`). `_NT` stands after the
  import block and right above `WINDOWS`; the conditional imports keep their order and condition.
  The parser's own names of its subcommands are untouched.
- `UP035`, `UP045`: `Callable` from `collections.abc`, `Optional[X]` as `X | None` on 23 places,
  among them four annotations of `decide`, whose parameters, defaults and body are the same. The
  script states no lowest Python, so 3.10 holds (A-4), by reading: the gates run on Python 3.14,
  which does not evaluate annotations when a function is defined; the reviewer loaded the head's
  script under Python 3.11.15, which evaluates them as 3.10 does, and `Claim` builds; no file under `skills/` or `tests/` takes
  `Optional` or `Callable` through this module.
- `B904`: the lock error in `locked` is raised `from error`. `locked` is called only by `take` and
  `release`; `main` catches `ClaimError` and prints its text, and `census.py`, `closeout.py` and
  `lead-precheck.py` call no function that takes the lock, so the exception leaves no script
  uncaught and no traceback text changes.

Files a scaffold copies: none; `quality/setup-manifest.json` does not name the script, so
`CHANGELOG.md` gets no line.

## The comparison with the installed release (D-9, task 10.3)

By the lead on 27b0529d, after `make bundles`. `OLD` is the plugin cache, whose newest building and
core folders are both `5.4.0`; `NEW` is `/tmp/ocss-10/scripts`, holding `meaningfy-building/0` and
`meaningfy-core/0` as links to the checkout's `bundles/meaningfy-building` and
`bundles/meaningfy-core`. The claim script under `NEW` is byte for byte the head's. D-9's first
command, for each folder, with `--repo` this worktree:

    .venv/bin/python -I <b>/skills/epic-delivery/scripts/lead-precheck.py --repo <checkout> --claim-script <c>/skills/meaningfy-git-workflow/scripts/worktree_claim.py --peek

| Folder | Exit code | Printed line | Stderr |
|---|---|---|---|
| `OLD` | 1 | none | `own-code-shipped-scripts live: claim, delivering` |
| `NEW` | 1 | none | `own-code-shipped-scripts live: claim, delivering` |

The two results are equal. The base is not red: the precheck went on to read the items and held
this change back because its worktree's claim is live, the claim the roadmap lead's session holds
for this stage while the stage's workers run; the process that took it (pid 1466923) no longer
runs. So the comparison ran the reading of a claim whose
holder has handed off, the case of issue 741, and both scripts read it as live. Nothing was
claimed, merged, released or installed. The installed `5.4.0` is older than `develop` in both
scripts (the claim script and the precheck differ from the base's bytes by commits of other work);
no difference in the result comes of it.

## Coverage and mutation (D-3)

By the builder of 10.1 on the unedited script (b240f709), with `patch = subprocess` in coverage's
settings file (D-27). The line numbers are the base's.

The lines that 10.2 changes are the lines of Ruff's 35 findings with the file's key lifted (D-43):
30 (`UP035`); 32, 123, 137, 143, 552, 554 (`PLR2004`); 23 annotation places on 21 lines
(`UP045`); 437 (`B904`); 300 (`PLR0913`, on `decide`); 206 and 231 (`TID251`, which stay and do
not change). `decide` is called by `tests/test_worktree_claim.py:444` and
`tests/test_branch_tools_adversarial.py:539`, beside `take` in the script itself: by D-5
`PLR0913` stays, and the body of `decide` is not among the lines that change.

The test files that use the script, by reading, not by name; seven of the eight that name it:

| Test file | How it uses the script |
|---|---|
| `tests/test_worktree_claim.py` | imports it and starts it as a command |
| `tests/test_branch_tools_adversarial.py` | imports it and starts it as a command |
| `tests/test_branch_census.py` | builds `Claim`; `census.py` calls its `read_claim`, `is_live`, `agent_at_work`, `pid_alive` |
| `tests/test_branch_closeout.py` | builds `Claim`, calls `is_live` through `closeout.py`, starts `take` as a command |
| `tests/test_branch_closeout_adversarial.py` | builds `Claim`; `closeout.py` calls its `is_live` |
| `tests/test_closeout_stage9_adversarial.py` | builds `Claim`; its `is_live` and `pid_started` run under `closeout.py` and `census.py` |
| `tests/test_lead_precheck.py` | starts `take` and `release` as commands; the precheck loads the script |
| `tests/test_lead_automation.py` | names its path in asserted text only: not a test file of the script |

Coverage, the seven files, 339 passed, 6 skipped, 22 expected failures, 151 s:

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 10.1 | `worktree_claim.py` | 70 of 329 statements (79 %): 34-36, 70-78, 83-98, 109-112, 133, 157, 163-200, 210, 214, 219, 221, 275-276, 358, 413-414, 421-422, 459-463, 528 | none |

Mutation, `fermut` 0.10.0, one run at a time, `.fermut/` removed after each. Of the lines that
change, ten hold a mutant: 32, 57, 59, 123, 137, 143, 310, 437, 552, 554 (30 mutants), and 206 and
231, which do not change and were not selected. The other annotation lines, 30 and 300 hold none.
Four runs; the fourth by the lead's answer, since two gave no result.

Runs 1 and 2, the existing tests:
`.venv/bin/fermut run --no-cache --no-history --no-coverage --no-fail --baseline-timeout 2400
--max-time 1500 [--timeout 600] --python .venv/bin/python
skills/meaningfy-git-workflow/scripts/worktree_claim.py --tests tests/test_worktree_claim.py
--pytest-arg tests/test_branch_census.py --pytest-arg tests/test_branch_closeout.py --pytest-arg
tests/test_branch_closeout_adversarial.py --pytest-arg tests/test_branch_tools_adversarial.py
--pytest-arg tests/test_closeout_stage9_adversarial.py --pytest-arg tests/test_lead_precheck.py
--mutant 'worktree_claim.py:<line>@'` for each of the ten lines, `--json /tmp/ocss-10.1/run<n>.json`.

Runs 3 and 4, the new file alone:
`... --max-time 1500 --timeout 600 [--no-schemata] ... --tests tests/test_worktree_claim_present.py
--mutant 'worktree_claim.py:<line>@'` for 32, 59, 123, 137, 143, 310, 437: every line with a
survivor of run 2, whole, so the four mutants of 123 and 137 that run 2 killed are taken again.

| Run | Test files | Mutants selected | Killed | Survived | Skipped | Time |
|---|---|---|---|---|---|---|
| 1 | the seven, without `--timeout` | the ten lines | no result | | | stopped by the harness at its limit of 50 minutes, past `--max-time`; no JSON written; its log was lost when the scratch folder was emptied at midnight, so the cause is not shown |
| 2 | the seven, with `--timeout 600` | the ten lines, 30 | 12 | 18 | 1100 of 1130: 1094 not selected, 6 by the type check | 176 s, the baseline 64 s |
| 3 | `tests/test_worktree_claim_present.py` alone | the seven lines | no result | | | stopped by the builder after 10 minutes: after a green baseline of 0.5 s `fermut` waited in its schemata mode with no child process |
| 4 | the same, with `--no-schemata` | the seven lines, 22 | 21 | 1 | 1108 of 1130: 1102 not selected, 6 by the type check | 4 s |

Run 2 killed the mutants of 57, 552 and 554, the `!=` of 123 and three of 137. Each of its 18
survivors is in a line that changes, and run 4 reads `killed` for each:

| Line, mutant | Killed by |
|---|---|
| 32, `os.name == "nt"` as `None`; `"nt"` as `""` and as `"XXntXX"` | `test_the_script_loads_its_windows_modules_exactly_when_the_os_name_is_nt` |
| 59, the default of `session` as `""` | `test_a_claim_made_without_task_start_and_session_holds_none_for_each` |
| 123, `"Z"` as `""` and as `"XXZXX"` | `test_a_running_pid_is_alive_unless_its_state_is_exactly_z` (case `Z`) |
| 137, `not` inserted; `==` as `!=`; `or` as `and`; `"claude"` as `""` and as `"XXclaudeXX"` | `test_a_process_is_claude_by_its_name_or_by_its_commands_file_name` (case `claude`, `/usr/bin/node`) |
| 143, `==` as `!=`; `"claude"` as `""` and as `"XXclaudeXX"` | the same test (case `node`, `/home/u/.local/bin/claude`) |
| 310, the default of `caller_session` as `""` | `test_the_decision_takes_no_start_and_no_session_unless_given` |
| 437, the message as `None`, as `""` and as `"XX…XX"` | `test_a_held_lock_is_refused_at_the_deadline_with_one_line` |

The one survivor of run 4, line 137 `""` as `"fermut"`, is equivalent: `(name or "fermut") ==
"claude"` and `(name or "") == "claude"` give the same answer for every name. Run 2 reads it
`killed`, by `tests/test_branch_closeout.py::test_a_clean_close_removes_the_worktree_and_both_branches`,
as it reads the two `"Name"` mutants of the same line: that test asks the real `agent_at_work`
(the oddity of `compare-9.md`), so its answer under twenty parallel workers is not the script's
alone. The two `"Name"` mutants are killed in run 4 by the new file.

### Tests added

All 36 pass on the unedited script (b240f709); the file passes Ruff with no key and no `noqa`.
No test reads this machine's processes: the script's `Path` is redirected, for `/proc` alone, to a
folder under `tmp_path`, and every claim and lock is in a repository made there.

| File | Tests | Pins | By |
|---|---|---|---|
| `tests/test_worktree_claim_present.py` | 36 (12 functions) | line 123: a running pid is dead only in state `Z`, alive in six other states and when its state cannot be read; lines 137 and 143: a process is `claude` by its name or by the file name of its command, eleven cases with both answers, and not without an entry; issue 741: a dead holder's claim is live exactly while a `claude` process works in its worktree (`agent_at_work`, `claim_live`, `decide`: held, or dead holder over a clean tree), or is of its session from any folder, and the asking process does not count; lines 57, 59, 310: the defaults `None` of `Claim` and of `decide`; line 437: the refused lock's message, exit 2 and the one line on stderr, no claim written; lines 552 and 554: `main` calls the function of its command and no other, six command lines, with the exit code and the stream; line 32: the Windows branch is taken by the name `nt` | mutation (7 functions kill the 18), reading (the rest: both answers of live or dead, and `main`) |

Not pinned, on purpose: the `__cause__` of the refused lock's `ClaimError`, which is `None` today
and which D-5's fix for `B904` (`from error`) sets; `main` catches the error and prints its text,
so no output changes.
