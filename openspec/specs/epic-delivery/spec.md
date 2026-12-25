# epic-delivery Specification

## Purpose
How a gated PLAN is delivered by a lean agent team: the main session leads and alone talks to the
developer, the loop of a stage scales with the EPIC's appetite, people validate once per EPIC, and a
library gap is handled by who owns the library.
## Requirements
### Requirement: One lead talks to the developer
In an epic session the main session SHALL act as the lead: it alone SHALL talk to the developer,
write briefs, read each diff, commit, keep the spine and docs current and archive the change. A
member subagent SHALL NOT ask the developer, commit or file an issue; it SHALL report to the lead
(DEC-1, DEC-5). The lead SHALL ask in the question format of `live-conversation` (its DEC-2).

#### Scenario: A member needs a decision
- **WHEN** a builder meets an open decision during its task
- **THEN** it reports the question to the lead and does not ask the developer
- **AND** the lead asks the developer in the question format of `live-conversation`

#### Scenario: Several open questions
- **WHEN** the lead holds three open questions, none depending on another's answer
- **THEN** it asks them in one round

### Requirement: The loop scales with the appetite
The loop of a stage SHALL be Prepare, Build, Challenge, Decide and fix, Check, Merge.

#### Scenario: A SMALL EPIC
- **WHEN** a SMALL EPIC's stage is built
- **THEN** one run through `correctness` and `design` reviews it, and no verifier or tester is dispatched

### Requirement: The review set scales with the appetite
The Challenge and Check steps SHALL scale with the EPIC's appetite as the review set of the
epic-delivery workflow file in `epic-delivery` states for each appetite: every stage of every
appetite one run `correctness`+`design`; from LARGE up, no run for a small stage that is not the
last build stage, has no recorded risk, touches no security surface and adds at most the file's
`small_stage.max_added_lines` lines, the lead writing the count in the PR body.

#### Scenario: No small-stage allowance below LARGE
- **WHEN** a MEDIUM stage that is not the last adds 40 lines with no recorded risk
- **THEN** its one `correctness`+`design` run reviews it; the skip applies from LARGE up only

#### Scenario: A MEDIUM stage with no recorded risk
- **WHEN** a MEDIUM stage that is not the last build stage, adds 400 lines and changed no how-to page is built, and no risk is recorded for it
- **THEN** one run `correctness`+`design` reviews it, reporting per lens id, followed by one verifier that also reads as the cold reader

### Requirement: The added-line count of a small stage
The added-line count that decides whether a stage is small SHALL be every added line outside the
top-level folders the epic-delivery workflow file's `small_stage.exclude` lists (`tests/`
and `docs/` in the default file), whatever the file type, Markdown included, and the navigator
SHALL count the same lines.

#### Scenario: A small stage of a large EPIC
- **WHEN** a stage of a VERY LARGE EPIC that is not its last adds 90 lines outside tests and docs, with no recorded risk and no security surface
- **THEN** no review run is dispatched, the PR body says "review: skipped (small stage)" with the count, and the verifier runs and also reads the stage diff

#### Scenario: A large stage of Markdown
- **WHEN** a stage of a LARGE EPIC that is not its last adds 1,044 lines of Markdown under `skills/`, with no recorded risk and no security surface
- **THEN** the count is 1,044, the stage is not small, and it gets its `correctness`+`design` run

### Requirement: The epic-end set of the last build stage
For each appetite, the review set of the epic-delivery workflow file SHALL also state: from MEDIUM up, the last build stage gets the epic-end set in place of the
per-stage run: `correctness` and `design` as two runs over the last stage's own diff, every file listed by at least two of the
EPIC's pull requests, the open last-stage one included, the full diff of the stages whose review
was skipped, the changed docs and the spec deltas, with the accepted findings of earlier stages.

#### Scenario: The last build stage of an EPIC
- **WHEN** the last build stage of a LARGE EPIC of three stages is built with no recorded risk, and stages 1 and 3 both changed `services/orders.py`
- **THEN** two runs, `correctness` and `design`, review stage 3's own diff, `services/orders.py`, the changed docs, the spec deltas and any skipped stage, no per-stage run is added, and the PR body lists the input

#### Scenario: A one-stage EPIC
- **WHEN** a MEDIUM EPIC has one build stage
- **THEN** the epic-end set reviews its whole diff, since no stage's review saw it

#### Scenario: An EPIC that stops early
- **WHEN** the developer ends an EPIC after stage 2 of 3, and stage 2 had only its `correctness`+`design` run
- **THEN** the epic-end set runs over the merged stages before the acceptance demo, and an accepted finding is fixed in one pass on its own pull request

### Requirement: A narrow verifier reads after the fix pass
(stage 2) From MEDIUM up a narrow verifier SHALL read the stage
after the fix pass: only the fix diff, the accepted findings and the brief items, and no full
re-read of the stage diff; the `correctness` lens SHALL carry traceability, each brief item,
decision and spec scenario of the stage having a change and a test, so that the verifier needs no
full read (DEC-8, D-7, D-8). Where a stage's review run is skipped, no lens carried traceability and
the verifier SHALL also read the stage diff.

#### Scenario: The verifier reads narrowly (stage 2)
- **WHEN** a MEDIUM stage's fix pass changed 30 lines and the review run accepted two findings
- **THEN** the verifier reads the 30-line fix diff, the two accepted findings and the brief items, and not the stage's full diff

#### Scenario: Traceability sits in the correctness lens (stage 2)
- **WHEN** a brief item of a MEDIUM stage has no change or no test in the diff
- **THEN** the `correctness` run reports it as a finding, and the verifier does not re-read the stage to find it

### Requirement: Late Criticals and the tester on a security surface
A Critical accepted after the check SHALL get its `role=late` result line from the lead when it is accepted. On a security surface
the adversarial tester SHALL run, briefed with the security checklist of the `security` lens's
region.

#### Scenario: A small stage on a security surface
- **WHEN** a stage of a LARGE EPIC adds 40 lines that change an access check
- **THEN** the stage gets its `correctness`+`design` run and the tester, briefed with the security checklist

### Requirement: The lead judges the security surface at every stage
A security surface is a diff that touches access control, input parsing at a trust boundary, secrets, a subprocess, or serving files; the lead SHALL judge it in Prepare of every stage and
record the answer in one line of the PR body.

#### Scenario: A security surface at any stage
- **WHEN** stage 1 of a LARGE EPIC parses uploaded files, with no recorded risk
- **THEN** the PR body says "security surface: yes" with the reason, the tester runs with the security checklist and writes its attacks as tests, and no `security` lens run is dispatched

### Requirement: The verifier checks the security line and the late lines
The verifier SHALL test the security line of the PR body against the diff and the definition of a
security surface; on "yes" it SHALL also check that a tester result line exists; a wrong or
missing line, or "yes" with no tester line, SHALL be an unmet item, and the tester SHALL then run
before the merge. The verifier SHALL also check that each Critical of the tester or CI accepted
before the check has its `role=late` result line; a missing one SHALL be an unmet item.

#### Scenario: The checker confirms the security line
- **WHEN** the PR body says "security surface: yes", the diff changes an access check, and a tester result line exists
- **THEN** the verifier marks the line met

#### Scenario: A wrong or missing security line
- **WHEN** the PR body says "security surface: no" for a diff that parses uploaded files, or says "yes" with no tester result line
- **THEN** the verifier reports an unmet item, and the tester runs before the merge

#### Scenario: A late Critical with no line
- **WHEN** the lead accepted a Critical from the tester and the PR body's `Results` holds no `role=late` line for it
- **THEN** the verifier reports an unmet item, and the lead adds the line before the merge

### Requirement: A recorded risk brings the deep review
From LARGE up, when a risk is recorded for the stage, that is a `RISK-` row of the PLAN that names the stage or its files, or a decision the lead records in Prepare, the deep review SHALL run
in place of the stage's set: `correctness`, `design` and `security`, with the UX lens when screens
changed. A grouped run SHALL report its findings per lens id.

#### Scenario: A LARGE EPIC with screens
- **WHEN** a stage of a LARGE EPIC that changed screens is built with a recorded risk
- **THEN** the three runs `correctness`, `design` and `security` and the UX lens review it, the tester on its condition, followed by the verifier

#### Scenario: A recorded risk on the last build stage
- **WHEN** the last build stage of a LARGE EPIC has a recorded risk
- **THEN** the three runs of the deep review cover the epic-end input and no epic-end set is added

#### Scenario: A MEDIUM stage with a recorded risk
- **WHEN** a `RISK-` row of the PLAN names a MEDIUM stage's files
- **THEN** the stage keeps its set, and the brief names the risk as a focus; the deep review applies from LARGE up only

### Requirement: The verifier, the cold reader and the opt-in tester
The verifier and the cold reader SHALL
be one subagent when the stage changed no how-to page, and two when it did; a stage without a review
run SHALL keep its verifier. The adversarial tester SHALL be opt-in: none at TINY and SMALL, and at
MEDIUM and above only when its condition holds, a security surface being one.

#### Scenario: A stage that changed a how-to page
- **WHEN** a stage of any appetite above SMALL changed a how-to page
- **THEN** the verifier and the cold reader run as two separate subagents

