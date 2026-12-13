## MODIFIED Requirements

### Requirement: The loop scales with the appetite
The loop of a stage SHALL be Prepare, Build, Challenge, Decide and fix, Check, Merge, and the
Challenge and Check steps SHALL scale with the EPIC's appetite as the review set of the
epic-delivery workflow file in `epic-delivery` states for each appetite: every stage of every
appetite one run `correctness`+`design`; from LARGE up, no run for a small stage that is not the
last build stage, has no recorded risk, touches no security surface and adds at most the file's
`small_stage.max_added_lines` lines outside tests and docs, the lead writing the count in the PR
body; from MEDIUM up, the last build stage the epic-end set in its place: `correctness` and
`design` as two runs over the last stage's own diff, every file listed by at least two of the
EPIC's pull requests, the open last-stage one included, the full diff of the stages whose review
was skipped, the changed docs and the spec deltas, with the accepted findings of earlier stages. A
security surface is a diff that touches access control, input parsing at a trust boundary,
secrets, a subprocess, or serving files; the lead SHALL judge it in Prepare of every stage and
record the answer in one line of the PR body. On a security surface the adversarial tester SHALL
run, briefed with the security checklist of the `security` lens's region. From LARGE up, when a
risk is recorded for the stage, that is a `RISK-` row of the PLAN that names the stage or its files,
or a decision the lead records in Prepare, the deep review SHALL run in place of the stage's set:
`correctness`, `design` and `security`, with the UX lens when screens changed. A grouped run SHALL
report its findings per lens id. The checker and the cold reader SHALL be one subagent when the
stage changed no how-to page, and two when it did; a stage without a review run SHALL keep its
checker. The adversarial tester SHALL be opt-in: none at TINY and SMALL, and at MEDIUM and above
only when its condition holds, a security surface being one. That file SHALL be the only statement
of which review set each appetite gets; `epic-delivery`, its references, `meaningfy-code-review`,
`guardrails` and the docs SHALL point to it, and worked examples and tests MAY illustrate it (DEC-3,
D-4; delivery-economy DEC-14, DEC-16 to DEC-18, D-5).

#### Scenario: A SMALL EPIC
- **WHEN** a SMALL EPIC's stage is built
- **THEN** one run through `correctness` and `design` reviews it, and no checker or tester is dispatched

#### Scenario: A MEDIUM stage with no recorded risk
- **WHEN** a MEDIUM stage that is not the last build stage, adds 400 lines and changed no how-to page is built, and no risk is recorded for it
- **THEN** one run `correctness`+`design` reviews it, reporting per lens id, followed by one checker that also reads as the cold reader

#### Scenario: A small stage of a large EPIC
- **WHEN** a stage of a VERY LARGE EPIC that is not its last adds 90 lines outside tests and docs, with no recorded risk and no security surface
- **THEN** no review run is dispatched, the PR body says "review: skipped (small stage)" with the count, and the checker runs

#### Scenario: A small stage on a security surface
- **WHEN** a stage of a LARGE EPIC adds 40 lines that change an access check
- **THEN** the stage gets its `correctness`+`design` run and the tester, briefed with the security checklist

#### Scenario: A MEDIUM stage with a recorded risk
- **WHEN** a `RISK-` row of the PLAN names a MEDIUM stage's files
- **THEN** the stage keeps its set, and the brief names the risk as a focus; the deep review applies from LARGE up only

#### Scenario: The last build stage of an EPIC
- **WHEN** the last build stage of a LARGE EPIC of three stages is built with no recorded risk, and stages 1 and 3 both changed `services/orders.py`
- **THEN** two runs, `correctness` and `design`, review stage 3's own diff, `services/orders.py`, the changed docs, the spec deltas and any skipped stage, no per-stage run is added, and the PR body lists the input

#### Scenario: A security surface at any stage
- **WHEN** stage 1 of a LARGE EPIC parses uploaded files, with no recorded risk
- **THEN** the PR body says "security surface: yes" with the reason, the tester runs with the security checklist and writes its attacks as tests, and no `security` lens run is dispatched

#### Scenario: A one-stage EPIC
- **WHEN** a MEDIUM EPIC has one build stage
- **THEN** the epic-end set reviews its whole diff, since no stage's review saw it

#### Scenario: A LARGE EPIC with screens
- **WHEN** a stage of a LARGE EPIC that changed screens is built with a recorded risk
- **THEN** the three runs `correctness`, `design` and `security` and the UX lens review it, the tester on its condition, followed by the checker

#### Scenario: A recorded risk on the last build stage
- **WHEN** the last build stage of a LARGE EPIC has a recorded risk
- **THEN** the three runs of the deep review cover the epic-end input and no epic-end set is added

