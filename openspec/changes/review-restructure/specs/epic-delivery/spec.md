## MODIFIED Requirements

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

### Requirement: People validate once per EPIC
The developer's test-scenario interview while planning, the traceability check and the acceptance
demo validate the scenarios; the developer SHALL NOT be asked to sign them off. The acceptance demo SHALL be offered once per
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