### Requirement: The workflow file is the one statement of the review sets
The epic-delivery workflow file SHALL be the only statement of which review set each appetite gets; `epic-delivery`, its references,
`meaningfy-code-review`, `guardrails` and the docs SHALL point to it, and worked examples and tests
MAY illustrate it (review-restructure DEC-2, DEC-4 to DEC-6, D-2, D-3, D-8; delivery-economy DEC-14,
DEC-16 to DEC-18, D-5; stage-sessions DEC-8).

#### Scenario: The scaling has one source
- **WHEN** a contributor looks up the review set of a MEDIUM EPIC in `epic-delivery`
- **THEN** the skill points to the workflow file, which states the run per stage, the epic-end set and the deep review, and no table in the skill repeats it

### Requirement: People validate once per EPIC
The developer SHALL NOT be asked to sign off the scenarios: the developer's test-scenario interview
while planning, the traceability check and the acceptance demo validate them. The acceptance demo SHALL be offered once per
EPIC that delivers or changes a use case, after its last build stage and before the docs stage and
the archive. Below LARGE the developer MAY skip it, and the skip (who, why, date) SHALL be recorded in `evidence/acceptance.md`; at LARGE,
VERY LARGE and HUGE it SHALL run.

#### Scenario: Acceptance after the last stage
- **WHEN** the last build stage of a LARGE EPIC that delivers a use case is merged
- **THEN** the lead demonstrates it against the success measure and records the developer's verdict in `evidence/acceptance.md` before the docs stage and the archive

#### Scenario: A SMALL EPIC's demo is skipped
- **WHEN** the developer skips the demo of a SMALL EPIC that changed a use case
- **THEN** `evidence/acceptance.md` records who skipped it, why and when, and the lead archives

### Requirement: No agent marks a validation step done
Agents SHALL NOT mark a validation step as done on the
developer's behalf. The demo is provisional until its first run is recorded; the validation review
stays provisional until an iteration ends (lean-delivery DEC-8; review-restructure DD-5).

#### Scenario: An agent leaves a validation step open
- **WHEN** the developer has not done a validation step
- **THEN** no agent marks it as done

### Requirement: Dependencies are handled by ownership
A shortcoming in one of our libraries SHALL stop the affected task, be reported upstream as an
issue and SHALL NOT be worked around. A shortcoming in an external library SHALL be resolved by a
decision recorded in `design.md` among contributing upstream, forking and releasing from the
Meaningfy GitHub, or a local workaround isolated in one adapter with a removal issue.

#### Scenario: Our library lacks a capability
- **WHEN** a builder finds that a Meaningfy library lacks a needed capability
- **THEN** the task is marked blocked by the upstream issue and no workaround is written

### Requirement: Who chooses the remedy of a dependency gap
A choice of remedy for a dependency gap that is known at planning SHALL be the developer's, in planning's closing round; one met in building SHALL take the
lead's recommendation as a `D-n` with its undo, except that a new dependency, a fork or a
contribution to the foreign project is a scope change and SHALL be asked (DEC-8; flow-delivery DEC-5, D-5).

#### Scenario: An external library lacks a capability
- **WHEN** an external library lacks a needed capability and the planner knows it
- **THEN** the three options with a recommendation go into planning's closing round, and the developer chooses

#### Scenario: An external library gap met in building
- **WHEN** a builder meets an external library gap that a workaround in one adapter solves
- **THEN** the lead records the options and its recommendation in `design.md` as a `D-n` with its undo and the removal issue, before any code, and asks nobody

#### Scenario: A gap that needs a fork
- **WHEN** the only fix for an external library gap is a fork in the Meaningfy GitHub
- **THEN** the lead asks the developer, as for a scope change

### Requirement: The delivery workflow is data
`epic-delivery` SHALL host the epic-delivery workflow file, with its brownfield variant (apply,
accept, archive): the phases ready, apply, accept and archive, each phase's owning skill, the skills expected to run, the gates,
the review set per appetite and how reviewers, checkers and testers are recognised.

#### Scenario: Acceptance is a phase
- **WHEN** every task of a change is ticked
- **THEN** the band shows `accept`, and the phase's gate passes when `evidence/acceptance.md` is written

### Requirement: The workflow file names its gate and cites skills
The full-gates gate of the epic-delivery workflow file SHALL be named `full-gates` and SHALL match
the target `project-setup` scaffolds; a repository SHALL set its own command through `extends`. The
workflow file SHALL cite skills by name (DEC-1, DEC-13;
lean-delivery DEC-13, DEC-16). The file SHALL be the single source of the review set per appetite.

#### Scenario: The review set the band checks
- **WHEN** navigator checks a SMALL EPIC's reviewer count
- **THEN** it reads the count from the epic-delivery workflow file in `epic-delivery`

### Requirement: Builders own their quality
A builder SHALL work test-first and SHALL report each gate run with its command, exit code, test
counts and duration. While working it SHALL run only narrow checks: the edited test file and lint,
never a lane or a folder.

#### Scenario: A builder at work
- **WHEN** a builder is still working on its task
- **THEN** it runs the edited test file and lint, and no lane or folder

### Requirement: A builder runs the task gate once before reporting
Before reporting, a builder in its own worktree (alone, or after other builders) SHALL run the project's
task gate once. That gate is, by default, the tests the change selects plus the non-test checks.
Without a selection, it is the test files the task edited or added plus the non-test checks,
unless the project's `AGENTS.md` names another gate.

#### Scenario: A project with no selection
- **WHEN** a project has no change-based selection and its `AGENTS.md` names no task gate
- **THEN** a builder's task gate runs the test files the task edited or added plus the non-test checks

### Requirement: Builders in a shared worktree run narrow checks only
A builder that runs in parallel with other builders in one worktree SHALL run its narrow checks and the non-test checks only. It SHALL report, and not fix, a
red check on a file outside its scope. The builder's task-gate report SHALL be its verification;
it SHALL NOT run the gate a second time to prove the claim.

#### Scenario: Builders in a shared worktree
- **WHEN** four builders share one worktree and one of them edits the root `conftest.py`
- **THEN** no builder runs a test gate, each runs its narrow and non-test checks, and the stage's tests run once in the lead's full gates at Challenge

#### Scenario: A red check on another builder's file
- **WHEN** a builder in a shared worktree sees lint fail on a file outside its task
- **THEN** it reports the failure, does not edit the file, and its report is not blocked

### Requirement: The lead names a trigger for each check it runs
The lead SHALL read the diff and the report, and SHALL name a trigger in the commit body for every check it runs, one of three; the first is:
- **T1**, a report incomplete or contradicting the diff: the lead returns the report for the
  missing field or log path, and re-runs tests only when the log is missing or contradicts the
  diff in a way that changes the outcome. Non-test checks may be re-run.

#### Scenario: A complete report
- **WHEN** a builder's report names every gate run with its fields and agrees with the diff
- **THEN** the lead commits the task without running any check

#### Scenario: A report that contradicts the diff
- **WHEN** the diff adds two tests and the reported count is unchanged
- **THEN** the lead returns the report and re-runs the tests, because the outcome is in doubt, and the commit body names T1

#### Scenario: A formatting-only fix after a green gate
- **WHEN** a builder's report shows a green task gate with its log, followed by a one-space formatting fix
- **THEN** the lead re-runs at most the non-test checks and runs no test

### Requirement: The triggers for shared files and the full gates
The lead SHALL name a trigger in the commit body for every check it runs, one of three; the other two, besides T1 of *The lead names a trigger for each check it runs*, are:
- **T2**, parallel builders touched a shared file: the lead runs only the tests that file selects.
- **T3**: the full gates after the fix pass, unless the repository's merge policy makes CI that
  run (`merge-policy` spec).

#### Scenario: Parallel builders touched a shared file
- **WHEN** two builders' diffs both change `tests/conftest.py`
- **THEN** the lead runs only the tests that file selects, not the task gate, and the commit body names T2

### Requirement: The riskiest task gets the lead's worktree
The lead SHALL give its own worktree and a normal task gate to the riskiest task named in Prepare,
and to a task it records as needing early feedback. Applying the principle *A check runs only when
its result is uncertain* (`test-strategy`) (lean-delivery DEC-4; epic-delivery-test-gates DEC-3 to
DEC-8; delivery-economy DEC-9).

#### Scenario: The riskiest task of a stage
- **WHEN** Prepare names a stage's riskiest task
- **THEN** the lead gives it its own worktree and a normal task gate

### Requirement: Each check runs once, at its moment, with one owner
`epic-delivery` SHALL list every check of a delivery in one table with its moment and its owner.
The full gates SHALL run once per stage, before the pull request, and again only if the fix pass
changed code; the verdict of each run SHALL name the commit it ran on (`merge-policy` spec, INV-2).
Under `merge-on: ci` with `ci-lanes: all` CI on the head commit SHALL be the second run.

#### Scenario: A fix pass that changed no code
- **WHEN** the fix pass changed only the hand-over note or a doc
- **THEN** the full gates do not run again, and the verdict of the first run stands

#### Scenario: One fix where CI runs every lane
- **WHEN** the fix pass ends in a repository with `merge-on: ci` and `ci-lanes: all`
- **THEN** the touched tests and the non-test checks run locally and CI on the head commit is the full run

