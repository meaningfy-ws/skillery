> Derives from: the EPIC `own-code-shipped-scripts` in `proposal.md`

## Records touched

No spec changes (`skip_specs: true`): spec `quality-checks` (the requirements "Skillery holds its
own Python to the shipped lint and format checks" and "Ports are proven by one shared suite") and
spec `test-integrity-guard` ("A decision line lifts a finding on its path only") are read.
`own-code-gate` DEC-3 and DEC-4 (the list and its guard); `own-code-repository-tools` D-3, D-4, D-5
and D-9 (the method, cited and not copied); `own-code-tests` D-2 (the decision line in a design);
rules P-0003, P-0009, P-0017, P-0019; issue 691. `tools/` is `own-code-repository-tools`; the
existing test files are `own-code-tests`.

## Context

Measured on 2026-12-26 at the merge of `develop`; the method, the figures and one row per listed
file are in `evidence/baseline.md`.

| Group (DEC-5) | Listed files | Findings | Of which structure |
|---|---|---|---|
| 1 Helpers: 8 skills | 14 | 186 | 16 in 6 files |
| 2 `portfolio`, `platform_state` | 16 | 75 | 5 in 3 files |
| 3 `project-setup` | 20 | 147 | 3 in 3 files |
| 4 `rulebook`, the git, hook and lead scripts | 10 | 188 | 17 in 4 files |
| `skills/` | 60 of 70 | 596 | 41 in 16 files |

- 399 findings are magic values (`PLR2004`); 15 keys hold that code alone.
- "Structure" is `C901`, `PLR0912`, `PLR0913` and `PLR0915`: the findings whose fix moves code.
- 18 files hold a code that stays (D-5): `TID251` in 12, `BLE001` in 7, both in 2, `N802` in 1.
- The 7 ports have 18 pairs of port and implementation (D-6); none has a shared suite.
- Every listed file is named by at least one test file; tests reach single scripts by path or as
  a child process, and the two packages by a `sys.path` insert.
- The gate type-checks `tools/` only; this EPIC adds no type check (DEC-1).
- A changed scaffold check makes `quality/setup-manifest.json` stale; `make bundles` renews it.
- The unattended lead takes its scripts from the installed release; its cron form takes
  `--scripts-dir`, a folder holding `meaningfy-building/<version>/` and `meaningfy-core/<version>/`.
  `bundles/meaningfy-building` and `bundles/meaningfy-core` link to the checkout's skills.

## Decisions

### D-1 The assumptions are confirmed before any script changes
Five points are read or tried, not yet proven on a real task. Task 1.1 checks each and writes its
verdict to `evidence/baseline.md`; if one fails, delivery stops and the PLAN returns to the
planner. Because: the first cleaning task would otherwise find it in the middle of a stage. So:
task 1.1 changes no file but that one.

| Id | Assumed | Falsified when |
|---|---|---|
| A-1 | The baseline is the keys of `ruff.toml` that start with `skills/`, one per file, as `evidence/baseline.md` lists them | the number of such keys differs from 60 by more than 6, or a key is a folder or a wildcard |
| A-2 | The guard passes a code removed from a key when the decision line of D-2 stands in this file and the branch changes a file of this change | with one code deleted in the working tree and `tasks.md` changed, the guard's own command (`python skills/project-setup/assets/templates/quality/check_test_integrity.py --settings origin/develop`) exits other than 0, or its line for `ruff.toml` does not end in `lifted by D-2` (a passing guard still prints `ruff.toml:N: gate config changed: lifted by D-2`) |
| A-3 | `fermut` runs on one script with several test files, also where the tests start the script as a child process, in at most 30 minutes, and leaves only the folder `.fermut/` | the command of D-3 on `stop-gate.py` with `tests/test_stop_gate.py`, or on `check_test_integrity.py` with the test files that name it, exits with an error, kills no mutant, or runs longer |
| A-4 | A script with no stated lowest Python runs on 3.10 and later, the gate's target | a skill's reference or a script's own text promises a lower one that the search of task 1.1 did not record |
| A-5 | `make bundles` changes only `quality/setup-manifest.json` when a scaffold check changes | with one comment added to a scaffold check in the working tree, it changes another file or none |

### D-2 A task removes its codes from the list first, then fixes
The list hides a listed finding, so a file could look clean with nothing fixed. `tasks.md` calls
the following `QA`: the task deletes from its files' keys every code it will fix (a key left with
no code is deleted), fixes until `ruff check <files>` reports nothing, runs `make format`, and
commits the deletion with the fix. Because: from that commit the gate holds the file to the rule.
A code put back for a finding that stays (D-5) is not an added key. The line below is the
decision line the guard asks for when a settings file changes; tasks add no other.