#### Scenario: An EPIC that stops early
- **WHEN** the developer ends an EPIC after stage 2 of 3, and stage 2 had only its `correctness`+`design` run
- **THEN** the epic-end set runs over the merged stages before the acceptance demo, and an accepted finding is fixed in one pass on its own pull request

#### Scenario: No small-stage allowance below LARGE
- **WHEN** a MEDIUM stage that is not the last adds 40 lines with no recorded risk
- **THEN** its one `correctness`+`design` run reviews it; the skip applies from LARGE up only

#### Scenario: A stage that changed a how-to page
- **WHEN** a stage of any appetite above SMALL changed a how-to page
- **THEN** the checker and the cold reader run as two separate subagents

#### Scenario: The scaling has one source
- **WHEN** a contributor looks up the review set of a MEDIUM EPIC in `epic-delivery`
- **THEN** the skill points to the workflow file, which states the run per stage, the epic-end set and the deep review, and no table in the skill repeats it

### Requirement: Builders own their quality
A builder SHALL work test-first and SHALL report each gate run with its command, exit code, test
counts and duration. While working it SHALL run only narrow checks: the edited test file and lint,
never a lane or a folder. Before reporting, a builder in its own worktree (alone, or after other builders) SHALL run the project's
task gate once. That gate is, by default, the tests the change selects plus the non-test checks.
Without a selection, it is the test files the task edited or added plus the non-test checks,
unless the project's `AGENTS.md` names another gate. A builder that runs in parallel with other
builders in one worktree SHALL run its narrow checks and the non-test checks only. It SHALL report, and not fix, a
red check on a file outside its scope. The builder's task-gate report SHALL be its verification;
it SHALL NOT run the gate a second time to prove the claim.

The lead SHALL read the diff and the report, and SHALL name a trigger in the commit body for every
check it runs:
- **T1**, a report incomplete or contradicting the diff: the lead returns the report for the
  missing field or log path, and re-runs tests only when the log is missing or contradicts the
  diff in a way that changes the outcome. Non-test checks may be re-run.
- **T2**, parallel builders touched a shared file: the lead runs only the tests that file selects.
- **T3**: the full gates after the fix pass, unless the repository's merge policy makes CI that
  run (`merge-policy` spec).

The lead SHALL give its own worktree and a normal task gate to the riskiest task named in Prepare,
and to a task it records as needing early feedback. Applying the principle *A check runs only when
its result is uncertain* (`test-strategy`) (lean-delivery DEC-4; epic-delivery-test-gates DEC-3 to
DEC-8; delivery-economy DEC-9).

#### Scenario: A complete report
- **WHEN** a builder's report names every gate run with its fields and agrees with the diff
- **THEN** the lead commits the task without running any check

#### Scenario: A report that contradicts the diff
- **WHEN** the diff adds two tests and the reported count is unchanged
- **THEN** the lead returns the report and re-runs the tests, because the outcome is in doubt, and the commit body names T1

#### Scenario: A formatting-only fix after a green gate
- **WHEN** a builder's report shows a green task gate with its log, followed by a one-space formatting fix
- **THEN** the lead re-runs at most the non-test checks and runs no test

#### Scenario: Parallel builders touched a shared file
- **WHEN** two builders' diffs both change `tests/conftest.py`
- **THEN** the lead runs only the tests that file selects, not the task gate, and the commit body names T2

#### Scenario: Builders in a shared worktree
- **WHEN** four builders share one worktree and one of them edits the root `conftest.py`
- **THEN** no builder runs a test gate, each runs its narrow and non-test checks, and the stage's tests run once in the lead's full gates at Challenge

#### Scenario: A red check on another builder's file
- **WHEN** a builder in a shared worktree sees lint fail on a file outside its task
- **THEN** it reports the failure, does not edit the file, and its report is not blocked

#### Scenario: A project with no selection
- **WHEN** a project has no change-based selection and its `AGENTS.md` names no task gate
- **THEN** a builder's task gate runs the test files the task edited or added plus the non-test checks

### Requirement: Each check runs once, at its moment, with one owner
`epic-delivery` SHALL list every check of a delivery in one table with its moment and its owner.
The full gates SHALL run once before the pull request and once after the one fix pass; under
`merge-on: ci` with `ci-lanes: all` CI on the head commit SHALL be the second run (`merge-policy`
spec). Before
that the lead SHALL rely on the builders' task gates, and the fix pass SHALL re-run only the narrow
checks and the tests it touched, a failing test re-run until green. The lead SHALL run GitNexus at
two points of a stage: at stage start, `analyze` once and then `impact` on each task's symbols,
pasting the result (at most ten lines per task) into that task's brief; before the stage commit,
`analyze`, `detect_changes` and `impact` once. Builders and reviewers SHALL run no GitNexus tool;
the `design` lens SHALL take blast radius from the brief. A further run is allowed when a task's scope
moves, never per edit or per lens. A reviewer SHALL read the stage's gate report and SHALL NOT
re-run the suite. No workflow phase SHALL repeat a check of the stage loop (DEC-4, DEC-11, D-7;
delivery-economy DEC-9, D-3).