### Requirement: The fix pass re-runs only what it touched
Before the pull request the lead SHALL rely on the builders' task gates, and the fix pass SHALL re-run only
the narrow checks and the tests it touched, a failing test re-run until green.

#### Scenario: One fix after review
- **WHEN** the fix pass turns one test red and then green
- **THEN** only that test and the narrow checks are re-run, then the full gates once more through `quiet-gate.sh` with a verdict naming the new head

### Requirement: Impact is run at planning, not in delivery
(stage 2) Delivery SHALL run no GitNexus `impact` or `detect_changes` at stage start or before the stage commit (D-15): each task's impact lines SHALL be
pasted into `tasks.md` at planning (`epic-shape` spec), and the lead SHALL paste a task's lines, at
most ten, into its brief. Builders and reviewers SHALL run no GitNexus tool; the `design` lens SHALL
take blast radius from the brief. A new impact run is allowed only when a task's scope moves, never
per edit or per lens.

#### Scenario: Impact and change check
- **WHEN** (stage 2) the lead prepares a stage with three tasks and later commits it
- **THEN** it runs no `impact` at start or before the commit, and each brief carries its task's impact lines, at most ten, copied from `tasks.md`

#### Scenario: A builder wants the blast radius
- **WHEN** a builder needs the impact of a symbol it changes
- **THEN** it reads it from the brief and calls no GitNexus tool

### Requirement: A reviewer and a workflow phase repeat no check
A reviewer SHALL read the stage's gate verdict line and SHALL NOT re-run the
suite. No workflow phase SHALL repeat a check of the stage loop (DEC-4, DEC-6, DEC-11, D-7;
delivery-economy DEC-9, D-3; stage-sessions DEC-6).

#### Scenario: A reviewer reads the verdict
- **WHEN** a reviewer reviews a stage
- **THEN** it reads the gate verdict line and does not re-run the suite

### Requirement: Docs have two homes
Docs a change makes false SHALL be fixed within the build stage that made them false, before its PR, and the L2 review lens
SHALL check that changed docs agree with the code. Manuals and architecture pages SHALL be brought
up to date in a docs stage, the last stage before archive, run through `technical-writing`'s
documentation workflow when the EPIC changed a use case, the architecture, installation or
user-facing behaviour; otherwise the lead SHALL record "no docs owed" (lean-delivery DEC-9).

#### Scenario: No docs owed
- **WHEN** an accepted EPIC changed none of a use case, the architecture, installation or user-facing behaviour
- **THEN** the lead records "no docs owed" in `evidence/docs-owed.md` and archives without a docs stage

### Requirement: Verification and validation are defined in test-strategy
`epic-delivery` SHALL NOT define verification and validation nor hold the V-model table; it SHALL
point to `test-strategy` for both and keep the acceptance demo, the validation review, the evidence
folder and the provisional steps (test-strategy DEC-4, design D-4).

#### Scenario: Looking up verification versus validation during a delivery
- **WHEN** a lead looks up what "validation" means in `epic-delivery`
- **THEN** a pointer leads to `test-strategy`, and the acceptance demo procedure is still in `epic-delivery`

### Requirement: The lead marks phase and stage
`epic-delivery` SHALL define the mark line once, in the form
`mark: change=<id> phase=<shape|plan|deliver> stage=<n|->`, beside the result line. The lead SHALL
write it in its own message at the start of each delivery stage, and a session that carries on from
a hand-over note SHALL write it before its first brief (proposal DEC-2, DEC-3).

#### Scenario: A stage starts
- **WHEN** the lead starts stage 2 of change `x`
- **THEN** it writes `mark: change=x phase=deliver stage=2` before it briefs a worker

#### Scenario: A session resumes from a hand-over note
- **WHEN** a new session picks up a change from its hand-over note
- **THEN** the lead writes the mark line for the current stage before its first brief

### Requirement: The mark line stands whole
The lead's mark line SHALL stand as a whole line, not inside a code block or a tool input, and a turn that dispatches a worker SHALL
repeat it in its last message (design D-22).

#### Scenario: The turn that briefs a worker ends
- **WHEN** the lead's turn dispatches a worker
- **THEN** the turn's last message holds the mark line again, as a whole line

### Requirement: Findings pass a severity floor and a stage has one fix pass
A review finding SHALL become a fix only when it is Critical on the scale of `meaningfy-code-review`,
unless the developer chose the option **fix every finding** for the EPIC.
Findings under the floor SHALL be rejected with the reason "under the floor" and listed, one line
each, in one follow-up issue per EPIC, which `## Delivery decisions` in `evidence/decisions-log.md` links; the pull
request body SHALL give their number.

#### Scenario: A Warning is rejected
- **WHEN** a reviewer reports a Warning
- **THEN** the lead rejects it as "under the floor", lists it in the EPIC's follow-up issue, which `evidence/decisions-log.md` links under `## Delivery decisions`, and the PR body gives the number of such findings

### Requirement: The lead keeps the follow-up issue of rejected findings
The lead SHALL open or extend the EPIC's follow-up issue of rejected findings under the same approval as the pull request; where no issue can be opened, the list SHALL stay under
`## Delivery decisions` in `evidence/decisions-log.md`.

#### Scenario: The second stage has Warnings too
- **WHEN** stage 2 rejects three findings and stage 1 already opened the follow-up issue
- **THEN** the three lines are added to that issue and no second issue is opened

#### Scenario: No issue can be opened
- **WHEN** the repository has no issue tracker the lead may write to
- **THEN** the lines stay in `evidence/decisions-log.md` under `## Delivery decisions`

### Requirement: The developer may choose to fix every finding
Under the option *fix every finding*, recorded as a `D-n` when the developer states it, every finding the lead accepts as a defect or an improvement SHALL be fixed in the
stage's one fix pass, the reviewers' briefs SHALL say that the report cap is lifted, and a finding
the lead rejects SHALL be listed with its reason.

#### Scenario: The developer chose to fix every finding
- **WHEN** the developer says before stage 1 "fix every finding in this EPIC" and a review returns one Critical and eight Warnings, of which the lead accepts seven
- **THEN** a `D-n` records the option, the Critical and the seven Warnings are fixed in the one fix pass, the eighth is listed with its reason, and no second pass starts

### Requirement: Re-labels and tester tests under the floor
A lead MAY re-label a finding Critical with a recorded reason; the label, not the lens, decides, and the verifier SHALL judge each re-label, a
disputed re-label being settled as an unmet item is (below). A tester's test that failed on its first run for a finding
under the floor SHALL be deleted with the reason "under the floor".

#### Scenario: A Warning re-labelled
- **WHEN** the lead judges a Warning to be Critical
- **THEN** it re-labels it with a recorded reason and the finding is fixed in the one pass

#### Scenario: A tester test under the floor
- **WHEN** an adversarial test failed on its first run for a finding under the floor
- **THEN** the test is deleted with the reason "under the floor"

### Requirement: A stage has one fix pass
A stage SHALL have one fix
pass: the accepted findings fixed in one batch by one fixer, every finding a fixer brief and none
applied by the lead (DEC-3), then the full gates once more only if the pass changed code, and CI where
the merge policy makes it the full run.

#### Scenario: A one-line finding
- **WHEN** a Critical finding changes one line of a file the lead has read
- **THEN** the lead briefs the fixer and does not edit the file itself

### Requirement: The fixer works within a bound
The fixer's brief SHALL carry `max_red_runs` (the PLAN MAY set it; default 3) and "one pass"; at
the bound the fixer SHALL stop and return the base report with `result: blocked`, the failing check
verbatim in one line, its hypothesis and what it tried in at most five lines. The lead SHALL then
send one fresh fixer briefed with that report, without asking; a second `blocked` report SHALL
stop the stage when the finding is Critical, and a third fixer SHALL NOT be dispatched on the same
finding.

#### Scenario: The fixer reaches the bound
- **WHEN** a fixer's third gate run is red and the brief set no `max_red_runs`
- **THEN** it stops, and its report ends `result: blocked` with the failing check in one line, its hypothesis and what it tried in five lines at most

#### Scenario: A fresh fixer is also blocked
- **WHEN** the fresh fixer briefed with a `blocked` report returns `blocked` again on a Critical finding
- **THEN** a Critical finding stops the stage, nobody is asked, and no third fixer is dispatched

### Requirement: Late and unmet items are fixed once
An item the verifier finds unmet, a finding that arrives after the fix pass and a disputed re-label SHALL each be fixed once, as a `D-n`, by one fixer and, if that fixer changed code, one
full-gates run, without asking and without a second fix pass; if that fails, the item SHALL become a
follow-up issue, or stop the stage when it is Critical.

#### Scenario: The checker finds an unmet item
- **WHEN** the verifier finds an item of the fix pass unmet
- **THEN** the lead fixes it once as a `D-n` with one fixer, runs the full gates again if that fixer changed code, asks nobody, and starts no second fix pass; if it fails again it becomes a follow-up issue, or stops the stage when Critical

#### Scenario: The checker disagrees with a re-label
- **WHEN** the verifier does not agree that a re-labelled Warning is Critical
- **THEN** the lead settles it as an unmet item is: one fix as a `D-n`, then a follow-up issue or a stop, and asks nobody