D-2 of `own-code-shipped-scripts` removes rule codes and keys of shipped scripts from `ruff.toml`.

### D-3 A changed line with no test gets one first
A refactored line that no test runs can change unnoticed. This is `own-code-repository-tools` D-4,
applied to scripts. Before a file is edited, the builder runs `python -m pytest <the test files
that name it> --cov=<the script's folder> --cov-report=term-missing`, reads the file's row, and
writes a test of the present behaviour for each missed line the task will change, committed
before the cleaning. Its file is `tests/test_<script name, hyphens as underscores>_present.py`
for a single script, and `tests/test_<package>_<module>_present.py` for a file of a package
(`tests/test_portfolio_models_present.py`), one per cleaned file, so no stage edits another's.
Because: tests are added only where evidence says one is missing. So:

- "The test files that name it" are those a search of `tests/` for the script's file name finds;
  `evidence/baseline.md` gives their number per script.
- The test asserts what the script does today, right or wrong; a bug found becomes an issue.
- A line that only names a constant in place of its value (`PLR2004`) needs no new test when a
  test runs it; a missed one gets a test like any other.
- The mutation run is `fermut run --no-cache --no-history --no-coverage --no-fail
  --baseline-timeout 2400 --python .venv/bin/python <script> --tests <test file> [--pytest-arg
  <test file>] --json $TMPDIR/<script>.json`, then `rm -rf .fermut`. Each surviving mutant in a line the task will
  change gets a test that kills it; the task writes the counts of mutants killed, survived and
  skipped to `evidence/compare-<n>.md`. A mutant in a line that will not change is left.
  Several test files: delivery decision D-11 in `evidence/decisions-log.md` gives the reason for this form.
- Coverage cannot see a script that its tests start as an isolated child process (`python -I`):
  tried at planning on `stop-gate.py`, 0 of 161 lines with 63 tests passing, also with
  coverage's `patch = subprocess`. Where the coverage run reports every line of a script as
  missed while its tests pass, the mutation run takes its place for that script.
- The five unattended scripts (DEC-4) get the mutation run in every case.
- An added test file passes Ruff, enters no list, and no existing test file changes
  (`own-code-repository-tools` D-3).

### D-4 The comparison report
"Behaviour unchanged" needs a proof a reader can check. Each stage writes
`evidence/compare-<n>.md` from the same commands on the stage's base commit and on its head; the
lead records the base values before the first edit, and the stage opens its pull request only when
every row holds. Because: the outputs are exact and no script has to be written. `<base>` is
`git merge-base origin/develop HEAD`: when `develop` is merged into the stage's branch the base
moves with it, and the lead takes the base values again there, so the rows never show other
work.

| Row | Command | Holds when |
|---|---|---|
| Tests | `python -m pytest tests/ -q -n auto -rs` | collected not lower, passed not lower, and no test that the base ran is skipped; the only new skips are those D-6 names |
| Existing tests | `git diff --diff-filter=MDR --stat <base> -- tests/` | prints nothing, but the one line of D-10 in stage 13 |
| Shipped paths | `git diff --name-status <base> -- skills/` | every line starts with `M` |
| Imports | `git diff -U0 <base> -- skills/ \| grep -E '^(\+\+\+ \|[+-].*\b(import\|from\|import_module)\b)'` | per file (the `+++` lines), each added import has the same line removed (a reorder), or imports the standard library or the script's own folder; the lead also reads each changed import that spans several lines |
| Help text | `python <script> --help`, and `python <script> <subcommand> --help` for each subcommand its parser defines, for each changed script that builds an argument parser | same exit code and bytes |
| Generated | `make bundles` | `git status --porcelain` names `quality/setup-manifest.json` or nothing |
| List and silencers | `git diff <base> -- ruff.toml`, and `git diff <base> -- skills/ \| grep -E '^\+.*(noqa\|type: ignore\|\bAny\b)'` | the first shows only removed keys and keys with fewer codes; the second prints nothing |
| What stays | the keys left for the stage's files | each code has a row: file, code, reason (D-5) |

