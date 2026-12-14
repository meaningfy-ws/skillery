# epic-delivery Specification

## Purpose
How a gated PLAN is delivered by a lean agent team: the main session leads and alone talks to the
developer, the loop of a stage scales with the EPIC's appetite, people validate once per EPIC, and a
library gap is handled by who owns the library.
## Requirements
### Requirement: One lead talks to the developer
In an epic session the main session SHALL act as the lead: it alone SHALL talk to the developer,
record decisions, write briefs, read each diff and each member's report, commit, file issues in our
libraries, keep the spine and docs current and archive the change. A member subagent SHALL NOT ask
the developer, commit or file an issue; it SHALL report what it needs to the lead (DEC-1, DEC-5).
Open questions SHALL go to the developer together in one round, unless an answer changes the next
question (lean-delivery DEC-6).

#### Scenario: A member needs a decision
- **WHEN** a builder meets an open decision during its task
- **THEN** it reports the question to the lead and does not ask the developer
- **AND** the lead asks the developer with each term explained, the options, and one recommended

#### Scenario: Several open questions
- **WHEN** the lead holds three open questions, none depending on another's answer
- **THEN** it asks them in one round

### Requirement: The loop scales with the appetite
The loop of a stage SHALL be Prepare, Build, Challenge, Decide and fix, Check, Merge, and the
Challenge and Check steps SHALL scale with the EPIC's appetite as the review set of the
epic-delivery workflow file in `epic-delivery` states for each appetite: every stage of every
appetite one run `correctness`+`design`; from LARGE up, no run for a small stage that is not the
last build stage, has no recorded risk, touches no security surface and adds at most the file's
`small_stage.max_added_lines` lines, the lead writing the count in the PR body. The count SHALL be
every added line outside the top-level folders the file's `small_stage.exclude` lists (`tests/`
and `docs/` in the default file), whatever the file type, Markdown included, and the navigator
SHALL count the same lines; from MEDIUM up, the last build stage the epic-end set in its place: `correctness` and
`design` as two runs over the last stage's own diff, every file listed by at least two of the
EPIC's pull requests, the open last-stage one included, the full diff of the stages whose review
was skipped, the changed docs and the spec deltas, with the accepted findings of earlier stages. A
security surface is a diff that touches access control, input parsing at a trust boundary,
secrets, a subprocess, or serving files; the lead SHALL judge it in Prepare of every stage and
record the answer in one line of the PR body. The checker SHALL test that line against the diff and
the definition; on "yes" it SHALL also check that a tester result line exists; a wrong or missing
line, or "yes" with no tester line, SHALL be an unmet item, and the tester SHALL then run before
the merge. The checker SHALL also check that each Critical of the tester or CI accepted before the
check has its `role=late` result line; a missing one SHALL be an unmet item. A Critical accepted
after the check SHALL get its line from the lead when it is accepted. On a security surface the adversarial tester SHALL
run, briefed with the security checklist of the `security` lens's region. From LARGE up, when a
risk is recorded for the stage, that is a `RISK-` row of the PLAN that names the stage or its files,
or a decision the lead records in Prepare, the deep review SHALL run in place of the stage's set:
`correctness`, `design` and `security`, with the UX lens when screens changed. A grouped run SHALL
report its findings per lens id. The checker and the cold reader SHALL be one subagent when the
stage changed no how-to page, and two when it did; a stage without a review run SHALL keep its
checker. The adversarial tester SHALL be opt-in: none at TINY and SMALL, and at MEDIUM and above
only when its condition holds, a security surface being one. That file SHALL be the only statement
of which review set each appetite gets; `epic-delivery`, its references, `meaningfy-code-review`,
`guardrails` and the docs SHALL point to it, and worked examples and tests MAY illustrate it
(review-restructure DEC-2, DEC-4 to DEC-6, D-2, D-3, D-8; delivery-economy DEC-14, DEC-16 to
DEC-18, D-5).