#### Scenario: A late tester finding
- **WHEN** the tester's report arrives after the fix pass
- **THEN** its findings are settled as an unmet item is, and no second fix pass starts

### Requirement: A red CI run is no review round
Under `merge-on: ci` a red CI run or a refused merge SHALL NOT be a review round: only that failure is fixed and no new finding is
accepted (DEC-4, DEC-12, D-5; delivery-economy DEC-7, D-7; stage-sessions DEC-3, DEC-4, D-6; lean-shaping-planning DEC-6; D-5).

#### Scenario: A red CI run
- **WHEN** the repository says `merge-on: ci` and CI is red after the fix pass or the merge is refused
- **THEN** only that failure is fixed, the hand-over note is re-committed last, and no new review finding is accepted

### Requirement: The adversarial tester runs on its condition
The adversarial tester SHALL NOT run at TINY or SMALL. At MEDIUM and above, when the PLAN has an
`## Invariants` section, it SHALL run when the stage changed code and a row of that section for
that code has the tester as its test (its Test cell starts with `tester`), or when the stage
touches a security surface. A PLAN without an `## Invariants` section SHALL keep today's rule: the
tester on every stage from LARGE up, and below that only on a stage that touches a security
surface.

#### Scenario: A stage with a tester invariant
- **WHEN** a MEDIUM stage changed code and an invariant row for that code names the tester
- **THEN** the tester runs with the reviewers and the lead records "tester: yes" with the invariant in the PR body

#### Scenario: A stage without a tester invariant
- **WHEN** a LARGE stage changed code, the PLAN has an `## Invariants` section, no row for that code names the tester, and the stage touches no security surface
- **THEN** no tester runs and the lead records "tester: no" with the reason in the PR body

#### Scenario: A PLAN without an Invariants section
- **WHEN** a LARGE stage is built from a PLAN that has no `## Invariants` section
- **THEN** the tester runs, as it does today, and a MEDIUM stage of the same PLAN that touches no security surface has none

#### Scenario: A TINY or SMALL stage
- **WHEN** a stage of a TINY or SMALL EPIC changed code with a tester invariant
- **THEN** no tester runs

### Requirement: The tester's brief and the recorded condition
When a security surface makes the adversarial tester's condition hold, the tester's brief SHALL carry the security
checklist of the `security` lens's region and SHALL ask for the attacks to be written as tests. In
Prepare the lead SHALL judge the condition and record the answer in one line of the PR body.

#### Scenario: A security surface at MEDIUM
- **WHEN** a MEDIUM stage whose `## Invariants` rows name no tester adds a check on who may read a file
- **THEN** the tester runs, and its brief carries the `security` checklist and asks for its attacks as tests

### Requirement: The tester runs early on the riskiest task
From LARGE up, when the adversarial tester's condition holds, the lead SHALL also name in Prepare the stage's riskiest task
(the one that adds an invariant, a write order, concurrent writes or a security boundary); the
tester SHALL run on that task's diff right after its commit, and at Challenge again only if the
rest of the stage still meets the condition.

#### Scenario: The riskiest task of a LARGE stage
- **WHEN** a LARGE stage of six tasks meets the condition and task 3 adds an invariant with a two-step write order
- **THEN** the lead names task 3 in Prepare, the tester runs on task 3's diff right after its commit, and at Challenge it runs again only if tasks 4 to 6 still meet the condition

### Requirement: The tester's findings and the one definition of its condition
The adversarial tester's findings SHALL be decided at step 4 with the other findings, except a Critical one that blocks the next task, which goes to a fixer before the next
brief (issue #144). The requirement *The adversarial tester runs on its condition* and the stage loop's Prepare SHALL be the one definition of
the condition; the workflow file's `tester` wording SHALL only point to Prepare (DEC-3, D-5;
review-restructure DEC-6, D-3).

#### Scenario: A blocking finding after the riskiest task
- **WHEN** the tester's run after the riskiest task finds a Critical defect that the next task builds on
- **THEN** the lead sends a fixer before briefing the next task, and every other finding waits for step 4

### Requirement: A challenge or check result ends in one line
The report of a tester, a reviewer and the verifier SHALL end in one result line, so that a script
can read what a round found. The worker SHALL write it with `accepted=-`; the lead SHALL write it
again under a `Results` heading in the stage's pull request with the number accepted. A grouped
run SHALL write one line per lens id. This
requirement and the next two SHALL be the one definition of the line (review-restructure DEC-8,
D-5; delivery-economy DEC-18; stage-sessions DEC-8, D-7).

#### Scenario: A reviewer report
- **WHEN** a reviewer finishes
- **THEN** its report ends with its `role=reviewer` line and `accepted=-`

#### Scenario: A verifier report
- **WHEN** the verifier finishes
- **THEN** its report ends with its `role=checker` line and `accepted=-`

#### Scenario: A grouped run
- **WHEN** a `correctness`+`design` run finishes
- **THEN** its report ends with one line for `correctness` and one for `design`

### Requirement: The lead writes the accepted counts and late lines
The lead's result line MAY carry `critical=<n>`, the accepted Criticals; when `critical` is absent, `accepted` SHALL be read as Criticals, since the floor accepts only
Criticals, and the lead SHALL write `critical=<n>` when the developer chose the option to fix every finding.
Only the lead SHALL write the form `role=late`, which records a Critical accepted from anything
but a reviewer run of its stage, its lens named by the id map from the region the finding belongs
to.

#### Scenario: The lead writes the lines again
- **WHEN** the lead has decided which findings to accept
- **THEN** the pull request body holds each line with `accepted=<n>` under `Results`

#### Scenario: The fix-everything option
- **WHEN** the developer chose to fix every finding and the lead accepts one Critical and four Warnings
- **THEN** the lead's line carries `accepted=5 critical=1`

#### Scenario: A late Critical
- **WHEN** the tester finds a Critical in `design` after the stage's review runs
- **THEN** the lead writes `result: stage=2 role=late source=tester lens=design findings=1 accepted=1`

### Requirement: Where result lines stand and their forms
The result lines MAY also stand, outside code fences, in a change's `evidence/review-cost.md` or `evidence/acceptance.md`, in the same form, and lines that name L1 to L5 SHALL stay legal. A report
without its result line is incomplete and the lead SHALL return it without re-running anything. The verifier's line keeps `role=checker`,
because the workflow role `checker` stays (D-7):

```text
result: stage=<s> role=tester tests=<n> failed-first=<n> findings=<n> accepted=<n|->
result: stage=<s> role=reviewer lens=<correctness|design|security> findings=<n> accepted=<n|-> [critical=<n>]
result: stage=<s> role=checker verdict=<pass|fail> findings=<n> accepted=<n|->
result: stage=<s> role=late source=<checker|tester|ci|after-merge> lens=<correctness|design|security> findings=<n> accepted=<n>
```

#### Scenario: A report with no result line
- **WHEN** a worker's report ends without the line
- **THEN** the lead returns it as incomplete and re-runs no gate

### Requirement: The lead stays small
One session SHALL deliver one stage. The lead SHALL apply no chore itself: every finding SHALL be
a fixer brief, with no light chore and no `lead-fixed` path (DEC-3, D-6). The lead SHALL read a
worker's report, `git diff --stat` and the gate verdict line, and nothing else of a stage: no code
file of the diff, no spot-check of the files a report names and no gate log, the reviewers and the
verifier reading the code.

#### Scenario: A one-line fix
- **WHEN** a finding changes one line of a file the lead read this stage and needs no new test
- **THEN** the lead briefs a fixer and does not edit the file itself, and no `lead-fixed` line is written

#### Scenario: A finding that needs a test
- **WHEN** a finding changes six lines but needs a new test
- **THEN** the lead briefs a fixer and does not edit the file itself

#### Scenario: A builder's diff
- **WHEN** a builder reports its task done
- **THEN** the lead reads the report and `git diff --stat`, opens no file the report names, and leaves the code to the reviewers and the verifier

#### Scenario: A gate result
- **WHEN** the full gates finish with 40,000 lines of output
- **THEN** the lead's context holds the verdict line and at most 20 failure lines, and the log stays unread

### Requirement: The lead spawns, compacts and reads economically
The lead SHALL run independent spawns in one message, and every brief
SHALL end with the report shape: the base report, its purpose extension and the line cap from
`session-thresholds.json`. The lead SHALL compact at a safe point once its context passes
`compact_offer_tokens`, and SHALL offer no `/compact` at a stage merge. The lead SHALL read several
known files in one call, and reading that would cross more than a few files SHALL go to an
exploring subagent (DEC-3, DEC-7, DEC-13, D-6, D-8).

#### Scenario: Three independent builders
- **WHEN** a stage has three tasks that share no file and none is marked small
- **THEN** the lead dispatches the three builders in one message, each brief ending with the report shape and its line cap

#### Scenario: Context past the compaction offer
- **WHEN** the lead's context passes `compact_offer_tokens` during a stage
- **THEN** it compacts at the next safe point, after a commit, not mid-step

#### Scenario: Reading several known files
- **WHEN** the lead needs four known files
- **THEN** it reads them in one call

#### Scenario: Wide reading
- **WHEN** an answer needs reading across many files
- **THEN** the lead hands it to an exploring subagent