### D-5 What cleaning a file means
A finding can be removed in ways that change behaviour. The builder removes each finding by the
smallest edit that keeps behaviour, by the rows of `own-code-repository-tools` D-5 where one fits
and by the rows below. A finding with no such edit stays: its code is put back in the file's key
and the stage's report gives the reason (`own-code-repository-tools` D-9 owns that rule; this
PLAN adds only the rows marked "stays").

| Finding | Edit | Trap, or when it stays |
|---|---|---|
| Magic value `PLR2004` | a named constant in the same file, above its first use | no shared constants module; the value is not changed |
| Too complex or too long (`C901`, `PLR0912`, `PLR0915`) | extract private functions; statements keep their order | no early return that skips a message; no function moves to another file; stays when every split would reorder output or needs a line no test or mutant can reach |
| Too many arguments `PLR0913` | a private dataclass in the file, built inside the function's callers | stays when a test or another file calls the function: its signature is kept |
| Exception name `N818` | rename to `…Error`, keep the old name as an alias | stays when the name can be printed: by `type(x).__name__`, or because the exception can leave the script uncaught |
| `zip` without `strict` `B905` | `strict=False` | `strict=True` raises where today it truncates |
| Raise in a handler `B904` | `from error` | stays when the raised exception can leave the script uncaught: the traceback text would change |
| Loop variable in a closure `B023` | bind it as a default argument | where the closure runs after the loop, binding changes the value: keep the behaviour, open an issue, the code stays |
| Old annotation form `UP035`, `UP045` | Ruff's fix | stays when the script's lowest Python (A-4) is below 3.10 and it lacks `from __future__ import annotations` |
| Import order `I001` | Ruff's fix; under the gate's target of Python 3.10 it sorts `tomllib` with the third-party imports, which changes nothing at run time | stays only when the fix would move an import above a `sys.path` insert it needs |
| Local date `DTZ011` | `datetime.now().astimezone().date()` | never UTC: the local date is today's behaviour |
| Argument or variable name `N803`, `N806`, `E741` | rename | `N803` stays when a caller passes the argument by keyword from a test or another file |
| Lambda bound to a name `E731`, `SIM` codes, unused `noqa` `RUF100` | Ruff's fix, or the form the rule names | a `noqa` is removed, never added |
| Environment read `TID251` | none | stays: a single-file script has no module to read through, and no module is added to a shipped package (a no-go) |
| Bare `except Exception` `BLE001` | none | stays: a narrower clause lets through what is caught today |
| Method name `N802` in `config_resolver.py` | none | stays: the names are the template's interface in scaffolded projects |

A code stays by one of three routes and no other, each with file and reason in the report:

- a "stays" cell above, judged by the builder and read by the lead in the report;
- its fix would change a line that no test or mutant can reach without the network or a paid
  model: the reason names the line;
- RISK-7's cut: the lead, not the builder, ends the EPIC before a stage starts, and every key of
  that stage keeps its codes with the reason "not reached".

A builder never leaves a code because the fix is long. The template's lasting line
`"**/config_resolver.py" = ["TID251"]` is no debt and is not touched.

### D-6 One contract suite per port
`check_port_contracts.py` finds a port by the suffix `ABC` under a folder `adapters`; these seven
are named otherwise, four are protocols, and a rename is a no-go. The suites take that check's
shape and are run by pytest alone:

| Port | Implementations that inherit the suite |
|---|---|
| `SpineReader` | `SpineAdapter`, `FakeSpine` |
| `GitHistory` | `GitAdapter`, `FakeHistory` |
| `RoadmapReader` | `RoadmapAdapter`, `FakeRoadmap` |
| `PlatformTool` | `NocodbTool`, `AppsmithTool`, `N8nTool`, `FakeTool` |
| `ReferenceSource` | `NocodbTool`, `Ids`, `NocoDB` |
| `RowStore` | `NocodbTool`, `FakeRows` |
| `Scanner` | `Gitleaks` (skipped where `gitleaks` is not installed), `_NoScanner`, the test `Scanner` |