#### Scenario: One fix after review
- **WHEN** the fix pass turns one test red and then green
- **THEN** only that test and the narrow checks are re-run, the full gates run once, then CI

#### Scenario: One fix where CI runs every lane
- **WHEN** the fix pass ends in a repository with `merge-on: ci` and `ci-lanes: all`
- **THEN** the touched tests and the non-test checks run locally and CI on the head commit is the full run

#### Scenario: Impact and change check
- **WHEN** the lead prepares a stage with three tasks and later commits it
- **THEN** at start it runs `analyze` once and `impact` three times, each brief carrying its task's impact in at most ten lines; before the commit it runs `analyze`, `detect_changes` and `impact` once

#### Scenario: A builder wants the blast radius
- **WHEN** a builder needs the impact of a symbol it changes
- **THEN** it reads it from the brief and calls no GitNexus tool

### Requirement: Findings pass a severity floor and a stage has one fix pass
A review finding SHALL become a fix only when it is Critical on the scale of `meaningfy-code-review`,
unless the developer chose the option **fix every finding** for the EPIC.
Findings under the floor SHALL be rejected with the reason "under the floor" and listed, one line
each, in one follow-up issue per EPIC, which `## Delivery decisions` in `design.md` links; the pull
request body SHALL give their number. The lead SHALL open or extend that issue under the same
approval as the pull request; where no issue can be opened, the list SHALL stay under
`## Delivery decisions`. Under the option *fix every finding*, recorded as a `D-n` when the developer
states it, every finding the lead accepts as a defect or an improvement SHALL be fixed in the
stage's one fix pass, the reviewers' briefs SHALL say that the report cap is lifted, and a finding
the lead rejects SHALL be listed with its reason. A lead MAY re-label a finding Critical with a
recorded reason; the label, not the lens, decides, and the checker SHALL judge each re-label, a
disagreement going to the developer. A tester's test that failed on its first run for a finding
under the floor SHALL be deleted with the reason "under the floor". A stage SHALL have one fix
pass: the accepted findings fixed in one batch, then the full gates once and CI, or CI alone where
the merge policy makes it the full run. The fix pass SHALL
be one fixer whose brief carries `max_red_runs` (the PLAN MAY set it; default 3) and "one pass"; at
the bound the fixer SHALL stop and return the base report with `result: blocked`, the failing check
verbatim in one line, its hypothesis and what it tried in at most five lines. The lead SHALL then
choose one of two options: a fresh fixer briefed with that report, or one question round to the
developer with a recommendation per question; a third fixer SHALL NOT be dispatched on the same
finding. An item the checker finds unmet, and a finding that arrives after the fix pass, SHALL go
to the developer in the question format with a recommendation and SHALL NOT start a second fix
pass; the one exception is the developer's word to fix it now, by one fixer and one full-gates run.
A red CI run or a refused merge SHALL NOT be a review round: only that failure is fixed and no new
finding is accepted (DEC-4, DEC-12, D-5; delivery-economy DEC-7, D-7).

#### Scenario: A Warning is rejected
- **WHEN** a reviewer reports a Warning
- **THEN** the lead rejects it as "under the floor", lists it in the EPIC's follow-up issue, which `design.md` links under `## Delivery decisions`, and the PR body gives the number of such findings

#### Scenario: The second stage has Warnings too
- **WHEN** stage 2 rejects three findings and stage 1 already opened the follow-up issue
- **THEN** the three lines are added to that issue and no second issue is opened

#### Scenario: No issue can be opened
- **WHEN** the repository has no issue tracker the lead may write to
- **THEN** the lines stay in `design.md` under `## Delivery decisions`

#### Scenario: The developer chose to fix every finding
- **WHEN** the developer says before stage 1 "fix every finding in this EPIC" and a review returns one Critical and eight Warnings, of which the lead accepts seven
- **THEN** a `D-n` records the option, the Critical and the seven Warnings are fixed in the one fix pass, the eighth is listed with its reason, and no second pass starts

#### Scenario: A Warning re-labelled
- **WHEN** the lead judges a Warning to be Critical
- **THEN** it re-labels it with a recorded reason and the finding is fixed in the one pass

#### Scenario: A tester test under the floor
- **WHEN** an adversarial test failed on its first run for a finding under the floor
- **THEN** the test is deleted with the reason "under the floor"

#### Scenario: The fixer reaches the bound
- **WHEN** a fixer's third gate run is red and the brief set no `max_red_runs`
- **THEN** it stops, and its report ends `result: blocked` with the failing check in one line, its hypothesis and what it tried in five lines at most