### Requirement: A pull request is watched and merged by one command
The Merge step SHALL hand the wait to one background command, awaited by its completion notice only
and stated once, in `epic-delivery`'s stage loop.

#### Scenario: A running watch
- **WHEN** the background command is still running
- **THEN** the lead reads none of its output until the completion notice arrives

### Requirement: The merge command under merge-on ci
Under `merge-on: ci` the background command of the Merge step SHALL, in this order: read the head commit of the pull request; wait for every workflow run of that commit; wait
for the pull request's checks; confirm that the commit has at least one run and that every run ended
in success, skipped or neutral; confirm that the pull request lists at least one check and that
every check passed or was skipped; and merge only that commit (`--match-head-commit`).

#### Scenario: No auto-merge
- **WHEN** the repository has no auto-merge and the head commit lists its first workflow run
- **THEN** the lead starts the one background watch-and-merge command and its notice is the only wait

#### Scenario: No check registered yet
- **WHEN** under `merge-on: ci` the command starts before the head commit lists any workflow run or the pull request any check
- **THEN** the command looks once more after a minute; when there is still none, nothing is merged, it exits non-zero, and the lead starts it again, at most three times before asking the developer

#### Scenario: A red check
- **WHEN** the repository says `merge-on: ci` and a check fails
- **THEN** nothing is merged and the lead reads the pull request's state and the failing check

### Requirement: The merge stays visible in the command
A script of `epic-delivery` MAY do the waits and confirmations of the Merge step's background command;
the merge SHALL stay visible in that command.

#### Scenario: A script does the waits
- **WHEN** a script of the skill does the waits and confirmations
- **THEN** the merge is still visible in the command

### Requirement: The confirmations stand between the waits and the merge
The confirmations of the Merge step's background command SHALL stand between its waits and the merge, because `gh pr checks
--watch` exits 0 when a newer push cancels the run before the new run reports (#283), a pipe
after the watch (`| tail`) hides its non-zero exit when no check is registered yet (#337), and the
pull request's checks can miss a queued workflow run (#407). Under `merge-on: local-gates`, the
default, the command is the one the `merge-policy` spec describes, no CI wait runs and no CI state
refuses the merge.

#### Scenario: A queued workflow beside a passing third-party check
- **WHEN** under `merge-on: ci` the pull request lists one passing secret-scanner check and the head commit's CI workflow is still queued
- **THEN** the command waits for that run and merges only when it succeeded

#### Scenario: A run cancelled by a newer push
- **WHEN** under `merge-on: ci` the hand-over note is pushed while CI runs, the first run is cancelled and the watch exits 0 before the new run reports
- **THEN** the command finds the cancelled run or the changed head commit, nothing is merged, and the command exits non-zero

#### Scenario: A red check under local-gates
- **WHEN** the repository merges on `local-gates` and a CI run is red
- **THEN** the command prints `ci: red (advisory)` and merges, and the red run is a follow-up

### Requirement: Auto-merge at step 6 and the branch kept
At step 6 only, after the hand-over note is committed and the approval (or the grant) is given, and where the repository has required checks, `gh pr merge <n> --auto --merge` MAY run in place of the watch-and-merge command, so that the platform merges when the checks pass. No merge command SHALL delete the EPIC's
branch: the next stage continues on it, and the assessment session deletes the branches and
worktrees of archived EPICs (initiative-flow DEC-3).

#### Scenario: Green checks
- **WHEN** at step 6 the hand-over note is committed, the approval or grant is given, and the repository has required checks
- **THEN** the lead runs `gh pr merge <n> --auto --merge` once, in place of the watch-and-merge command, and the platform merges when the checks pass and keeps the branch

#### Scenario: A stage merge keeps the branch
- **WHEN** stage 1 of a three-stage EPIC merges
- **THEN** the EPIC's branch still exists and stage 2's session continues on it

### Requirement: The lead reads no watch output and checks a failed command
The `--auto` form of the merge command SHALL NOT run when the pull request opens. The lead SHALL NOT re-read a running
task's output. On a non-zero exit of the merge command the lead SHALL first run `gh pr view <n> --json
state,mergeStateStatus`, `gh pr checks <n>` and `gh run list --commit <sha>` to tell a red check, a check or run not yet registered or
still running, a refused merge and a merge already done. The merge method SHALL follow the
repository's own.

#### Scenario: A non-zero exit
- **WHEN** the merge command exits non-zero
- **THEN** the lead reads the pull request's state, its checks and the runs of the commit before it acts

### Requirement: Approval without a grant and a fix after a red check
Without the developer's grant for the EPIC, the developer SHALL approve the
merge before the merge command runs (lean-delivery D-23). A fix after a red check SHALL be committed
before the hand-over note, the note re-committed as the last commit, and the merge command run again
(lean-delivery DEC-6, D-7, D-24; issues #283, #337, #407; delivery-economy DEC-9, D-2; stage-sessions DEC-4).

#### Scenario: No merge authority granted
- **WHEN** the developer has granted no merge authority for the EPIC
- **THEN** the lead asks the developer to approve the merge before either command runs

#### Scenario: A fix after a red check
- **WHEN** under `merge-on: ci` a check fails and that failure is fixed
- **THEN** the fix is committed, the hand-over note is re-committed as the last commit, and the command runs again

### Requirement: An epic session starts from a gated PLAN
An epic session SHALL start from a PLAN that is already gated and SHALL plan nothing. The Sessions
table SHALL NOT list "the PLAN finished and gated" as epic-session output, and the Planner row of
the team SHALL read "Shaping only (an `epic-planner` session)".

#### Scenario: A session opens on a gated PLAN
- **WHEN** a lead opens an epic session
- **THEN** it reads the gated PLAN and starts Stage 1's Prepare, and derives no PLAN

### Requirement: The ready phase checks that the PLAN arrived gated
The `ready` phase of the delivery workflow SHALL stay and SHALL check that the PLAN arrived gated; the `apply` phase SHALL NOT list
`clarity` among its gates, because gate state is per session and a fresh delivery session would be
pushed toward a third clarity run (DEC-19, D-17).

#### Scenario: A fresh session at the apply phase
- **WHEN** a fresh delivery session reaches the `apply` phase of a PLAN gated in an earlier session
- **THEN** the band does not warn that the clarity gate has not run

#### Scenario: A PLAN that is not gated
- **WHEN** the `ready` phase finds the PLAN not gated
- **THEN** the epic session does not start and the change returns to shaping

### Requirement: Findings are grouped by place before the floor
In step 4 the lead SHALL group the findings of all reviewers and the tester by `file:line` before
deciding them, so that one defect raised by several lenses is decided once, under the highest
severity any lens gave it (issue #145).

#### Scenario: One line raised by three lenses
- **WHEN** L3, L4 and L5 each raise the same single-line simplification, one of them as a Warning
- **THEN** the lead records one decision for it, at Warning, naming the three finding ids

### Requirement: The adversarial tester works by stated methods
The adversarial tester's brief SHALL take the adversary stance of `test-strategy` (`ROB`, `RSK`)
and SHALL name its methods by pointing to the `cosmic-python` testing checklist: property-based
tests and stateful tests with Hypothesis, and Schemathesis where the project has an OpenAPI
contract. The tester SHALL state one property per invariant in the PLAN's `## Invariants`
section, or per error-matrix row of the stage where the PLAN has none.

#### Scenario: A stage that changes a parser
- **WHEN** the tester is dispatched on a stage that changed a parser and its serialiser, and no test proves the round trip
- **THEN** its report has a row for the round-trip property with the Hypothesis test it wrote, in the feature file, and whether it passed

#### Scenario: A stage with an OpenAPI contract
- **WHEN** the stage changed an endpoint of a service that has an OpenAPI contract
- **THEN** the tester runs Schemathesis against that contract and reports the result

### Requirement: The tester proves each invariant once
(stage 2) For each invariant the adversarial tester SHALL name the existing test and assert that already proves it, or write the missing test, in the
feature file of the capability, and SHALL write a test only where none proves it (testing checklist,
the minimal set rule; DEC-9, D-11).

#### Scenario: An invariant already proven
- **WHEN** the builder's test `test_order_total_is_never_negative` already asserts the stage's invariant "an order total is never negative"
- **THEN** the tester writes no test for it, and its report's row names that test and its assert

#### Scenario: An invariant with no proving test (stage 2)
- **WHEN** no test proves the invariant INV-3 of the PLAN
- **THEN** the tester writes the missing test in the capability's feature file, and no later pass deletes it

### Requirement: The tester's report holds one row per property
The adversarial tester's report SHALL hold one row per property and per test added: what it attacks, the test (new or existing), the method, and whether it failed on
its first run. A report on a Python stage without these rows is incomplete and the lead SHALL
return it. Where a stage changes no Python code, the tester SHALL say so and report the edge
cases it tried instead. The tester remains a brief for `implementer` (harden-checks-and-tests
DEC-9, DEC-14, DEC-16).

#### Scenario: A report without property rows
- **WHEN** a tester's report on a Python stage lists tests and has no property rows
- **THEN** the lead returns it as incomplete

#### Scenario: A stage without Python code
- **WHEN** the tester is dispatched on a stage that changed only skill files
- **THEN** its report says no property-based method applied and lists the edge cases it tried