#### Scenario: A SMALL EPIC
- **WHEN** a SMALL EPIC's stage is built
- **THEN** one run through `correctness` and `design` reviews it, and no checker or tester is dispatched

#### Scenario: A MEDIUM stage with no recorded risk
- **WHEN** a MEDIUM stage that is not the last build stage, adds 400 lines and changed no how-to page is built, and no risk is recorded for it
- **THEN** one run `correctness`+`design` reviews it, reporting per lens id, followed by one checker that also reads as the cold reader

#### Scenario: A small stage of a large EPIC
- **WHEN** a stage of a VERY LARGE EPIC that is not its last adds 90 lines outside tests and docs, with no recorded risk and no security surface
- **THEN** no review run is dispatched, the PR body says "review: skipped (small stage)" with the count, and the checker runs

#### Scenario: A large stage of Markdown
- **WHEN** a stage of a LARGE EPIC that is not its last adds 1,044 lines of Markdown under `skills/`, with no recorded risk and no security surface
- **THEN** the count is 1,044, the stage is not small, and it gets its `correctness`+`design` run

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

#### Scenario: The checker confirms the security line
- **WHEN** the PR body says "security surface: yes", the diff changes an access check, and a tester result line exists
- **THEN** the checker marks the line met

#### Scenario: A wrong or missing security line
- **WHEN** the PR body says "security surface: no" for a diff that parses uploaded files, or says "yes" with no tester result line
- **THEN** the checker reports an unmet item, and the tester runs before the merge

#### Scenario: A late Critical with no line
- **WHEN** the lead accepted a Critical from the tester and the PR body's `Results` holds no `role=late` line for it
- **THEN** the checker reports an unmet item, and the lead adds the line before the merge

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

### Requirement: People validate once per EPIC
The developer SHALL NOT be asked to sign off the scenarios: the developer's test-scenario interview
while planning, the traceability check and the acceptance demo validate them. The acceptance demo SHALL be offered once per
EPIC that delivers or changes a use case, after its last build stage and before the docs stage and
the archive. Below LARGE the developer MAY skip it, and the skip (who, why, date) SHALL be recorded in `evidence/acceptance.md`; at LARGE,
VERY LARGE and HUGE it SHALL run. Agents SHALL NOT mark a validation step as done on the
developer's behalf. The demo is provisional until its first run is recorded; the validation review
stays provisional until an iteration ends (lean-delivery DEC-8; review-restructure DD-5).

#### Scenario: Acceptance after the last stage
- **WHEN** the last build stage of a LARGE EPIC that delivers a use case is merged
- **THEN** the lead demonstrates it against the success measure and records the developer's verdict in `evidence/acceptance.md` before the docs stage and the archive

#### Scenario: A SMALL EPIC's demo is skipped
- **WHEN** the developer skips the demo of a SMALL EPIC that changed a use case
- **THEN** `evidence/acceptance.md` records who skipped it, why and when, and the lead archives

### Requirement: Dependencies are handled by ownership
A shortcoming in one of our libraries SHALL stop the affected task, be reported upstream as an
issue and SHALL NOT be worked around. A shortcoming in an external library SHALL be resolved by a
decision recorded in `design.md` among contributing upstream, forking and releasing from the
Meaningfy GitHub, or a local workaround isolated in one adapter with a removal issue. A choice known
at planning SHALL be the developer's, in planning's closing round; one met in building SHALL take the
lead's recommendation as a `D-n` with its undo, except that a new dependency, a fork or a
contribution to the foreign project is a scope change and SHALL be asked (DEC-8; flow-delivery DEC-5, D-5).

#### Scenario: Our library lacks a capability
- **WHEN** a builder finds that a Meaningfy library lacks a needed capability
- **THEN** the task is marked blocked by the upstream issue and no workaround is written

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
the review set per appetite and how reviewers, checkers and testers are recognised. Its full-gates
gate SHALL be named `full-gates` and SHALL match the target `project-setup` scaffolds; a repository
SHALL set its own command through `extends`. It SHALL cite skills by name (DEC-1, DEC-13;
lean-delivery DEC-13, DEC-16). The file SHALL be the single source of the review set per appetite.

