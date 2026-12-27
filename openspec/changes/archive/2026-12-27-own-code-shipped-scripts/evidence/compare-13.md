# Comparison: stage 13

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 821d3f0f, the tip of `develop` (the merge of
stage 12); the branch starts at e56696e9, the merge of that tip into it, whose tree differs from
the base's in `handover.md` alone. The head is 83edf3b7 with this commit on top. The base values
were taken on 2026-12-27 on e56696e9, before the first edit. No pull request was open when the
stage started, so the script is not held back (D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 7,651 collected: 7,562 passed, 59 skipped, 30 xfailed | 7,697 collected: 7,607 passed and 1 failed in the run, that one passing when run alone, so 7,608 counted; 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | one line, `tests/test_own_code_gate.py`, 1 deletion: the line `assert listed` of D-10 | yes |
| Shipped paths | | 1 line, `M` for `lead-precheck.py` | yes |
| Imports | | the `+++` line of `lead-precheck.py` and `+from dataclasses import dataclass` | yes |
| Help text | 1 call, exit 0, 795 bytes on stdout, none on stderr | 1 call, exit 0, the same bytes | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names nothing of its own: the one line it printed is the roadmap page, which `make roadmap`, run in the same step, renewed for the ticks of `tasks.md` | yes |
| List and silencers | 21 keys under `skills/` | 21 keys: one with fewer codes, six to two; the second command prints nothing | yes |
| What stays | | two rows, under "What stays" below | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head (`diff` of the two sorted
lists prints nothing), so no test the base ran is skipped and there is no new skip. The head has
46 tests more, all passing, all in `tests/test_lead_precheck_present.py`. The head run was taken
after `make bundles` and `make roadmap`. It was taken twice. The first, with the temporary folder
on the root disk as the base's, ended with 5 setup errors, each `No space left on device`: the
disk was full while other sessions ran. The second kept its temporary folder on the home disk
(`TMPDIR`), a mount of its own: 7,607 passed and one failed,
`tests/test_branch_census.py`, whose test of a folder that is no repository counts the lines `git`
prints, and `git` adds a line about the filesystem boundary there. That file, run alone with the
temporary folder on the root disk, passes (39 passed), so the test is counted as passed; the full
gates on the head are the proof.

Imports: one import is added, `dataclass` of the standard library, for the private `_Ask`; none is
removed. The import of `skillery_roadmap` and its fallback are untouched.

Help text: `python skills/epic-delivery/scripts/lead-precheck.py --help`, the one call: the parser
defines no subcommand. `cmp` of the base's output and the head's prints nothing. The base's
output was taken again from the unedited script (sha256 `53fee31e…`, the bytes of e56696e9) after
the first copy was lost from `/tmp`.

Files a scaffold copies: none; `quality/setup-manifest.json` does not name the script, so
`CHANGELOG.md` gets no line.

## What changed, by code

By the builder of 13.3. With the key lifted Ruff reported 13 findings at the base. The line
numbers are the head's.

- `PLR2004`, 7 findings: five private constants, values unchanged, each above its first use:
  `_NT = "nt"` (32, compared on the line that sets `WINDOWS`; the conditional imports keep their
  order and condition), `_NONE = "none"` (55, used at 181), `_CLOSE = "close"` (56, used at 410),
  `_READY = "ready"` (57, one constant for 420, 543 and 617), `_CLAIM = "claim"` (58, used at
  511). The same strings where they are not compared stay literal.
- `N818`: `Failure` is `FailureError` (61) with `Failure` as its alias (65); every raise site and
  `except` line is left (D-32). No path prints the name: every raise happens in a function that
  `main` calls inside its `try`, whose `except Failure` prints the message only; the
  `except Exception` clause that prints `type(exc).__name__` comes after it and never sees one;
  `overlay_branches` catches it without printing; no test or other file prints or matches the
  name.
- `C901`: `choose` goes from 11 to 9. One private function is extracted, `_plan_line` (558,
  complexity 4), holding the loop over the plan pull requests with its statements in order;
  `choose` calls it where the loop stood. No message moved. Ruff names no other function, so
  `overlay_branches` and `main` are not split (D-54 (2)).
- `PLR0913`: `choose` took seven arguments; no test and no other file calls it, and `main` is its
  one caller. A private frozen dataclass `_Ask` (547 to 555: `repo`, `claim_script`, `base`,
  `max_live`, `roadmap_cmd`) is built in `main` (662), as stage 9 did for `plan` (D-40 (5));
  `choose(ask, blocked=None, stuck=None)` keeps the two defaults and their tests for `None`.

The mutation check of the edit, by the same builder: one run, the new test file alone,
`--no-schemata --jobs 4`, the 29 changed lines that hold a mutant: 159 selected, 113 killed, 7
survived, 39 skipped by the type check, 177 s. Five survivors are those the section below already
names, moved with the code (543, was 534, the four of the sort key; 567, was 579). Two are new,
both on line 547: `frozen=True` dropped, and `True` as `False`; both equivalent, since nothing in
the script assigns to a field of `_Ask`.

## What stays

| File | Code | Why it stays |
|---|---|---|
| `skills/epic-delivery/scripts/lead-precheck.py` | `TID251` | D-5: lines 69 and 648, two environment reads; a single-file script has no module to read the environment through |
| `skills/epic-delivery/scripts/lead-precheck.py` | `BLE001` | D-5: line 679, `except Exception` in `main`; a narrower clause lets through what is caught today |

## The comparison with the installed release (D-9, task 13.4)

By the lead, after `make bundles`, on 83edf3b7. `OLD` is the plugin cache
`$HOME/.claude/plugins/cache/meaningfy-skillery`, whose newest building and core folders are both
`5.4.0`; `NEW` is a scratch folder holding `meaningfy-building/0` and `meaningfy-core/0` as links
to the checkout's `bundles/meaningfy-building` and `bundles/meaningfy-core`. The precheck under
`NEW` is byte for byte the head's (`cmp`). Both commands of D-9, for each folder `F` with `b` and
`c` its newest building and core folders, with `--repo` this worktree:

1. `.venv/bin/python -I <b>/skills/epic-delivery/scripts/lead-precheck.py --repo <checkout>
   --claim-script <c>/skills/meaningfy-git-workflow/scripts/worktree_claim.py --peek`
2. `.venv/bin/python <b>/skills/epic-delivery/scripts/lead-automation.py --repo-path <checkout>
   --form cron --harness-cmd true --scripts-dir <F> --save-as <scratch>/lead.sh`

| Command | Folder | When | Exit | Printed | Stderr |
|---|---|---|---|---|---|
| 1 | `OLD` | before the first edit (e56696e9) | 1 | none | `own-code-shipped-scripts live: delivering, dirty` |
| 1 | `NEW` | before the first edit (e56696e9) | 1 | none | `own-code-shipped-scripts live: delivering, dirty` |
| 1 | `OLD` | at the head (83edf3b7) | 1 | none | `own-code-shipped-scripts live: claim, delivering, dirty` |
| 1 | `NEW` | at the head (83edf3b7) | 1 | none | `own-code-shipped-scripts live: claim, delivering, dirty` |
| 2 | `OLD` | at the head | 0 | 1,879 bytes | none |
| 2 | `NEW` | at the head | 0 | 1,843 bytes | none |

Step 1: at each moment the two results are equal. The base is not red: the precheck went on to
read the items and held this change back because its worktree is live. `dirty` is the lead's own
uncommitted file at each moment (the decisions log before the first edit, the roadmap page at the
head). The reason `claim` is absent before the first edit and present at the head, for the
release and the checkout alike, by the lead's reading and not traced: the claim the roadmap lead's session holds was taken by a process
that has ended (pid 1942609), so it reads as live only while another agent process works in the
worktree (issue 741); before the first edit the asking session was the only one, which does not
count, and at the head a builder's session was still open. So the comparison ran both answers of
that reading, and the cleaned script gave the release's answer in each. The precheck did not
reach the choice of an item, since the stage cannot free its own worktree (D-45 (4)); what
`choose` and `_plan_line` decide is proven by the 46 tests of 13.1, the mutation runs and the
tester's comparison of head and base.

Step 2: the two printed scripts differ in one line, the `sh -c '...'` line of the precheck, and
there only in the folder `F` (36 bytes, the folder named twice); with each folder written as `F`
the two are the same bytes (`cmp`). The command only prints: `<scratch>/lead.sh` does not exist
afterwards.

Nothing was claimed, merged, released or installed. The installed `5.4.0` differs from the base
in the precheck's source by commits of other work (207 lines of `diff`); no difference in a
result comes of it.

## Coverage and mutation (D-3)

By the builder of 13.1 on the unedited script (11e92c68, sha256 `53fee31eae6795fe…`), which has 662
lines. The repository has no coverage settings file, so `patch = subprocess` (D-27) was given in a
scratch file outside the checkout, `--cov-config=/tmp/ocss-13/13.1/coveragerc`; no settings file
changed.

The lines that 13.3 changes (D-54 (2)) are the lines of Ruff's findings with the file's key lifted
that are fixed, and the body of `choose`, which the split moves: `PLR2004` at 31 (`"nt"`), 172
(`"none"`), 401 (`"close"`), 411 (`"ready"`), 502 (`"claim"`), 534 (`"ready"`) and 590 (`"ready"`);
`N818` at 55 (the class line of `Failure`); `C901` and `PLR0913` at 538, so lines 538 to 603. The
same command names `TID251` at 60 and 621 and `BLE001` at 653, which stay and are not changed (D-5).

The test files that use the script, by reading, not by name; five name it (D-54 (3)):

| Test file | How it uses the script |
|---|---|
| `tests/test_lead_precheck.py` | starts it as a command (`sys.executable` and the script's path, no `-I`) in a `tmp_path` world of a bare remote, a clone and a stub `gh`; six tests load it by path (`load_precheck`) and call `claim_is_live`, `append_attempt`, `run` and `roadmap_python`, and read `_ANSWERED` and `_LOCK_AT` |
| `tests/test_lead_precheck_adversarial.py` | starts it as a command through the `World` it imports from the file above; it never loads it |
| `tests/test_lead_automation.py` | names its path only: the path is looked for in the text `lead-automation.py` prints, and a file of one line is written at that path under `tmp_path` and run in its place |
| `tests/test_lead_automation_present.py` | names its path only, in the expected shell text |
| `tests/test_lead_automation_stage12_adversarial.py` | names its path only: the expected words, and a stand-in file written at that path under `tmp_path` |

The runs take the first two. The new file imports the helpers of the first (`World`, `epic_files`,
`note`, `held_note`, `plan_files`, `pr`, `push`, `tasks_at`, `load_precheck` and five constants) and
copies none of them; its `gh` stub `RECORDING_GH` is the first file's `STUB` written again with
one line that records each call.

Coverage, the two files, 152 passed and 3 skipped (Windows only), 91 s:

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 13.1 | `lead-precheck.py` | 24 of 395 statements (94 %) with `patch = subprocess`: 33, 106-107, 112-114, 123, 146, 162, 221, 230-231, 244-250, 263-264, 268-269, 288; without it 311 (21 %), since all but six tests start the script as a command | none |

Coverage sees the script: the tests start it without `-I`. Line 31 counts as run although its Windows
branch never is on Linux (line 33, `import msvcrt`, is missed); the mutation run, due in every case
for an unattended script, is the proof for it.

Mutation, `fermut` 0.10.0, one run at a time, `.fermut/` removed after each. `fermut list
--no-coverage` (no test run) names 197 mutants in 48 of the lines; line 55 and 24 lines of `choose`
hold none (538, 540 to 543, 554, 556 to 560, 562, 563, 569, 572, 577, 578, 580, 587, 591, 594, 598
to 600) and are not selected. A run selects 263 in the same 48 lines, the 197 and 66 more that its
type check then skips (31: 4; 172: 7; 401: 12; 411: 12; 502: 11; 534: 22; 539: 3; 544: 1; 545 to
553: 2 each; 555: 1; 561: 3; 564: 2; 565: 7; 566: 1; 567: 5; 568: 10; 570: 5; 571: 7; 573: 4; 574:
3; 575: 1; 576: 1; 579: 15; 581: 9; 582: 1; 583: 4; 584: 7; 585: 5; 586: 18; 588: 8; 589: 1; 590:
13; 592: 3; 593: 7; 595: 4; 596: 1; 597: 10; 601: 12; 602: 4; 603: 1). `fermut`'s log reads
`mutations generated count=3355`; its report holds 1,684 outcomes. Four runs, the limit.

Run 1, the existing tests:
`timeout 1700 .venv/bin/fermut run --no-cache --no-history --no-coverage --no-fail
--baseline-timeout 2400 --max-time 1500 --timeout 600 --python .venv/bin/python
skills/epic-delivery/scripts/lead-precheck.py --tests tests/test_lead_precheck.py --pytest-arg
tests/test_lead_precheck_adversarial.py --mutant 'lead-precheck.py:<line>@'` for each of the 48
lines, `--json /tmp/ocss-13/13.1/run1.json`.

Run 2, the same with `--no-schemata` added, `--json /tmp/ocss-13/13.1/run2.json`.

Run 3, the new file alone, as it stood with 41 tests:
`timeout 1500 ... --max-time 1200 --timeout 600 --no-schemata --jobs 4 ... --tests
tests/test_lead_precheck_present.py --mutant 'lead-precheck.py:<line>@'` for the same 48 lines,
`--json /tmp/ocss-13/13.1/run3.json`.

Run 4, the new file alone, with its 46 tests:
`timeout 600 ... --max-time 1500 --timeout 600 --no-schemata --jobs 4 ... --tests
tests/test_lead_precheck_present.py --mutant 'lead-precheck.py:<line>@'` for the ten lines with a
survivor of run 3, whole (401, 502, 534, 539, 571, 575, 579, 581, 585, 601), `--json
/tmp/ocss-13/13.1/run4.json`.

| Run | Test files | Mutants selected | Killed | Survived | Skipped | Time |
|---|---|---|---|---|---|---|
| 1 | the two | the 48 lines, 263 | no report | no report | no report | ended by the shell `timeout` at 1,700 s; the baseline 58.4 s, green |
| 2 | the two, `--no-schemata` | the 48 lines, 263 | no report | no report | no report | ended by the shell `timeout` at 1,700 s; the baseline 58.2 s, green |
| 3 | `tests/test_lead_precheck_present.py` alone (41 tests), `--no-schemata --jobs 4` | the 48 lines, 263 | 174 | 23 | 1,487 of 1,684: 1,421 not selected, 66 by the type check | 231 s |
| 4 | the same file (46 tests), `--no-schemata --jobs 4` | the ten lines, 97 | 72 | 7 | 1,605 of 1,684: 1,587 not selected, 18 by the type check | 155 s |

Runs 1 and 2 wrote no report, so what the two existing files kill in these lines is not known, and
every mutant is taken as alive under them: the new file alone is the proof. Run 1 logged the start of
200 test runs in 20 minutes (32 in copies of the project, then 168 as forks of the schemata
template), logged nothing for the next seven and did not end at `--max-time 1500`. Run 2 logged the
start of 192 in five minutes, nothing for the next 22 and did not end at `--max-time 1500` either. Neither log
holds a verdict line, and `timeout` left no `fermut` or `pytest` process behind. It is a tool
problem, not worked around: the limit of four runs left no run to find the test or the mutant that
holds `fermut` back.

Of the 197 mutants that can be run, the new file kills 190: 174 in run 3, and 16 of run 3's 23
survivors in run 4. Run 4 reads `killed` for each of these:

| Line, mutant | Killed by |
|---|---|
| 401, `"startable"` as `None`, as `""` and as `"XXstartableXX"` | `test_the_note_of_a_started_branch_names_the_next_task` |
| 401, `!=` as `==` | the same |
| 401, `"close"` as `""` and as `"XXcloseXX"` | `test_a_build_finished_only_on_its_branch_gives_the_open_task_of_the_base` |
| 502, `"open"` as `""` and as `"XXopenXX"` | `test_a_delivering_epic_with_a_question_and_no_item_is_blocked` |
| 571, the condition as `(i in listed)` | `test_an_epic_that_waits_for_an_answer_and_an_unlisted_change_fill_no_cap` |
| 571, the condition as `(not _waits(w))` | `test_a_plan_held_by_a_second_pull_request_does_not_stop_the_next_plan` (its draft pull request of an unlisted change) |
| 575, `continue` as `break` | the same (the draft pull request comes first) |
| 581, the condition as `(others)` | `test_a_plan_whose_worktree_is_dirty_is_passed_over` |
| 581, `id_` as `None` | the same |
| 601, `"delivering"` as `None`, as `""` and as `"XXdeliveringXX"` | `test_a_delivering_epic_with_a_question_and_no_item_is_blocked` |

Seven survive both runs. No test can kill them through the script's command line:

| Line, mutant | Why it is left |
|---|---|
| 534, `(1, 0)` as `(2, 0)` | equivalent: a `ready` item still sorts after every started one, whose key starts with 0 |
| 534, `(1, 0)` as `(1, 1)` | equivalent: every `ready` item has the same key, and no other key starts with 1 |
| 534, `(1, 0)` as `(1, -1)` | equivalent: the same |
| 534, `(0, rank…)` as `(-1, rank…)` | equivalent: a started item still sorts before every `ready` one, and by its rank among the started |
| 539, a default `None` of `choose` as `""` | unreachable: `main`, the one caller, gives all seven arguments; a test that called `choose` would keep its signature and so `PLR0913` (D-5) |
| 579, `p.get("body") or ""` as `… or "fermut"` | equivalent: the text is only searched for `openspec/changes/<id>`, which neither holds |
| 585, `live.get(item["id"], set())` as `live.get(item["id"], None)` | equivalent: `why` is only tested for truth when the EPIC has no live reason |

The 66 mutants the type check skips in runs 3 and 4 cannot be run (most give `None` to a typed
argument); each of their lines has other mutants killed, but lines 561 to 568, where the calls of
`choose` follow one another, hold 20 of them.

### Tests added

All 46 pass on the unedited script (11e92c68), none skipped on Linux (five are skipped on Windows);
the file passes Ruff with no key and no `noqa`. The script is started as a command in the `tmp_path`
world of `tests/test_lead_precheck.py`, with its stub `gh`, and is loaded by path in three
functions. Where the roadmap's own `next` cannot give an answer (an item of a kind it never gives, a
`ready` item of a delivering EPIC), `--roadmap-cmd` names a command under `tmp_path` that prints the
answer the test sets. No test reaches the network, this machine's worktrees, claims or `gh`. It
reaches no private name of the script; of its public names it calls `roadmap_python` and `run`, as
the existing tests do, and reads `Failure`, which no test read before.

| File | Tests | Pins | By |
|---|---|---|---|
| `tests/test_lead_precheck_present.py` | 46 (28 functions) | line 31: loaded where `os.name` is exactly `nt`, the roadmap runs on this interpreter or on `.venv/Scripts/python.exe`; under any other name (`posix`, `NT`, `nt` with a space, `java`, empty) on `python3` or `.venv/bin/python`; line 55: a tool that cannot start raises `Failure`, an `Exception`, whose text starts with the tool's name, and a failed `gh` ends with exit 2, nothing printed, nothing logged and the one line `lead-precheck: gh run list failed (1): failed`; line 172: an `## Open` that is empty, absent, `None` or `NONE.` asks nothing, and `none yet`, `no` and `none?` are questions; lines 543 to 556: `gh pr list --state open --limit 200 --json number,body,headRefName,isDraft,isCrossRepository` is called once, in the repository, after `gh run list`; line 565: a hold on a change the roadmap lists without a folder, or on an open folder the roadmap does not list, lifts by itself (`a live: delivering, held`, exit 1); lines 573 to 583: a draft pull request and a plan held by a second pull request do not stop the next plan, a plan whose worktree is dirty is passed over for the next item, a pull request without a body holds no plan back; lines 534 and 584: a started item before a `ready` one whatever the order given, the EPIC whose note is merged before one with none, and the stderr lines in that order; lines 585 to 589: while its EPIC is delivering only a `next` or a `close` item starts, a `ready`, `Next` or unknown kind is held (`a live: delivering`), any kind starts when nothing is live, and an item the roadmap does not list is printed as given; lines 590 to 597: at a cap of 0, 1 or 2 with two EPICs live each `ready` item gets its own line `<id> held: live cap <n> full: a (pr), b (pr)`, at 3 the first is printed, and a full cap holds no `next`, `close` or unknown kind; lines 401 and 411: a `ready` item of an EPIC started on its branch is printed as `next` and is delivering, one of another EPIC stays `ready`, a `close` or unknown kind keeps its kind and is not delivering, the note of a started branch names the next task, and a build finished only on its branch gives the base's open task; lines 502 and 601: a `ready` EPIC with an unclaimed dirty worktree is printed as `a blocked dirty blocked` once and logged, a claimed one and one held only by a pull request need nobody, and a delivering EPIC with a question and no item is blocked; line 571: an EPIC that waits for an answer and an unlisted change fill no cap; an item is printed with nothing on stderr | mutation (14 functions kill the 174 of run 3, five more and one of the 14 the 16 of run 4), reading (the rest) |

Not pinned, on purpose: `choose` itself is never called, so 13.3 is free to change its signature;
no `__cause__` and no private name; the Windows lock of the attempts log and `claim_is_live`, whose
lines do not change; `main` and `overlay_branches` beyond what the tests above run, since Ruff
reports neither for a structure code (D-54 (2)).

Found while writing, each the script's present behaviour and left as it is: an item is printed as
`--roadmap-cmd` gives it, also for an EPIC the roadmap does not list and for a kind the script does
not know (`zz 1 1.1 ready`, `a 4 4.2 odd`); and with `--roadmap-cmd` a hold on an open change that
the roadmap does not list is read as a hold that lifts by itself, where the roadmap's own `next`
ends with exit 2 for such a base.