### Requirement: A fault that stops delegation stops the run once
When a fault stops every delegation, such as an expired login, the lead SHALL stop the run, tell the person
once what failed and what they must do, and SHALL NOT repeat the same report in later turns (D-13).

#### Scenario: The login has expired
- **WHEN** two spawns in a row fail because the login has expired
- **THEN** the lead stops, names the fault and the command that renews the login, and spawns nothing until the person answers

### Requirement: An archived change points to its retrospective
The archive procedure of `spec-stewardship` SHALL end with one line that asks the person to type
`/meaningfy-building:session-retrospective` for the archived change (DEC-9, D-4).

#### Scenario: A change is archived
- **WHEN** the archive of a change has finished
- **THEN** the closing message holds the command once, and the model does not run the retrospective itself

### Requirement: One session runs one stage
The lead SHALL write `openspec/changes/<id>/handover.md` as the last commit of each stage's pull
request, after the check and before the merge command, with five headings and, but for a hold, nothing
else: Done, Decided since the PLAN (the `D-n` ids only), Open, Next and Prompt, last. It SHALL point
to `design.md` and SHALL NOT copy decisions from it. The template SHALL live once, as
`skills/epic-delivery/assets/templates/handover.md`.

#### Scenario: A note that copies the design
- **WHEN** a note restates decisions of `design.md`
- **THEN** the template is cut back to `D-n` ids and pointers