#### Scenario: The review set the band checks
- **WHEN** navigator checks a SMALL EPIC's reviewer count
- **THEN** it reads the count from the epic-delivery workflow file in `epic-delivery`

#### Scenario: Acceptance is a phase
- **WHEN** every task of a change is ticked
- **THEN** the band shows `accept`, and the phase's gate passes when `evidence/acceptance.md` is written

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
a hand-over note SHALL write it before its first brief (proposal DEC-2, DEC-3). The mark SHALL stand
as a whole line, not inside a code block or a tool input, and a turn that dispatches a worker SHALL
repeat it in its last message (design D-22).

#### Scenario: A stage starts
- **WHEN** the lead starts stage 2 of change `x`
- **THEN** it writes `mark: change=x phase=deliver stage=2` before it briefs a worker

#### Scenario: A session resumes from a hand-over note
- **WHEN** a new session picks up a change from its hand-over note
- **THEN** the lead writes the mark line for the current stage before its first brief

#### Scenario: The turn that briefs a worker ends
- **WHEN** the lead's turn dispatches a worker
- **THEN** the turn's last message holds the mark line again, as a whole line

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
disputed re-label being settled as an unmet item is (below). A tester's test that failed on its first run for a finding
under the floor SHALL be deleted with the reason "under the floor". A stage SHALL have one fix
pass: the accepted findings fixed in one batch, then the full gates once and CI, or CI alone where
the merge policy makes it the full run. The fix pass SHALL
be one fixer whose brief carries `max_red_runs` (the PLAN MAY set it; default 3) and "one pass"; at
the bound the fixer SHALL stop and return the base report with `result: blocked`, the failing check
verbatim in one line, its hypothesis and what it tried in at most five lines. The lead SHALL then
send one fresh fixer briefed with that report, without asking; a second `blocked` report SHALL
stop the stage when the finding is Critical, and a third fixer SHALL NOT be dispatched on the same
finding. An item the checker finds unmet, a finding that arrives after the fix pass and a disputed
re-label SHALL each be fixed once, as a `D-n`, by one fixer and one full-gates run, without asking
and without a second fix pass; if that fails, the item SHALL become a follow-up issue, or stop the
stage when it is Critical. A red CI run or a refused merge SHALL NOT be a review round: only that failure is fixed and no new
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
- **WHEN** the fresh fixer briefed with a `blocked` report returns `blocked` again on a Critical finding
- **THEN** a Critical finding stops the stage, nobody is asked, and no third fixer is dispatched

#### Scenario: The checker finds an unmet item
- **WHEN** the checker finds an item of the fix pass unmet
- **THEN** the lead fixes it once as a `D-n` with one fixer and one full-gates run, asks nobody, and starts no second fix pass; if it fails again it becomes a follow-up issue, or stops the stage when Critical

#### Scenario: The checker disagrees with a re-label
- **WHEN** the checker does not agree that a re-labelled Warning is Critical
- **THEN** the lead settles it as an unmet item is: one fix as a `D-n`, then a follow-up issue or a stop, and asks nobody

#### Scenario: A late tester finding
- **WHEN** the tester's report arrives after the fix pass
- **THEN** its findings are settled as an unmet item is, and no second fix pass starts

#### Scenario: A red CI run
- **WHEN** CI is red after the fix pass or the merge is refused
- **THEN** only that failure is fixed, the hand-over note is re-committed last, and no new review finding is accepted

