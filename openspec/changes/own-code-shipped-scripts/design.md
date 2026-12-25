> Derives from: the EPIC `own-code-shipped-scripts` (`proposal.md`, DEC-1..DEC-6)

## Records touched

`own-code-gate` DEC-3, DEC-4, DEC-8 (the lists and their guard); `own-code-repository-tools` DEC-2,
DEC-4; `own-code-architecture` DEC-2, DEC-4; rules P-0013, P-0017, P-0019, P-0020. No living spec
changes, so there is no spec delta and `.openspec.yaml` keeps `skip_specs: true`.

## Context

This PLAN was derived on 2026-12-25, before the three earlier EPICs of the initiative were delivered
(`evidence/decisions-log.md`, the owner's decision). Everything those EPICs will fix is an assumption
below. Task 1.1 confirms each one against the delivered EPICs; if one fails, delivery stops and the
PLAN is revised or the EPIC re-shaped.

Measured by the planner on 2026-12-25 at 3408cc60, with Ruff 0.17.5 and mypy 1.20.2 under the
scaffold's settings for Python 3.11, missing stubs ignored, each single script and each package type
checked alone (`evidence/baseline.md`):

| Measure | Figure |
|---|---|
| Tracked Python under `skills/` | 70 files in 14 skills, 13,989 lines |
| Ruff findings | 601 in 60 files; 396 are `PLR2004` |
| Strict type errors | 1,148 in 51 files; 436 are `no-untyped-call`, which go when the called function is annotated |
| Files with a finding of either tool | 63 |
| Functions over 50 lines | 10, in 6 files |
| Ports | 7 in the two packages, with 19 implementations, 18 of which inherit a suite (D-6) |

### Assumptions that wait on an earlier EPIC

| Id | Assumed | Waits on | Falsified when | Then |
|---|---|---|---|---|
| A-1 | The lists are Ruff's `per-file-ignores` and mypy's per-module sections, in two settings files at the root | `own-code-gate` DEC-3 | the lists have another form or home, or D-2's two finding commands do not report a listed file's findings | rewrite D-2 step 1, D-4 and the `Files:` lines of the delist tasks |
| A-2 | The figures above | `own-code-gate`, which reformats and lists | the lists name a file no task names, or a file's entries differ in rule | `evidence/baseline.md` takes the new figures; a file with no task is a PLAN revision |
| A-3 | The gate's settings exempt no rule for a single-file script | `own-code-gate` DEC-1 | its settings carry a standing exemption for a rule of D-5 | D-5 holds fewer findings |
| A-4 | Mutation is how a script is pinned | `own-code-repository-tools` DEC-4; task 1.2 gives the verdict | its decisions log records a method that replaced or corrected output comparison, or 1.2 exceeds its limits | stop; revise D-2; a change of DEC-3 is a re-shape |
| A-5 | One skill's scripts review well in one pull request | `own-code-repository-tools` DEC-5 | its log shows an area split, or a fault missed in review | split the stage concerned |
| A-6 | No scenario of a shipped script is made executable | `own-code-repository-tools`, the seventh decision of its proposal | the owner chose executable scenarios | the steps are that new EPIC's; D-8 stands |
| A-7 | The scripts that run unattended are the five of D-7 | `own-code-architecture` DEC-2 | `components.csv` gives another script the unattended lead's node | that script gets its own stage |
| A-8 | The tests of the shipped scripts are off the Ruff list | `own-code-repository-tools` DEC-2 | one is still listed | new tests are written clean all the same |

### Files shared with another EPIC

| File | The other EPIC | Order |
|---|---|---|
| The two settings files of the lists | `own-code-gate` creates them, `own-code-repository-tools` removes its entries | after both, by `Starts after:` |
| `check_test_integrity.py` | `own-code-gate` DEC-4, DEC-8 change it | after; stage 17 cleans what that EPIC left |
| Test files of the shipped scripts | `own-code-repository-tools` DEC-2 splits their assertions | after |
| `components.csv` | `own-code-architecture` DEC-4 names paths | not edited: INV-3 moves no file, new files are under `tests/` |

## Decisions

### D-1 The work list is the gate's lists
The figures of this PLAN are older than the lists. A script is worked on when a list names it at the
start of its stage, for the rules that list names. Because: DEC-1 makes the lists the finish line.
So: task 1.1 writes the per-file table to `evidence/baseline.md`; a named file that is on neither
list is skipped and logged.

### D-2 Pinning a script
DEC-3 assumed that the scaffold's `tests/mutate_changed.py` runs here. It does not: it mutates
`<package>/<layer>/` against `tests/unit/<layer>/`. The tool under it, `fermut` (pinned in
`requirements-quality.txt`), runs directly on a script. Tried on `decide_action.py`: 177 mutants in
11 s, 36 survived. The pin is that tool, run on the script with the script's own test files:

1. List the lines to change, with the two finding commands, which lift the lists:
   `ruff check --no-cache --config <RUFF> --config 'lint.per-file-ignores = {}' --output-format
   concise <script>`, and, from the script's folder, `mypy --strict --ignore-missing-imports
   --python-version 3.11 --no-incremental --config-file /dev/null <script>`, the package's name in
   place of the script for `portfolio`, `platform_state` and `linkml_neo4j`. Add the whole body of
   a function a size rule reports (`C901`, `PLR0912`, `PLR0913`, `PLR0915`) or that is over 50 lines.
2. Run `fermut run --no-cache --no-history --no-coverage --no-fail <script> --tests <test file>
   --json <file under $TMPDIR>`, then delete the `.fermut/` folder it leaves. With several test
   files: one run per file; a mutant survives when it survives every run.
3. For each survivor on a listed line write one characterising test that fails on that mutant.
   Every script also gets one command-line test where none exists: with an argument parser, the
   `--help` output of each of its commands equals today's text; reading `sys.argv` itself, a call
   with no argument and a call with one unknown argument give today's exit code and output.
4. The tests are merged alone, before the cleaning (D-7); the suite is green on the unchanged script.

Because: DEC-3. So: a survivor is waived only when the mutant cannot change exit code, output or
written files; `evidence/pinning.md` names its line and the reason. Not: a new wrapper script.

### D-3 Cleaning a script
A fix can change behaviour while the suite stays green. The cleaning follows D-2 and is checked by a
second run:

1. Remove the findings. A magic value becomes a module constant beside its first use. A function
   over 50 lines is split into private functions of the same file. A signature gains annotations.
2. Keep every message, exit code and written byte, and every name another file imports. An imported
   class that `N818` renames keeps its old name as an alias.
3. Add no `noqa`, `type: ignore`, `Any`, third-party import, model class or `logging` call. Use no
   syntax and no library call newer than the script's lowest Python, which `evidence/baseline.md`
   records (task 1.1: the version its skill states, 3.8 for `check_stack.py`, else 3.11); a finding
   whose only fix needs a newer one is held (D-5).
4. Rerun D-2 step 2 with `--diff-only <the merge of the pins>`: no survivor on a changed line but a
   waived one, or go back to D-2 step 3 with the cleaning set aside.
5. Start the script at its lowest Python with the arguments of its command-line test: `uv run
   --no-project --python <version> [--with <each third-party import>] python <script> <arguments>`
   gives the exit code and output it gave before the cleaning.

Because: DEC-1, INV-1, RISK-4. So: Ruff's automatic fixes may be used; their lines count as changed lines.

### D-4 Leaving the lists
A cleaned file leaves both lists in the last task of its stage, which also runs the gate. Because:
`own-code-gate` DEC-3 and DEC-8 (a removed entry needs no decision line). So: the file's name leaves
each entry or section that names it, and nothing else in the settings changes; a held rule (D-5)
keeps its entry.

### D-5 A finding that cannot be fixed without changing behaviour
Four rules can ask for a behaviour change: `TID251` (20 findings in 12 files; a single-file script
has no config class to read the environment through), `BLE001` (7; a hook's last `except` keeps the
session alive), `N818` where the class name is printed (`type(error).__name__` is in an output line
of 8 scripts) and `N802` in `config_resolver.py` (2; scaffolded projects call those methods by
name). Such a finding is held: the builder leaves the code and the entry for that rule,
and the stage's Delist task writes file, line, rule and reason under "Held" in
`evidence/pinning.md`. Because: INV-1 outranks a list entry, and the success measure forbids both a
`noqa` and an entry left. So: the owner decides the held findings at the closing round and again at
the close, on those rows.

### D-6 One contract suite per port
`check_port_contracts.py` finds a port by the suffix `ABC` under a folder `adapters`; these seven
are named otherwise, four are protocols, and the no-gos forbid a rename. The suites take its shape
and are not run through it:

| Port | Implementations that inherit the suite |
|---|---|
| `SpineReader` | `SpineAdapter`, `FakeSpine` |
| `GitHistory` | `GitAdapter`, `FakeHistory` |
| `RoadmapReader` | `RoadmapAdapter`, `FakeRoadmap` |
| `PlatformTool` | `NocodbTool`, `AppsmithTool`, `N8nTool`, `FakeTool` (`_Tool` is incomplete on purpose: its test asserts that it cannot be built) |
| `ReferenceSource` | `NocodbTool`, `Ids`, `NocoDB` |
| `RowStore` | `NocodbTool`, `FakeRows` |
| `Scanner` | `Gitleaks` (skipped where `gitleaks` is absent), `_NoScanner`, the test `Scanner` |

- `tests/portfolio_contracts.py` and `tests/platform_contracts.py` hold a plain class
  `<Port>Contract` with a fixture that raises `NotImplementedError`.
- `tests/test_portfolio_contracts.py` and `tests/test_platform_contracts.py` hold one class
  `Test<Implementation>(<Port>Contract)` per row above, importing the fakes from where they are.
  The real adapters run against the fake servers and folders their tests already build.
- Per port method the suite has one test of the kind of object returned, one per promise the port's
  docstring or comment states (sorted ids, "writes nothing", the count returned), and one per
  exception it names.
- Per port, one test: the suite's kind-of-object test of one method, run on a fake written in the
  test file that returns the wrong kind, marked `xfail(strict=True, raises=AssertionError)`.

Because: DEC-2. So: a stub that by design cannot keep one promise skips that promise's test, by a
comment naming D-6 above its class (`_NoScanner` finds nothing, so it never raises `Refused`). Not: a check
that finds a new fake; none failed yet.

### D-7 A stage is a pins pull request, then a cleaning pull request
DEC-4 and DEC-5 give the unit and the order, and DEC-3 asks that the pins are merged first. Each
stage of `tasks.md` from 2 to 24 runs in two passes: the pins of all its scripts (D-2) are one pull
request, merged; the cleaning and the delisting are the second. A stage with no test to add, and
the suite stages 10 and 12, have one. Alone in a stage: `check_test_integrity.py`, `worktree_claim.py`,
`check-handover.py`, `lead-automation.py`, `lead-precheck.py` (the merge command is a shell script,
not touched). `project-setup`'s other 21 scripts are cut into three stages, smaller than DEC-4
allows. The two hook scripts share stage 21. Because: a fault is traced to a small change. So: a
stage starts by checking that no open pull request edits its scripts (RISK-3); one that does waits.

### D-8 Scenarios are a document
`tests/features/own-code-shipped-scripts.feature` is new and names the test that proves each
scenario; no step definition is added (A-6, DEC-6). Because: no test here executes a feature file.
So: the no-go on feature files covers the existing ones.

## Algorithm / approach

Per stage: check D-7's start condition; D-2 per script, merged; D-3 per script; D-4 and the full gate. Every
step can be run again: the mutation run writes nothing to the repository, and a rerun of a cleaned
script finds nothing to change.

Worked example, `decide_action.py` (3 Ruff findings, 4 type errors). `C901` reports `decide` at line
20, so its body is listed, with line 33 (`PLR2004`) inside it. The run leaves survivors on lines 26,
30, 33 and 42 of that body and on nine lines of `main`. The four get tests first, for instance one
that fails when `"attempts"` on line 33 becomes `""`; the nine lie on no listed line and get none.
Then `decide` is split and `"attempts"` named, and the rerun is clean. `BLE001` on line 56 is held.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | The same call of a shipped script gives the same exit code, output and written files as at the start of its stage | history | holds: a magic value gets a name; breaks: a message is reworded | create: none; update: a cleaning task; replace: none; delete: none; bulk or import: Ruff's automatic fixes; internal: none | service: the script's command | update and bulk: the script's tests with D-2's, and D-3 step 4's rerun |
| INV-2 | A shipped script imports from outside the standard library what it imported at the start, and nothing else | state | holds: `from typing import Final`; breaks: `pydantic` in a scaffold check | create: none; update: a cleaning task; replace: none; delete: none; bulk or import: none; internal: none | service: the script's file | update: `tests/test_shipped_scripts_unchanged.py::test_third_party_imports` |
| INV-3 | Each of the 70 files keeps its path, name and command line | state | holds: a function is renamed inside the file; breaks: `check_records.py` is split in two, or an option is renamed | create: none; update: a cleaning task that touches how arguments are read; replace: a file split or merged; delete: a file removed; bulk or import: none; internal: none | service: the script's file | update: the command-line test of D-2 step 3, which every script has; replace and delete: `tests/test_shipped_scripts_unchanged.py::test_paths` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A finding has no fix that keeps behaviour | the builder's fix changes a message, an exit code or a caught exception | hold it (D-5); the stage goes on |
| The mutation run cannot run on a script (a template with `<<PACKAGE>>`, a red baseline) | `fermut` exits non-zero or reports no mutant | pin by `own-code-repository-tools` DEC-4: run the tests under `coverage`, and each line to change that no test runs gets a test first; after the cleaning the same tests pass unchanged and every changed line is run; `evidence/pinning.md` says so |
| A scaffold check changed and the setup manifest is stale | `tests/test_setup_manifest.py` | the Delist task runs `make bundles` before `make validate` |
| A run takes over 60 minutes | wall clock | rerun in shards (`--shard i/n`); still over: stop the stage and report |
| A survivor remains on a changed line after cleaning | D-3 step 4 | set the cleaning aside, write the test on the unchanged script, clean again |
| A characterising test fails on the unchanged script | D-2 step 4 | the test is wrong; rewrite it. Never change the script to fit it |
| An existing test fails after cleaning | the suite | the cleaning changed behaviour: undo that fix; a changed expected value is refused |
| A bug is found in a script | reading | open an issue; the bug stays |
| An open pull request edits a script of the stage | `gh pr list` at the stage's start | the script waits; the stage runs without it and it stays listed |
| An assumption of the table fails | task 1.1 | stop; revise the PLAN or re-shape; nothing is cleaned first |
| The unattended run of the demo differs | task 25.2 | revert the last unattended stage's cleaning pull request (its pins stay), then find the cause |

## Risks / Trade-offs

- **RISK-1** to **RISK-5**: `inputs/qa.md`. RISK-1 is met by D-2, D-3, D-7 and task 25.2; RISK-2 by
  the changelog tasks; RISK-3 by D-7's start check; RISK-4 by D-3 step 3; RISK-5 by task 1.1.
- **RISK-6** The mutation tool reports survivors nobody can observe, and a builder waives real ones
  as such. Likely, medium. Mitigation: each waiver is a line of `evidence/pinning.md` that the
  reviewer reads; task 1.2 measures how many there are on two scripts first.
- **RISK-7** Held findings (D-5) keep files on the Ruff list, so the measure "0" is not reached
  without the owner's word. Certain if A-3 holds, low. Decided at the closing round.
- **RISK-8** This PLAN is older than the code it plans. Certain, medium. Mitigation: task 1.1 and
  the assumptions table.
- **RISK-9** Strict typing is twice the Ruff work (1,148 errors against 601 findings). Possible that
  it outgrows LARGE. Mitigation: the EPIC's cut line, the helpers of stages 2 to 9, decided by the
  owner at the closing round.

## Open Questions

None for the builder. The owner's are in `inputs/closing-round.md`.