### Requirement: A note may hold the next stage
After Open the note MAY have the heading `Held until`, one line for each change the next stage waits
for. It SHALL NOT block the merge of the stage in hand (#971).

#### Scenario: The next stage waits for another change
- **WHEN** the note's Open is `none` and `Held until` reads `- other archived (DEC-4)`
- **THEN** `merge-ready.sh` lets the stage in hand merge, and no session starts the next stage before `other` is archived

### Requirement: An interactive session looks for a roadmap lead first
Before it claims a stage, an interactive session SHALL check whether an unattended roadmap lead runs
the repository and, when one does, SHALL say so and offer to hand the stage over or to lead it there.
The line after the merge SHALL then name the roadmap lead instead of a fresh session (#723).

#### Scenario: The repository has an enabled roadmap lead
- **WHEN** a person asks an interactive session to deliver `demo` and an enabled automation acts as the roadmap lead of that repository
- **THEN** the session names it and asks once, before any claim, whether to hand the stage over or lead it

### Requirement: A builder adds the listed scenarios and changes none
The builder SHALL add the scenarios the PLAN lists for its task to the `.feature` files and SHALL NOT
change an existing one; one that no longer fits SHALL be a spec divergence in its report (#700).

#### Scenario: The PLAN lists a new scenario
- **WHEN** a task's brief names a scenario the PLAN lists for an existing `.feature` file
- **THEN** the builder adds it with its step definitions and leaves the scenarios already there unchanged

### Requirement: The lead ends its turn after the merge
After the merge command the lead SHALL write one line, "stage n merged; start a fresh session:
<Prompt>" (a roadmap lead's repository has its own line, below), and end its turn; it SHALL offer no
`/compact` and SHALL start no next stage's Prepare (DEC-1, D-4). The next stage SHALL run in a fresh
session that starts from `handover.md` and the PLAN. The session of the last build stage SHALL run
accept, docs and archive.

#### Scenario: A stage merges and the next one starts
- **WHEN** stage 1's pull request is merged by the merge command
- **THEN** the lead writes the one line "stage 1 merged; start a fresh session: <Prompt>", offers no `/compact`, starts no Prepare for stage 2 and ends its turn

#### Scenario: A stage merges where a roadmap lead runs the stages
- **WHEN** stage 1 merges in a repository whose stages a roadmap lead runs
- **THEN** the one line is "stage 1 merged; the roadmap lead takes the next stage"

#### Scenario: The last stage merges
- **WHEN** the last build stage merges
- **THEN** the lead writes the fresh-session line, and the fresh session that follows runs the acceptance demo, the docs decision and the archive

### Requirement: The hand-over note is the resume point
The hand-over note SHALL be the resume point: when a session ends or idles past
`idle_reset_minutes`, a fresh session SHALL start from its Prompt. A new EPIC SHALL start in a fresh
session (flow-delivery DEC-3, D-4; stage-sessions DEC-1, D-4, INV-3).

#### Scenario: The session ended between stages
- **WHEN** a new session is given only the note's prompt and the change folder
- **THEN** it reaches stage 2's first brief without asking what was decided and without reading `inputs/` or archived changes

### Requirement: The lead holds the grant by default and building asks nothing
In building the lead SHALL hold, by default, the developer's grant to commit, push, open the pull
request and merge for the EPIC, within the repository's merge policy (`merge-on: local-gates` when
the repository names none, DEC-4) and the grant's existing limits. The developer MAY withdraw it for
one named EPIC. The lead SHALL ask the developer only for a scope change or a breaking change to a
public interface.

#### Scenario: A repository that names no merge policy
- **WHEN** a repository's `AGENTS.md` and rules name no `merge-on`
- **THEN** the lead merges on `local-gates` within the grant, and merges on CI only where the repository says `merge-on: ci`

#### Scenario: A scope change in building
- **WHEN** a fix would add a capability the EPIC's no-gos exclude
- **THEN** the lead asks the developer before going on

#### Scenario: The grant withdrawn
- **WHEN** the developer has withdrawn the grant for the EPIC
- **THEN** the lead asks before each commit and merge, as the merge requirement says without a grant

### Requirement: Other choices in building are recorded, not asked
Every choice in building other than a scope change or a breaking change to a public interface SHALL
take the PLAN's recommendation, or the lead's where the PLAN has none, recorded as a `D-n` with its undo under `## Delivery decisions` in `evidence/decisions-log.md`.

#### Scenario: A choice in building
- **WHEN** a stage meets a choice the PLAN did not settle that changes no scope and no public interface
- **THEN** the lead takes its recommendation as a `D-n` with its undo in `evidence/decisions-log.md`, and asks nobody

#### Scenario: A HIGH impact at stage start
- **WHEN** a task's impact lines in `tasks.md` report HIGH for a symbol it changes
- **THEN** the lead splits the task, records the split as a `D-n` and briefs the parts, without asking

### Requirement: A stage that cannot finish stops
A stage that cannot finish inside the PLAN SHALL stop, not ask: a Critical finding still open after the second fixer, a
merge refused three times, or a stage blocked as a whole by our library; the lead writes it under
Open in `handover.md`, commits, pushes and ends the session (flow-delivery DEC-4, DEC-5, D-5;
stage-sessions DEC-4; lean-shaping-planning DEC-6; D-5).

#### Scenario: A stage that cannot finish
- **WHEN** a Critical finding is still open after the second fixer
- **THEN** nothing is merged; the lead writes the finding under Open in `handover.md`, commits, pushes and ends the session

### Requirement: One task per brief
(stage 2) A builder brief SHALL carry the tasks of `tasks.md` it is given: the lead SHALL send
consecutive tasks marked `· small <n>` to one builder in sequence while the sum of their `n` (the
estimated added lines outside tests and docs) stays within the workflow file's
`small_stage.max_added_lines`, and SHALL give the stage's riskiest task and every
unmarked task its own builder; a bundle that would pass the limit SHALL be split.

#### Scenario: Three small tasks
- **WHEN** a stage has three consecutive tasks marked `· small 40`, `· small 50` and `· small 30`
- **THEN** the lead sends one brief with the three tasks to one builder, and its report holds three sections

#### Scenario: A bundle over the limit
- **WHEN** the sum of `n` of the marked tasks so far is 150 and the next marked task says `· small 20`
- **THEN** the next task goes to a new builder

#### Scenario: The riskiest task stands alone
- **WHEN** the riskiest task of a stage sits between two tasks marked `· small`
- **THEN** it has its own builder and the marked tasks do not bundle with it

#### Scenario: An unmarked task
- **WHEN** a task carries no `· small <n>` mark
- **THEN** it has its own builder

### Requirement: Bundle reports and long briefs
The builder SHALL
write one report section per task (DEC-5, D-9). A brief that runs past `task_target_minutes` or
`task_target_tool_calls` of `guardrails/assets/session-thresholds.json` SHALL be noted under Open in
the hand-over note; nothing SHALL stop the builder mid-run (flow-delivery DEC-6, D-6).

#### Scenario: A long brief
- **WHEN** a builder's run took three times `task_target_minutes`
- **THEN** the hand-over note lists it under Open, and the run was not interrupted

### Requirement: The assessment session assesses and routes no work
The Sessions table SHALL list an **Assessment** session in place of the validation review: started by
the developer, occasionally, for the order of EPICs and the roadmap, clean-up of merged branches and
worktrees, the retrospective and the validation review (CHK-69). It SHALL write its findings as seeds
or shaping inputs. It SHALL NOT route work between sessions, relay a prompt to another session or
start an EPIC session (flow-delivery DEC-7, D-7).

#### Scenario: Asked to route a stage
- **WHEN** an assessment session is asked to send stage 2 of an EPIC to another session
- **THEN** it declines, and writes what it found as a seed or as a note in that EPIC's change

#### Scenario: After an archive
- **WHEN** the developer starts an assessment session after an EPIC is archived
- **THEN** it runs the retrospective and updates the order of the open EPICs

### Requirement: Gates and tests print a verdict, not a log
Every gate or test an agent runs SHALL go through `skills/epic-delivery/scripts/quiet-gate.sh <log>
<cmd...>` or an equivalent project wrapper (`make validate-quiet`, the task gate).

#### Scenario: An agent runs a gate
- **WHEN** an agent runs a gate or a test
- **THEN** it goes through `quiet-gate.sh` or an equivalent project wrapper

### Requirement: The wrapper prints a verdict and logs the output
The gate wrapper (`quiet-gate.sh` or the project's equivalent) SHALL write the whole output to `<log>`, SHALL print at most 25 lines to its caller, stdout and stderr
together, namely `PASS|FAIL <cmd> @<sha7> log:<path>` plus, on FAIL, at most 20 failure lines (the
lines that match a failure pattern, and the last 20 lines of the log when none matches), and SHALL
exit with the command's exit code. The verdict SHALL name the commit it ran on, and on a dirty
working tree the sha SHALL read `@<sha7>+dirty`.

#### Scenario: A passing gate
- **WHEN** an agent runs `quiet-gate.sh .gates/s1.log make validate` and the command succeeds on commit `a1b2c3d`
- **THEN** stdout is the one line `PASS make validate @a1b2c3d log:.gates/s1.log`, the exit code is 0 and the log holds the full output

#### Scenario: A huge failure
- **WHEN** a suite prints 40,000 lines and two tests fail
- **THEN** stdout holds the `FAIL` verdict line and the two failure lines, 25 lines at most, the exit code is non-zero and the log holds all 40,000 lines

#### Scenario: A verdict names its commit
- **WHEN** the fix pass changes code after a green verdict `@a1b2c3d` and the head is `e4f5a6b`
- **THEN** the verdict `@a1b2c3d` is not evidence for the head, and the gates run again

#### Scenario: No failure line matches
- **WHEN** a command fails and no line of its output matches a failure pattern
- **THEN** the failure lines are the last 20 lines of the log, and stdout plus stderr stay within 25 lines

#### Scenario: A dirty tree
- **WHEN** the working tree has uncommitted changes when the gate runs
- **THEN** the verdict reads `@<sha7>+dirty`, and no merge accepts it

#### Scenario: A command that cannot start
- **WHEN** the wrapped command is not found
- **THEN** the verdict reads `FAIL <cmd> @<sha7> log:<path>` with the shell's error line, and the exit code is non-zero

### Requirement: Gate timeouts and logs
A run of the gate wrapper past the timeout (`QUIET_GATE_TIMEOUT`) SHALL print `FAIL <cmd> timeout`. Logs SHALL live under `.gates/`, which is git-ignored, and a log that is
missing SHALL still leave the verdict printed. No agent SHALL read a log in full or send a subagent
to read one; the lead's context SHALL receive the verdict line only (DEC-11, D-1, INV-2, INV-4).

#### Scenario: A run past the timeout
- **WHEN** the wrapped command runs past `QUIET_GATE_TIMEOUT`
- **THEN** the wrapper prints `FAIL <cmd> timeout` and exits non-zero

#### Scenario: Logs are not committed
- **WHEN** a gate writes `.gates/s1.log`
- **THEN** `git status` does not list the log, because `.gates/` is git-ignored

### Requirement: An EPIC is delivered on its own branch
Each EPIC SHALL be delivered from its first stage to its archive on its own branch, named by
`meaningfy-git-workflow`, in its own worktree, started from `develop` once its PLAN is there and its
`Starts after:` is met; every stage's pull request SHALL come from that branch, and EPICs whose turn
has come MAY run in parallel. Prepare SHALL first confirm the session is on the branch the hand-over
note names.

#### Scenario: Two EPICs in parallel
- **WHEN** two EPICs that start after none are ready
- **THEN** each lead works on its own branch in its own worktree, and the second to land rebases

### Requirement: A later stage syncs the EPIC's branch
A stage after the first SHALL start by fast-forwarding the EPIC's branch to `develop`,
rebasing when the fast-forward refuses, and starting the branch afresh from `develop` in a repository that squashes. The
assessment session SHALL delete only the branches and worktrees of archived EPICs (initiative-flow
DEC-2, DEC-3, DEC-4; X-16).

#### Scenario: An assessment between two stages
- **WHEN** an assessment session runs after stage 1 of an EPIC merged and before stage 2
- **THEN** it leaves that EPIC's branch and worktree in place

#### Scenario: The second stage starts
- **WHEN** stage 1 merged and the stage 2 session opens in the EPIC's worktree
- **THEN** it fast-forwards the branch to `develop` and continues on the same branch

#### Scenario: A repository that squashes
- **WHEN** the repository merges by squash and stage 1 merged
- **THEN** stage 2 starts the branch afresh from `develop`, because every commit of stage 1 is merged

### Requirement: What the next session needs is a file on the branch
What the next session or agent needs SHALL be written in a file on the branch: the change's
`handover.md`, `tasks.md`, `inputs/`, `evidence/` and the roadmap. A commit message or pull request
body SHALL trace and point to them and SHALL NOT hold the only copy of a decision or a next step
(initiative-flow DEC-5; X-17).

#### Scenario: A fresh session after an idle reset
- **WHEN** a session is given only the hand-over Prompt and the branch
- **THEN** it reaches the next brief without reading a pull request body or a commit message

#### Scenario: A next step written only in the pull request
- **WHEN** a lead writes the next step in the PR body and not in `handover.md`
- **THEN** the hand-over is incomplete and the step is added to `handover.md` before the merge

### Requirement: A PLAN planned ahead is re-read at its first stage
When an EPIC's PLAN was gated before an EPIC it starts after was archived, stage 1's Prepare SHALL
re-read the PLAN against that EPIC's archived `design.md` and the `## Delivery decisions` of its
`evidence/decisions-log.md`; a change inside the
PLAN SHALL be a `D-n`, and one that breaks the bet SHALL be a stop with a logged re-shape
(initiative-flow DEC-11; lean-shaping-planning DEC-6; D-5).

#### Scenario: A field renamed by the predecessor
- **WHEN** the archived predecessor named a catalogue field differently from the PLAN's task
- **THEN** the lead records a `D-n` with the new name and briefs the task with it

#### Scenario: A predecessor that removed what the EPIC builds on
- **WHEN** the archived predecessor dropped the capability the EPIC's outline needs
- **THEN** the stage stops before any brief and the re-shape is logged

### Requirement: A pull request names the change folders it touches
A pull request that adds, edits or archives a change folder SHALL name `openspec/changes/<id>` for
each such folder in its body, and a CI check SHALL fail while one is unnamed and run again when the
body is edited; the event filter of the bot that starts stages relies on that text (initiative-flow
DEC-15, DEC-16, DEC-17).

#### Scenario: A shaping PR that names no folder
- **WHEN** a pull request adds `openspec/changes/hook-driven-sessions/proposal.md` and its body does not name `openspec/changes/hook-driven-sessions`
- **THEN** the check fails, naming `hook-driven-sessions`, and passes once the body is edited to name it

#### Scenario: A back-merge
- **WHEN** a pull request touches no file under `openspec/changes/`
- **THEN** the check passes whatever the body says

### Requirement: The close holds the acceptance report
The Close of the stage loop SHALL write the acceptance report to `evidence/acceptance-report.md`
(eight sections, plain British English, two pages, with the demo rule of
`verification-validation.md`) and open it as the PR `docs: <id> acceptance report`, which the lead
SHALL NOT merge without the owner's `accept` or standing acceptance (DEC-10, D-8, #707).

#### Scenario: The last stage merges
- **WHEN** the last stage of EPIC `x` has merged and the precheck prints `x close - close`
- **THEN** the lead opens the PR `docs: x acceptance report` and ends without merging it

#### Scenario: The report is unanswered
- **WHEN** the close PR is open and the owner has not replied
- **THEN** the EPIC reads as live and no session is started for it

### Requirement: A standing acceptance is the owner's, for one EPIC
The lead SHALL accept an EPIC without the owner's reply only when the last `standing acceptance` line of
its `evidence/decisions-log.md` reads `on`, logged from the owner's own message naming that EPIC, and
the acceptance report has at least one criterion and every one passes. A last line that reads `off`
withdraws it. Otherwise the close PR SHALL wait for the owner (#707).

#### Scenario: Every criterion passes
- **WHEN** the owner switched the standing acceptance on for `x` and every criterion of its report reads pass
- **THEN** the lead writes `evidence/acceptance.md` quoting the owner's line, merges the close PR and goes on with the close

#### Scenario: One criterion was not run
- **WHEN** the standing acceptance is on for `x` and one criterion of its report was not run
- **THEN** the close PR stays open and the lead names that criterion there and asks the owner for `accept x` or `reject x: ...`

#### Scenario: The owner withdraws it
- **WHEN** the log of `x` has an `on` line and, after it, an `off` line
- **THEN** the close PR stays open until the owner replies, also when every criterion passes

#### Scenario: It is switched on when the close PR is already open
- **WHEN** the owner switches it on for `x` and the close PR of `x` is open and unanswered
- **THEN** the session that gets the message logs the line and applies the standing acceptance itself

### Requirement: Accept and reject close the EPIC
On `accept <id>` the lead SHALL add `evidence/acceptance.md`, merge the close PR, run the docs stage,
then the archive, then the close-out. On `reject <id>: ...` it SHALL log the rejection in
`evidence/decisions-log.md` and plan a fix stage (DEC-10, D-8). A stage PR that is still open at the
`reject` SHALL stay a draft, and the fix SHALL be built on it (#924).

#### Scenario: The owner accepts
- **WHEN** the owner replies `accept x`
- **THEN** the lead merges the close PR, runs the docs stage, the archive and the close-out, in that order

#### Scenario: The owner rejects
- **WHEN** the owner replies `reject x: demo fails`
- **THEN** the lead logs the rejection and plans a fix stage, and archives nothing

#### Scenario: The owner rejects while the stage PR is open
- **WHEN** the owner replies `reject x: two runs fail` and the last stage's PR of `x` has not merged
- **THEN** the lead keeps that PR as a draft, builds the fix on it and opens no second PR

### Requirement: The close-out follows the archive
After the archive PR of an EPIC merges, the lead SHALL run the close-out of `meaningfy-git-workflow`,
and the Assessment session SHALL run the census and no cleanup (`branch-discipline` DEC-3, DEC-4).

#### Scenario: The EPIC is archived
- **WHEN** the archive PR of `x` has merged
- **THEN** the lead runs the close-out for `x`, and a later census reports nothing for `x`

### Requirement: Branch mechanics in the delivery method are cited
`epic-delivery` SHALL point to `meaningfy-git-workflow` for the location, the names, the resync after
a stage merge and the task branches of parallel builders, and SHALL state none of them itself.

#### Scenario: A stage with parallel builders
- **WHEN** a stage runs two builders at once
- **THEN** the brief of each names its task branch and child worktree as `meaningfy-git-workflow` defines them

### Requirement: Prepare takes the claim before updating
At Prepare the lead SHALL create `.worktrees/<id>` if missing, take the worktree claim (kind `stage`,
with the task), and only then update the worktree. It SHALL release the claim after the hand-over
push and before `gh pr merge` (D-6).

#### Scenario: The claim is refused
- **WHEN** another session holds a live claim on `.worktrees/x`
- **THEN** the lead ends with one line naming the holder and writes nothing

### Requirement: A builder brief names the source it follows
The builder brief SHALL hold a `Source:` line: the specification or reference implementation the task
follows, by path or URL, or "none". The builder SHALL report each deviation from it as a substitution.

#### Scenario: A task that ports an algorithm
- **WHEN** the lead briefs a task that ports a published algorithm
- **THEN** the brief's `Source:` line names the publication or the implementation to follow

### Requirement: A ban in a brief names its purpose
A ban in a builder brief SHALL state its purpose and how the result is checked, so that work which
keeps the words and defeats the purpose fails the check.

#### Scenario: A ban on special-casing test inputs
- **WHEN** the lead forbids code that depends on the names of the test inputs
- **THEN** the brief says that no rule may serve one known input, by name or by any other property, and
  how that is checked

### Requirement: The checker fails evidence that does not cover its item
The stage checker SHALL answer "no" on an item when the mechanism asked for was replaced and no decision
allows it, when the gate evidence names no commit or a file the item covers changed after that commit,
or when a branch or threshold exists only for one known test input. Evidence on an earlier commit SHALL
count when no file the item covers has changed since (`evidence-scope` design D-3).

#### Scenario: A replaced mechanism
- **WHEN** an item's result is right, by another mechanism than the brief named, and no decision allows it
- **THEN** the checker answers no and names the replacement

#### Scenario: A replacement that a decision allows
- **WHEN** the same replacement is recorded in a decision of `design.md`
- **THEN** the checker answers yes and cites the decision

#### Scenario: Evidence older than its file
- **WHEN** the gate ran on one commit and a later commit of the stage changed a file the item covers
- **THEN** the checker answers no and names both commits

#### Scenario: An earlier commit with nothing changed since
- **WHEN** the gate ran on the task's commit and only the hand-over note changed after it
- **THEN** the checker accepts the evidence

### Requirement: Two implementations are compared on generated inputs
Where a second implementation exists, the adversarial tester SHALL compare the two on small generated
inputs and reduce each disagreement, as `test-strategy`'s `check-scope.md` says. This SHALL NOT change
when the tester runs.

#### Scenario: A port with its original at hand
- **WHEN** the tester runs on a stage that ports a tool whose original can be executed
- **THEN** its report lists the disagreements found, each reduced to its smallest input

### Requirement: A hand-over's Open lists only what blocks the next stage
A hand-over note's *Open* SHALL list only what blocks the next stage, or "none"; checks the owner
makes after the fact SHALL stay in `tasks.md` *Open todos* and not be listed under *Open*, because
an unattended start of the next stage reads *Open* (initiative-flow DEC-18).

#### Scenario: A check after the fact that does not block
- **WHEN** a stage ends with an owner's `@manual` feature run still to do and nothing else pending
- **THEN** *Open* reads "none" and the run stays an unticked item in `tasks.md` *Open todos*

#### Scenario: A question that blocks
- **WHEN** the next stage needs the owner's choice between two libraries
- **THEN** *Open* names the question with its options and recommendation, and the next stage does not start

### Requirement: The lead runs the setup check at an EPIC's start
Where the repository has the target, the lead SHALL run `make check-setup` in Prepare of stage 1,
and in a stage whose sync with `develop` changed `QUALITY_VERSION`. The lead SHALL ask nobody about
drift: the lines go to the PR body and the close report as follow-ups, and the EPIC fixes none.

#### Scenario: Drift found
- **WHEN** the setup check prints a pin behind in stage 1
- **THEN** the line is in the PR body's follow-ups and the stage goes on without a question

#### Scenario: A repository without the target
- **WHEN** the Makefile has no `check-setup` target
- **THEN** the lead skips the step and writes one line saying so in the PR body

### Requirement: In a Critical project the tester reports surviving mutants
In a project whose tier is Critical, from LARGE up, the adversarial tester SHALL run
`make mutate-changed` in its run right after the riskiest task, on that task's commit range; a MEDIUM
EPIC SHALL get the run only by a recorded `D-n`.

#### Scenario: A MEDIUM EPIC without a recorded decision
- **WHEN** the tester runs on a stage of a MEDIUM EPIC in a Critical project, and no `D-n` asks for mutation
- **THEN** it runs no mutation and its report says `mutation: no` with that reason

#### Scenario: A Standard project
- **WHEN** the tester runs on a stage of a Standard-tier project
- **THEN** it runs no mutation and its report holds no survivor rows

### Requirement: The mutation report and its rows
The adversarial tester's report SHALL hold the count line of the mutation run, or `mutation: no` with
the reason when the run did not take place or failed, and SHALL say why when
mutants stayed undecided, changed files were untested, or no mutant was killed or survived. It SHALL hold one row per survivor the
target prints, each ending as killed (the name of the new test the tester wrote), equivalent (a
non-empty reason) or open.

#### Scenario: A survivor the tester kills
- **WHEN** the target prints a survivor and the tester writes a test that fails on that mutant
- **THEN** the report's row for it says killed and names the test

#### Scenario: An equivalent mutant
- **WHEN** a survivor only changes the text of a problem response's message
- **THEN** the report's row says equivalent with that reason, and the lead returns no report for it

#### Scenario: A run that decided nothing
- **WHEN** the target prints no survivor and counts no killed mutant, or counts undecided mutants or untested files
- **THEN** the report holds the count line and the reason, and does not call the changed code clean

### Requirement: The lead reads every survivor row
When the survivor rows pass the line limit of the adversarial tester's report, the rows SHALL go to a
file that git ignores, and the report SHALL give the file's path, the count of each ending and the open rows. The lead
SHALL read every row, in the file too, and SHALL return as incomplete a report with a missing row, a
row without an ending, or an equivalent row without a reason.

#### Scenario: An equivalent row without a reason
- **WHEN** a row of the tester's report, or of its rows file, says "equivalent" with nothing after it
- **THEN** the lead returns the report as incomplete

#### Scenario: More rows than the report holds
- **WHEN** the survivor rows would take the tester's report past its line limit
- **THEN** the report gives the path of a file that holds all rows, the three counts and the open rows

### Requirement: Open rows follow the floor and lower tiers run no mutation
The lead SHALL decide the open survivor rows under the severity floor of review findings. Below the Critical tier no mutation run SHALL take place
(mutation-on-changed-code DEC-1, DEC-4, DEC-5).

#### Scenario: An open survivor
- **WHEN** the tester neither kills a survivor nor judges it equivalent
- **THEN** the row says open and the lead decides it under the floor

### Requirement: The tester may run a runtime type check in a Critical project
In a Critical-tier project the tester's brief SHALL offer one optional step: the tests under
beartype's import hook. A type violation SHALL become a test the tester writes; a tool error SHALL be
one report line. The step SHALL NOT block the stage or run in production code
(mutation-on-changed-code DEC-8).

#### Scenario: A type violation
- **WHEN** a function returns a value its type hint does not allow, under the import hook
- **THEN** the tester writes a test from it and reports the test

#### Scenario: A tool that fails to run
- **WHEN** beartype cannot be installed
- **THEN** the report holds one line saying so, and the stage goes on