### Requirement: The adversarial tester runs on its condition
The adversarial tester SHALL NOT run at TINY or SMALL. At MEDIUM and above, when the PLAN has an
`## Invariants` section, it SHALL run when the stage changed code and a row of that section for
that code has the tester as its test (its Test cell starts with `tester`), or when the stage
touches a security surface. A PLAN without an `## Invariants` section SHALL keep today's rule: the
tester on every stage from LARGE up, and below that only on a stage that touches a security
surface. When a security surface makes the condition hold, the brief SHALL carry the security
checklist of the `security` lens's region and SHALL ask for the attacks to be written as tests. In
Prepare the lead SHALL judge the condition and record the answer in one line of the PR body. From
LARGE up, when the condition holds, the lead SHALL also name in Prepare the stage's riskiest task
(the one that adds an invariant, a write order, concurrent writes or a security boundary); the
tester SHALL run on that task's diff right after its commit, and at Challenge again only if the
rest of the stage still meets the condition. Its findings SHALL be decided at step 4 with the
others, except a Critical one that blocks the next task, which goes to a fixer before the next
brief (issue #144). This requirement and the stage loop's Prepare SHALL be the one definition of
the condition; the workflow file's `tester` wording SHALL only point to Prepare (DEC-3, D-5;
review-restructure DEC-6, D-3).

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

#### Scenario: The riskiest task of a LARGE stage
- **WHEN** a LARGE stage of six tasks meets the condition and task 3 adds an invariant with a two-step write order
- **THEN** the lead names task 3 in Prepare, the tester runs on task 3's diff right after its commit, and at Challenge it runs again only if tasks 4 to 6 still meet the condition

#### Scenario: A blocking finding after the riskiest task
- **WHEN** the tester's run after the riskiest task finds a Critical defect that the next task builds on
- **THEN** the lead sends a fixer before briefing the next task, and every other finding waits for step 4

#### Scenario: A security surface at MEDIUM
- **WHEN** a MEDIUM stage whose `## Invariants` rows name no tester adds a check on who may read a file
- **THEN** the tester runs, and its brief carries the `security` checklist and asks for its attacks as tests

### Requirement: A challenge or check result ends in one line
The report of a tester, a reviewer and the checker SHALL end in one result line, so that a script
can read what a round found. The worker SHALL write it with `accepted=-`; the lead SHALL write it
again under a `Results` heading in the stage's pull request with the number accepted. A grouped
run SHALL write one line per lens id. The lead's line MAY carry `critical=<n>`, the accepted
Criticals; when it is absent, `accepted` SHALL be read as Criticals, since the floor accepts only
Criticals, and the lead SHALL write it when the developer chose the option to fix every finding.
Only the lead SHALL write the form `role=late`, which records a Critical accepted from anything
but a reviewer run of its stage, its lens named by the id map from the region the finding belongs
to. The lines MAY also stand, outside code fences, in a change's `evidence/review-cost.md` or
`evidence/acceptance.md`, in the same form, and lines that name L1 to L5 SHALL stay legal. A report
without the line is incomplete and the lead SHALL return it without re-running anything. This
requirement SHALL be the one definition of the line (review-restructure DEC-8, D-5;
delivery-economy DEC-18):

```text
result: stage=<s> role=tester tests=<n> failed-first=<n> findings=<n> accepted=<n|->
result: stage=<s> role=reviewer lens=<correctness|design|security> findings=<n> accepted=<n|-> [critical=<n>]
result: stage=<s> role=checker verdict=<pass|fail> findings=<n> accepted=<n|->
result: stage=<s> role=late source=<checker|tester|ci|after-merge> lens=<correctness|design|security> findings=<n> accepted=<n>
```

#### Scenario: A reviewer report
- **WHEN** a reviewer finishes
- **THEN** its report ends with its `role=reviewer` line and `accepted=-`

#### Scenario: A grouped run
- **WHEN** a `correctness`+`design` run finishes
- **THEN** its report ends with one line for `correctness` and one for `design`

#### Scenario: The lead writes the lines again
- **WHEN** the lead has decided which findings to accept
- **THEN** the pull request body holds each line with `accepted=<n>` under `Results`

#### Scenario: The fix-everything option
- **WHEN** the developer chose to fix every finding and the lead accepts one Critical and four Warnings
- **THEN** the lead's line carries `accepted=5 critical=1`

