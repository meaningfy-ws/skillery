# Comparison: stage 13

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
copies none.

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