- `tests/portfolio_contracts.py` and `tests/platform_contracts.py` hold one plain class
  `<Port>Contract` per port, with a fixture that raises `NotImplementedError`.
- `tests/test_portfolio_contracts.py` and `tests/test_platform_contracts.py` hold one class
  `Test<Implementation>(<Port>Contract)` per pair above, 18 in all (a class that implements two
  ports has one test class per port, named `Test<Implementation><Port>`), importing each fake from the
  file where it is, as `tests/test_platform_state_capture.py` imports `platform_fake`. The real
  adapters run against the fake servers and folders their own tests build.
- Per port method the suite has one test of the kind of object returned, one per promise the
  port's docstring or comment states, and one per exception it names.
- Per port, one test runs the suite's kind-of-object test on a fake written in the test file that
  returns the wrong kind, marked `xfail(strict=True, raises=AssertionError)`.
- `_Tool` of `tests/test_platform_state_models.py` is incomplete on purpose and inherits nothing.
  `_NoScanner` finds nothing, so its class skips the test of `Refused`, with a comment naming D-6.

Because: DEC-2. Not: a check that finds a new fake; none has drifted unseen yet.

### D-7 Stages and pull requests
DEC-4 and DEC-5 give the order; a stage is one pull request. The tests of D-3 and the cleaning
share it, the tests in the first commits. Because: one pull request per stage keeps DEC-4's
count, and the commit order shows that the tests came first.

| Stage | Holds | Listed files |
|---|---|---|
| 1 | the assumptions; seven helper skills | 11 |
| 2 | `session-retrospective` | 3 |
| 3 | `portfolio`: its suites, then its files | 8 |
| 4 | `platform_state`: its suites, then its files | 8 |
| 5 | the scaffold's records and conformance checks | 9 |
| 6 | the scaffold's other checks and templates | 9 |
| 7 | the integrity guard, alone | 1 |
| 8 | `rulebook` | 1 |
| 9 | the git scripts and the two hook scripts | 5 |
| 10 | the worktree claim, alone | 1 |
| 11 | the hand-over check, alone | 1 |
| 12 | the lead's automations, alone | 1 |
| 13 | the lead's precheck, alone; the gate's probe (D-10); the close | 1 |

`config_resolver.py` of the scaffold is the sixtieth listed file: no stage edits it (D-5). Before a
stage starts, the lead runs `gh pr list --json number,files` and holds back a script that an open
pull request of other work changes; the stage goes on without it and the close names it.

### D-8 The scenarios live in the change
The no-gos forbid a change to a feature file, and a scenario under `tests/features/` must be bound
to a test that runs it. The scenarios of this EPIC are in
`openspec/changes/own-code-shipped-scripts/features/own-code-shipped-scripts.feature`, each naming
the check or test that shows it, as `own-code-tests` does. Because: most are shown by a command's
output, not by a step.

### D-9 The unattended scripts are compared with the installed release
The lead's automation takes its scripts from the installed release, so an unattended run after
the change would prove the old scripts; and a whole run needs a ready roadmap item, a paid session
and a real merge. The manual check compares what the scripts decide. `OLD` is the plugin cache
`$HOME/.claude/plugins/cache/meaningfy-skillery`; `NEW` is a folder `$TMPDIR/scripts` holding
`meaningfy-building/0/` and `meaningfy-core/0/`, linked to `bundles/meaningfy-building` and
`bundles/meaningfy-core` of the checkout. For each of the two folders `F`, with `b` and `c` its
newest building and core plugin folders:

1. `.venv/bin/python -I <b>/skills/epic-delivery/scripts/lead-precheck.py --repo <checkout>
   --claim-script <c>/skills/meaningfy-git-workflow/scripts/worktree_claim.py --peek`: the exit
   code, the printed line and the stderr lines.
2. `.venv/bin/python <b>/skills/epic-delivery/scripts/lead-automation.py --repo-path <checkout>
   --form cron --harness-cmd true --scripts-dir <F> --save-as $TMPDIR/lead.sh`: the printed script.