#### Scenario: A late Critical
- **WHEN** the tester finds a Critical in `design` after the stage's review runs
- **THEN** the lead writes `result: stage=2 role=late source=tester lens=design findings=1 accepted=1`

#### Scenario: A report with no result line
- **WHEN** a worker's report ends without the line
- **THEN** the lead returns it as incomplete and re-runs no gate

### Requirement: The lead stays small
One session SHALL deliver one EPIC. The lead SHALL apply a light chore itself: a finding that
changes at most ten lines in files the lead has already read in this stage and needs no new test,
applied with Edit, the commit body naming it as `lead-fixed: <finding id>`. Every other finding
SHALL be a fixer brief. The lead SHALL run independent spawns in one message, and every brief
SHALL end with the report shape: the base report, its purpose extension and the line cap from
`session-thresholds.json`. The lead SHALL compact at a safe point once its context passes
`compact_offer_tokens`. The lead SHALL read a builder's diff as `git diff --stat` and spot-check
the files the report names; the checker reads the diff in full. The lead SHALL read several known
files in one call, and reading that would cross more than a few files SHALL go to an exploring
subagent (DEC-7, DEC-13, D-6, D-8).

#### Scenario: A one-line fix
- **WHEN** a finding changes one line of a file the lead read this stage and needs no new test
- **THEN** the lead applies it with Edit and the commit body carries `lead-fixed: <finding id>`

#### Scenario: A finding that needs a test
- **WHEN** a finding changes six lines but needs a new test
- **THEN** the lead briefs a fixer and does not edit the file itself

#### Scenario: Three independent builders
- **WHEN** a stage has three tasks that share no file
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

### Requirement: An epic session starts from a gated PLAN
An epic session SHALL start from a PLAN that is already gated and SHALL plan nothing. The Sessions
table SHALL NOT list "the PLAN finished and gated" as epic-session output, and the Planner row of
the team SHALL read "Shaping only (an `epic-planner` session)". The `ready` phase of the delivery
workflow SHALL stay and SHALL check that the PLAN arrived gated; the `apply` phase SHALL NOT list
`clarity` among its gates, because gate state is per session and a fresh delivery session would be
pushed toward a third clarity run (DEC-19, D-17).

#### Scenario: A session opens on a gated PLAN
- **WHEN** a lead opens an epic session
- **THEN** it reads the gated PLAN and starts Stage 1's Prepare, and derives no PLAN

#### Scenario: A fresh session at the apply phase
- **WHEN** a fresh delivery session reaches the `apply` phase of a PLAN gated in an earlier session
- **THEN** the band does not warn that the clarity gate has not run

#### Scenario: A PLAN that is not gated
- **WHEN** the `ready` phase finds the PLAN not gated
- **THEN** the epic session does not start and the change returns to shaping

### Requirement: A stage's adversarial tests are distilled before the stage merges
The tester's report SHALL name, for each new adversarial test, the scenario or error-matrix row it
attacks and whether it failed on its first run. In step 4 of the stage loop (Decide and fix),
after the lead has decided the findings, the builder of the stage's one fix pass SHALL sort them by this
rule and return the kept and the deleted list, and the lead SHALL confirm the lists. The
builder's report SHALL also list the refactoring opportunities it saw while sorting; it SHALL
implement none of them, and they SHALL NOT widen the stage. Kept: a test that failed on its first run and whose finding was accepted, a
test that alone covers a scenario or an error-matrix row, and one property per invariant the
PLAN's design names that no kept test already proves. Every other test SHALL be deleted in that
pass, before the gate run that checks it, and listed in the stage's pull request with its reason;
a property that repeats a kept test SHALL be deleted with the reason "already proven by" and the
test's name. The sort SHALL NOT add a fix
pass or a gate run to the stage. The severity floor of `delivery-process-and-tools` DEC-4 applies
to the tester's findings: a test that failed on its first run and whose finding is under the
floor SHALL be deleted with the reason "under the floor". When no finding is above the floor, the
sort SHALL be the whole fix pass. A deletion the lead does not confirm SHALL be restored by the
builder in the same pass. Kept tests SHALL be in
files named by feature (test-suite-care DEC-3, revised 2026-11-14; design D-12, D-35, D-38, D-46;
delivery-process-and-tools DEC-4; harden-checks-and-tests DEC-16, design D-56).