#### Scenario: A fresh fixer is also blocked
- **WHEN** the fresh fixer briefed with a `blocked` report returns `blocked` again
- **THEN** the lead asks the developer in one question round with a recommendation and dispatches no third fixer

#### Scenario: The checker finds an unmet item
- **WHEN** the checker finds an item of the fix pass unmet
- **THEN** the lead sends it to the developer in the question format with a recommendation, and starts no second fix pass

#### Scenario: The checker disagrees with a re-label
- **WHEN** the checker does not agree that a re-labelled Warning is Critical
- **THEN** the lead sends the re-label to the developer and the floor stands until the developer decides

#### Scenario: A late tester finding
- **WHEN** the tester's report arrives after the fix pass
- **THEN** its findings go to the developer as an unmet item does, and no second fix pass starts

#### Scenario: A red CI run
- **WHEN** CI is red after the fix pass or the merge is refused
- **THEN** only that failure is fixed, the hand-over note is re-committed last, and no new review finding is accepted

### Requirement: A pull request is watched and merged by one command
The Merge step SHALL hand the wait to one background command, awaited by its completion notice only
and stated once, in `epic-delivery`'s stage loop. Under `merge-on: ci` the command SHALL, in this
order: read the head commit of the pull request; wait for every workflow run of that commit; wait
for the pull request's checks; confirm that the commit has at least one run and that every run ended
in success, skipped or neutral; confirm that the pull request lists at least one check and that
every check passed or was skipped; and merge only that commit (`--match-head-commit`). A script of the
skill MAY do the waits and confirmations; the merge SHALL stay visible in the command. The
confirmations SHALL stand between the waits and the merge, because `gh pr checks
--watch` exits 0 when a newer push cancels the run before the new run reports (#283), a pipe
after the watch (`| tail`) hides its non-zero exit when no check is registered yet (#337), and the
pull request's checks can miss a queued workflow run (#407). Under `merge-on: local-gates` the
command is the one the `merge-policy` spec describes and no CI wait runs. At step 6 only, after the hand-over note is committed and the approval (or the grant) is
given, and where the repository has required checks, `gh pr merge <n> --auto --merge
--delete-branch` MAY run in its place, so that the platform merges when the checks pass. The
`--auto` form SHALL NOT run when the pull request opens. The lead SHALL NOT re-read a running
task's output. On a non-zero exit the lead SHALL first run `gh pr view <n> --json
state,mergeStateStatus`, `gh pr checks <n>` and `gh run list --commit <sha>` to tell a red check, a check or run not yet registered or
still running, a refused merge and a merge already done. The merge method SHALL follow the
repository's own. Without the developer's grant for the EPIC, the developer SHALL approve the
merge before the command runs (lean-delivery D-23). A fix after a red check SHALL be committed
before the hand-over note, the note re-committed as the last commit, and the command run again
(lean-delivery DEC-6, D-7, D-24; issues #283, #337, #407; delivery-economy DEC-9, D-2).

#### Scenario: Green checks
- **WHEN** at step 6 the hand-over note is committed, the approval or grant is given, and the repository has required checks
- **THEN** the lead runs `gh pr merge <n> --auto --merge --delete-branch` once, in place of the watch-and-merge command, and the platform merges and deletes the branch when the checks pass

#### Scenario: No auto-merge
- **WHEN** the repository has no auto-merge and the head commit lists its first workflow run
- **THEN** the lead starts the one background watch-and-merge command and its notice is the only wait

#### Scenario: A running watch
- **WHEN** the background command is still running
- **THEN** the lead reads none of its output until the completion notice arrives

#### Scenario: No check registered yet
- **WHEN** the command starts before the head commit lists any workflow run or the pull request any check
- **THEN** the command looks once more after a minute; when there is still none, nothing is merged, it exits non-zero, and the lead starts it again, at most three times before asking the developer

#### Scenario: A queued workflow beside a passing third-party check
- **WHEN** the pull request lists one passing secret-scanner check and the head commit's CI workflow is still queued
- **THEN** the command waits for that run and merges only when it succeeded

#### Scenario: A run cancelled by a newer push
- **WHEN** the hand-over note is pushed while CI runs, the first run is cancelled and the watch exits 0 before the new run reports
- **THEN** the command finds the cancelled run or the changed head commit, nothing is merged, and the command exits non-zero

#### Scenario: No merge authority granted
- **WHEN** the developer has granted no merge authority for the EPIC
- **THEN** the lead asks the developer to approve the merge before either command runs

#### Scenario: A red check
- **WHEN** a check fails
- **THEN** nothing is merged and the lead reads the pull request's state and the failing check

#### Scenario: A fix after a red check
- **WHEN** a check fails and that failure is fixed
- **THEN** the fix is committed, the hand-over note is re-committed as the last commit, and the command runs again