Because: `--peek` writes nothing, the precheck calls the claim script, and the automation only
prints, so the check is exact, free and safe to repeat. So: the two results of step 1 are equal,
and the two scripts of step 2 differ only in the folder `F`. Where the installed release is
older than a behaviour change merged to `develop` by other work, the difference it explains is
named and is no failure. The comparison runs at the end of stages 10, 12 and 13, before each
one's pull request, so a difference stops the stage that caused it. It needs a base that is not
red: on a red base the precheck stops before it chooses, and the lead waits for a green one.
The guard, the hand-over check and the claim's writing commands are not in this comparison; their
proof is D-3's tests and mutation run. Not: a watched unattended run; the first one after the
next release is the lead's ordinary run.

### D-10 The gate's own probe must not need a listed file
`test_a_listed_file_is_held_to_the_rules_it_is_not_listed_for` in `tests/test_own_code_gate.py`
asserts that some key outside `tests/` still holds `PLR2004`. This EPIC and
`own-code-repository-tools` remove those keys, so the one that lands last would turn the suite
red, and an existing test may not change. One line is excepted (DEC-7): task 13.2 removes the
line `assert listed` from that test, before the last such key of `skills/` leaves. Because: with
no listed file the first half of the probe compares an empty list and passes, the second half
still proves that an unlisted file is held to the rule, and the fault is the probe's, not the
cleaning's. So: no other line of the file changes.

D-10 of `own-code-shipped-scripts` removes one assertion from `tests/test_own_code_gate.py`.

## Algorithm / approach

Thirteen stages in D-7's order. A stage runs: the open pull requests read (D-7), base values
(D-4), missing tests (D-3), `QA` per task (D-2, D-5), `make bundles`, head values, the report.
Every step is safe to repeat: a cleaning task run twice changes nothing the second time.

Worked example, `decide_action.py` (65 lines, key `BLE001, C901, PLR2004`). Coverage with
`tests/test_devops_action_policy.py` shows which lines of `decide` and `main` run. The task deletes
`C901` and `PLR2004` from the key, names the compared string `"attempts"` as a constant above
`decide`, extracts the threshold checks of `decide` into a private function that returns the same
pair or nothing, and leaves `except Exception` in `main` as it is. `ruff check`
reports nothing; the key is `["BLE001"]`; the guard sees a changed key and the line of D-2 and
passes; the report's row says "`decide_action.py`, `BLE001`, a narrower clause lets through what
is caught today".

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | The same call of a shipped script gives the same exit code, output and written files as at the stage's base (INV-a) | history | holds: a magic value gets a name; breaks: a message is reworded | create: an extracted function; update: an edited line; replace: none; delete: a removed `noqa` line; bulk or import: Ruff's fix over a file; internal: none | service | builder: the existing tests of each script, unchanged, and the tests of D-3; lead: D-4's rows Tests and Existing tests. One property, "same result as the base", covers the four paths |
| INV-2 | A shipped script imports from outside the standard library only what it imported at the stage's base (INV-b); for the guard, `test_the_guard_imports_the_standard_library_only` of `own-code-gate` stays | history | holds: `from dataclasses import dataclass` added; breaks: `import pydantic` in a scaffold check | create: none; update: a new import; replace: none; delete: none; bulk or import: Ruff's import sort; internal: none | service | lead: D-4's row Imports, each line read. No lasting test: none exists for all scripts and the EPIC adds no check |
| INV-3 | Each shipped file keeps its path, name and command line (INV-c) | history | holds: a function inside is renamed; breaks: `check_records.py` split in two | create: a new file under `skills/`; update: a changed argument; replace: a renamed file; delete: a deleted file; bulk or import: none; internal: none | service | lead: D-4's rows Shipped paths and Help text; a script that reads `sys.argv` itself is covered by its tests under INV-1 |
| INV-4 | Each of the 18 pairs of port and implementation that D-6 names passes that port's contract suite | state | holds: `FakeRows` returns rows as `NocodbTool` does; breaks: a fake returns a list where the port promises a mapping | create: none (a new implementation is outside the 18; D-6, "Not"); update: a changed fake or adapter; replace: none; delete: none; bulk or import: none; internal: none | model | builder: the 18 test classes of D-6, and the wrong-kind test per port, which proves that a suite can fail |