#### Scenario: Deciding a stage's adversarial tests
- **WHEN** the lead decides the findings of a stage whose tester wrote forty adversarial tests, three of which found a defect
- **THEN** the builder of the stage's one fix pass moves those three and any that alone cover a scenario into files named by feature, returns the kept and the deleted list with a reason per dropped test, and the lead confirms the lists before the gate run that checks the pass

#### Scenario: A test that attacks nothing named
- **WHEN** the tester's report gives "none" as the scenario of a test that passed on its first run
- **THEN** the builder lists it as deleted, unless it is the one property kept for an invariant the PLAN's design names

#### Scenario: A property already proven by a kept test
- **WHEN** the tester, run right after the riskiest task, wrote a property for an invariant that a later builder's test of the same stage also asserts, and the property passed on its first run
- **THEN** the builder deletes the property with the reason "already proven by" and that test's name

#### Scenario: A refactoring opportunity seen while sorting
- **WHEN** the builder sees, while sorting, that four of the kept tests repeat the same set-up
- **THEN** its report lists that as a refactoring opportunity, and it changes nothing beyond moving the kept tests

#### Scenario: A finding under the floor
- **WHEN** a tester's test failed on its first run and its finding is under the severity floor
- **THEN** the test is deleted and the pull request gives "under the floor" as its reason

#### Scenario: A stage with no finding above the floor
- **WHEN** every finding of a stage is under the floor
- **THEN** the sort is the whole of the stage's fix pass, and the gate run checks it

#### Scenario: A deletion the lead does not confirm
- **WHEN** the lead does not confirm a deletion on the builder's deleted list
- **THEN** the builder restores that test in the same pass, and no second pass follows

#### Scenario: A rejected finding
- **WHEN** a tester's test failed on its first run and the lead rejects its finding as not a defect
- **THEN** the test is deleted and the pull request gives the rejection as its reason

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
section, or per error-matrix row of the stage where the PLAN has none. For each property it SHALL
name the existing test and assert that already proves it, and SHALL write a test only where none
does (testing checklist, the minimal set rule). Its report SHALL hold one row per property and
per test added: what it attacks, the test (new or existing), the method, and whether it failed on
its first run. A report on a Python stage without these rows is incomplete and the lead SHALL
return it. Where a stage changes no Python code, the tester SHALL say so and report the edge
cases it tried instead. The tester remains a brief for `implementer` (harden-checks-and-tests
DEC-9, DEC-14, DEC-16).

#### Scenario: A stage that changes a parser
- **WHEN** the tester is dispatched on a stage that changed a parser and its serialiser, and no test proves the round trip
- **THEN** its report has a row for the round-trip property with the Hypothesis test it wrote and whether it passed

#### Scenario: A stage with an OpenAPI contract
- **WHEN** the stage changed an endpoint of a service that has an OpenAPI contract
- **THEN** the tester runs Schemathesis against that contract and reports the result

#### Scenario: A report without property rows
- **WHEN** a tester's report on a Python stage lists tests and has no property rows
- **THEN** the lead returns it as incomplete

#### Scenario: A stage without Python code
- **WHEN** the tester is dispatched on a stage that changed only skill files
- **THEN** its report says no property-based method applied and lists the edge cases it tried

#### Scenario: An invariant already proven
- **WHEN** the builder's test `test_order_total_is_never_negative` already asserts the stage's invariant "an order total is never negative"
- **THEN** the tester writes no test for it, and its report's row names that test and its assert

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

### Requirement: One session runs an EPIC from its first stage to its archive
The lead SHALL write `openspec/changes/<id>/handover.md` as the last commit of each stage's pull
request, after the check and before the merge command, with five headings and nothing else: Done,
Decided since the PLAN (the `D-n` ids only), Open, Next and Prompt, last. It SHALL point to
`design.md` and SHALL NOT copy decisions from it. The template SHALL live once, as
`skills/epic-delivery/assets/templates/handover.md`. After the merge the lead SHALL offer the
compaction in one line, `/compact` with the note's path, the next stage and the open `D-n` as the
focus, SHALL NOT wait for it, and SHALL start the next stage's Prepare in the same session; the
compaction is the developer's command, and when nobody types it the automatic compaction is the
fallback, safe because the state is in the note and the commits; after the last build stage it SHALL run accept, docs and archive in the
same session. The note SHALL be the resume point: when the session ends or idles past
`idle_reset_minutes`, a fresh session SHALL start from its Prompt. A new EPIC SHALL start in a fresh
session (flow-delivery DEC-3, D-4).

#### Scenario: A stage merges and the next one starts
- **WHEN** stage 1's pull request is merged by the merge command
- **THEN** the lead offers `/compact` with the note as the focus in one line and, without waiting, starts stage 2's Prepare in the same session; nobody is asked

#### Scenario: The session ended between stages
- **WHEN** the session ended after stage 1's merge and a new session is given only the note's prompt and the change folder
- **THEN** it reaches stage 2's first brief without asking what was decided and without reading `inputs/` or archived changes

#### Scenario: The last stage merges
- **WHEN** the last build stage merges
- **THEN** the same session runs the acceptance demo, the docs decision and the archive

#### Scenario: A note that copies the design
- **WHEN** a note restates decisions of `design.md`
- **THEN** the template is cut back to `D-n` ids and pointers

### Requirement: The lead holds the grant by default and building asks nothing
In building the lead SHALL hold, by default, the developer's grant to commit, push, open the pull
request and merge for the EPIC, within the repository's merge policy (`merge-on: ci` when the
repository names none) and the grant's existing limits. The developer MAY withdraw it for one named
EPIC. The lead SHALL ask the developer only for a scope change or a breaking change to a public
interface. Every other choice SHALL take the PLAN's recommendation, or the lead's where the PLAN has
none, recorded as a `D-n` with its undo under `## Delivery decisions`. A stage that cannot finish
inside the PLAN SHALL stop, not ask: a Critical finding still open after the second fixer, a merge
refused three times, or a stage blocked as a whole by our library; the lead writes it under Open in
`handover.md`, commits, pushes and ends the session (flow-delivery DEC-4, DEC-5, D-5).

#### Scenario: A choice in building
- **WHEN** a stage meets a choice the PLAN did not settle that changes no scope and no public interface
- **THEN** the lead takes its recommendation as a `D-n` with its undo, and asks nobody

#### Scenario: A scope change in building
- **WHEN** a fix would add a capability the EPIC's no-gos exclude
- **THEN** the lead asks the developer before going on

#### Scenario: A stage that cannot finish
- **WHEN** a Critical finding is still open after the second fixer
- **THEN** nothing is merged; the lead writes the finding under Open in `handover.md`, commits, pushes and ends the session

#### Scenario: The grant withdrawn
- **WHEN** the developer has withdrawn the grant for the EPIC
- **THEN** the lead asks before each commit and merge, as the merge requirement says without a grant

#### Scenario: A HIGH impact at stage start
- **WHEN** the impact run at Prepare reports HIGH for a task
- **THEN** the lead splits the task, records the split as a `D-n` and briefs the parts, without asking

### Requirement: One task per brief
A builder brief SHALL carry exactly one task of `tasks.md`; the lead SHALL NOT merge two tasks into
one brief. A brief that runs past `task_target_minutes` or `task_target_tool_calls` of
`guardrails/assets/session-thresholds.json` SHALL be noted under Open in the hand-over note; nothing
SHALL stop the builder mid-run (flow-delivery DEC-6, D-6).

#### Scenario: Three small tasks
- **WHEN** a stage has three tasks of one file each
- **THEN** the lead sends three briefs, one task each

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