That a file which left the list stays clean is `own-code-gate`'s requirement, not restated here.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An assumption of D-1 fails | task 1.1 | stop; log it; the PLAN returns to the planner; no script changes |
| The guard fails on `ruff.toml` | `make check-own-code` | the branch changed no file of this change yet: tick the task in `tasks.md` and run again; if it still fails, A-2 failed: stop |
| A finding has no behaviour-keeping edit | the builder, in the task | the code goes back in the key with a row in the report (D-5); never a `noqa` |
| A row of the comparison does not hold | the lead, before the pull request | undo the edit that caused it; if the cause is a bug the old code hid, keep the old behaviour and open an issue |
| An existing test fails after a cleaning | the task's test run | the edit changed behaviour: undo it; the test is never edited |
| A test reaches a private name that an extraction would move or rename | the task's test run | the name is kept where it is |
| Coverage reports a whole script as missed while its tests pass | D-3's run | the tests start it as a child process: the mutation run takes coverage's place |
| A mutation run takes longer than 30 minutes | the builder's clock | run it again with `--sample 0.25` and say so in the report; the lines the task changes that no sampled mutant touched get a test by reading |
| The base is red when D-9's comparison is due | the precheck prints nothing and names the red base | wait for a green base; the pull request stays open |
| A mutant survives in a line the task changes and no test can reach it without the network or a paid model | the builder | D-5's second route: the line is not changed and its code stays, the reason naming the line |
| Ruff's fix raises a script's lowest Python | A-4's record against D-5's row | undo the fix; the code stays |
| Ruff's import sort moves an import above a `sys.path` insert | the script's tests fail on import, or the lead's Imports row | restore the order; `I001` stays for that file |
| `make bundles` changes a file other than the manifest | D-4's row Generated | A-5 failed for this change: stop and report |
| An open pull request of other work changes a script of the stage | the lead's `gh pr list` before the stage | the script is held back (D-7) |
| `ruff.toml` conflicts with a stage of another EPIC at merge | `git merge` | take both deletions; run `make check-own-code` |
| A real adapter's contract class needs a live system | the builder, task 4.1 or 4.2 | it runs against the fake server its own test builds; where none exists the class is skipped with a comment naming D-6, and the report names it |
| The checkout's unattended scripts decide otherwise than the installed release's | the manual check of tasks 10.3, 12.3 and 13.4 (D-9) | a difference that a commit of other work on `develop` explains is named; any other: the stage's pull request is not merged, the edit that caused it is undone |
| No release is installed in the plugin cache | D-9's `OLD` folder is empty | `OLD` is built as `NEW` is, from a second checkout at the base of stage 7 |
| `make validate` is red for a cause outside the stage | the gate log | fixed outside the EPIC; the stage waits |

## Risks / Trade-offs

- **RISK-1** A cleaned unattended script merges, claims or stops wrongly. Unlikely, high.
  Mitigated: tested first with a mutation run (D-3), changed last, alone in its pull request
  (D-7); for the precheck, the automation and the claim's reading, the comparison of D-9 as well.
- **RISK-2** Scaffolded projects see every changed check as different at upgrade. Certain, low.
  Accepted: the changelog names the files; `check-setup` gates nothing.
- **RISK-3** Another open change edits the same script. Possible, medium. Mitigated: D-7's check
  before each stage; none open at planning.
- **RISK-4** A fix uses syntax a script's lowest Python lacks. Possible, medium. Mitigated: A-4
  and D-5's row.
- **RISK-5** Up to 18 files, and those with a printed exception name, stay listed, so the list
  does not reach zero under `skills/`. Certain, low. Accepted: each has its reason in the report.
- **RISK-6** The shipped scripts stay without a type check (DEC-1). Certain, medium. Accepted for
  this EPIC; the close names it as not done.
- **RISK-7** The work outgrows MEDIUM (scope trap). Possible, medium. Cut: a stage not reached
  leaves its files listed and the close names them (D-5's third route); the lead decides it
  between stages, never inside one.
- **RISK-8** No impact analysis was run at planning: the code index is stale, and no symbol that
  another file imports is renamed or moved (D-5). Possible, low. Mitigated: the unchanged tests
  import those symbols.

## Open Questions

None. The closing round of `inputs/closing-round.md` is answered by recommendation, under the
owner's word of 2026-12-25.
