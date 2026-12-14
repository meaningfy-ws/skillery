## ADDED Requirements

### Requirement: Gates and tests print a verdict, not a log
Every gate or test an agent runs SHALL go through `skills/epic-delivery/scripts/quiet-gate.sh <log>
<cmd...>` or an equivalent project wrapper (`make validate-quiet`, the task gate). The wrapper SHALL
write the whole output to `<log>`, SHALL print at most 25 lines to its caller, stdout and stderr
together, namely `PASS|FAIL <cmd> @<sha7> log:<path>` plus, on FAIL, at most 20 failure lines (the
lines that match a failure pattern, and the last 20 lines of the log when none matches), and SHALL
exit with the command's exit code. The verdict SHALL name the commit it ran on, and on a dirty
working tree the sha SHALL read `@<sha7>+dirty`. A run past the timeout (`QUIET_GATE_TIMEOUT`) SHALL
print `FAIL <cmd> timeout`. Logs SHALL live under `.gates/`, which is git-ignored, and a log that is
missing SHALL still leave the verdict printed. No agent SHALL read a log in full or send a subagent
to read one; the lead's context SHALL receive the verdict line only (DEC-11, D-1, INV-2, INV-4).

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

#### Scenario: A run past the timeout
- **WHEN** the wrapped command runs past `QUIET_GATE_TIMEOUT`
- **THEN** the wrapper prints `FAIL <cmd> timeout` and exits non-zero

#### Scenario: A dirty tree
- **WHEN** the working tree has uncommitted changes when the gate runs
- **THEN** the verdict reads `@<sha7>+dirty`, and no merge accepts it

#### Scenario: Logs are not committed
- **WHEN** a gate writes `.gates/s1.log`
- **THEN** `git status` does not list the log, because `.gates/` is git-ignored

#### Scenario: A command that cannot start
- **WHEN** the wrapped command is not found
- **THEN** the verdict reads `FAIL <cmd> @<sha7> log:<path>` with the shell's error line, and the exit code is non-zero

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
record the answer in one line of the PR body. (stage 2) From MEDIUM up a narrow verifier SHALL read the stage
after the fix pass: only the fix diff, the accepted findings and the brief items, and no full
re-read of the stage diff; the `correctness` lens SHALL carry traceability, each brief item,
decision and spec scenario of the stage having a change and a test, so that the verifier needs no
full read (DEC-8, D-7, D-8). Where a stage's review run is skipped, no lens carried traceability and
the verifier SHALL also read the stage diff. The verifier SHALL test the security line against the
diff and the definition; on "yes" it SHALL also check that a tester result line exists; a wrong or
missing line, or "yes" with no tester line, SHALL be an unmet item, and the tester SHALL then run
before the merge. The verifier SHALL also check that each Critical of the tester or CI accepted
before the check has its `role=late` result line; a missing one SHALL be an unmet item. A Critical
accepted after the check SHALL get its line from the lead when it is accepted. On a security surface
the adversarial tester SHALL run, briefed with the security checklist of the `security` lens's
region. From LARGE up, when a risk is recorded for the stage, that is a `RISK-` row of the PLAN that
names the stage or its files, or a decision the lead records in Prepare, the deep review SHALL run
in place of the stage's set: `correctness`, `design` and `security`, with the UX lens when screens
changed. A grouped run SHALL report its findings per lens id. The verifier and the cold reader SHALL
be one subagent when the stage changed no how-to page, and two when it did; a stage without a review
run SHALL keep its verifier. The adversarial tester SHALL be opt-in: none at TINY and SMALL, and at
MEDIUM and above only when its condition holds, a security surface being one. That file SHALL be the
only statement of which review set each appetite gets; `epic-delivery`, its references,
`meaningfy-code-review`, `guardrails` and the docs SHALL point to it, and worked examples and tests
MAY illustrate it (review-restructure DEC-2, DEC-4 to DEC-6, D-2, D-3, D-8; delivery-economy DEC-14,
DEC-16 to DEC-18, D-5; stage-sessions DEC-8).

#### Scenario: A SMALL EPIC
- **WHEN** a SMALL EPIC's stage is built
- **THEN** one run through `correctness` and `design` reviews it, and no verifier or tester is dispatched

#### Scenario: A MEDIUM stage with no recorded risk
- **WHEN** a MEDIUM stage that is not the last build stage, adds 400 lines and changed no how-to page is built, and no risk is recorded for it
- **THEN** one run `correctness`+`design` reviews it, reporting per lens id, followed by one verifier that also reads as the cold reader

#### Scenario: The verifier reads narrowly (stage 2)
- **WHEN** a MEDIUM stage's fix pass changed 30 lines and the review run accepted two findings
- **THEN** the verifier reads the 30-line fix diff, the two accepted findings and the brief items, and not the stage's full diff

#### Scenario: Traceability sits in the correctness lens (stage 2)
- **WHEN** a brief item of a MEDIUM stage has no change or no test in the diff
- **THEN** the `correctness` run reports it as a finding, and the verifier does not re-read the stage to find it

#### Scenario: A small stage of a large EPIC
- **WHEN** a stage of a VERY LARGE EPIC that is not its last adds 90 lines outside tests and docs, with no recorded risk and no security surface
- **THEN** no review run is dispatched, the PR body says "review: skipped (small stage)" with the count, and the verifier runs and also reads the stage diff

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
- **THEN** the verifier marks the line met

#### Scenario: A wrong or missing security line
- **WHEN** the PR body says "security surface: no" for a diff that parses uploaded files, or says "yes" with no tester result line
- **THEN** the verifier reports an unmet item, and the tester runs before the merge

#### Scenario: A late Critical with no line
- **WHEN** the lead accepted a Critical from the tester and the PR body's `Results` holds no `role=late` line for it
- **THEN** the verifier reports an unmet item, and the lead adds the line before the merge

#### Scenario: A one-stage EPIC
- **WHEN** a MEDIUM EPIC has one build stage
- **THEN** the epic-end set reviews its whole diff, since no stage's review saw it

#### Scenario: A LARGE EPIC with screens
- **WHEN** a stage of a LARGE EPIC that changed screens is built with a recorded risk
- **THEN** the three runs `correctness`, `design` and `security` and the UX lens review it, the tester on its condition, followed by the verifier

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
- **THEN** the verifier and the cold reader run as two separate subagents

#### Scenario: The scaling has one source
- **WHEN** a contributor looks up the review set of a MEDIUM EPIC in `epic-delivery`
- **THEN** the skill points to the workflow file, which states the run per stage, the epic-end set and the deep review, and no table in the skill repeats it

### Requirement: Each check runs once, at its moment, with one owner
`epic-delivery` SHALL list every check of a delivery in one table with its moment and its owner.
The full gates SHALL run once per stage, before the pull request, and again only if the fix pass
changed code; the verdict of each run SHALL name the commit it ran on (`merge-policy` spec, INV-2).
Under `merge-on: ci` with `ci-lanes: all` CI on the head commit SHALL be the second run. Before
the pull request the lead SHALL rely on the builders' task gates, and the fix pass SHALL re-run only
the narrow checks and the tests it touched, a failing test re-run until green. (stage 2) Delivery
SHALL run no GitNexus `impact` or `detect_changes` at stage start or before the stage commit (D-15): each task's impact lines SHALL be
pasted into `tasks.md` at planning (`epic-shape` spec), and the lead SHALL paste a task's lines, at
most ten, into its brief. Builders and reviewers SHALL run no GitNexus tool; the `design` lens SHALL
take blast radius from the brief. A new impact run is allowed only when a task's scope moves, never
per edit or per lens. A reviewer SHALL read the stage's gate verdict line and SHALL NOT re-run the
suite. No workflow phase SHALL repeat a check of the stage loop (DEC-4, DEC-6, DEC-11, D-7;
delivery-economy DEC-9, D-3; stage-sessions DEC-6).

#### Scenario: One fix after review
- **WHEN** the fix pass turns one test red and then green
- **THEN** only that test and the narrow checks are re-run, then the full gates once more through `quiet-gate.sh` with a verdict naming the new head

#### Scenario: A fix pass that changed no code
- **WHEN** the fix pass changed only the hand-over note or a doc
- **THEN** the full gates do not run again, and the verdict of the first run stands

#### Scenario: One fix where CI runs every lane
- **WHEN** the fix pass ends in a repository with `merge-on: ci` and `ci-lanes: all`
- **THEN** the touched tests and the non-test checks run locally and CI on the head commit is the full run

#### Scenario: Impact and change check
- **WHEN** (stage 2) the lead prepares a stage with three tasks and later commits it
- **THEN** it runs no `impact` at start or before the commit, and each brief carries its task's impact lines, at most ten, copied from `tasks.md`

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
recorded reason; the label, not the lens, decides, and the verifier SHALL judge each re-label, a
disputed re-label being settled as an unmet item is (below). A tester's test that failed on its first run for a finding
under the floor SHALL be deleted with the reason "under the floor". A stage SHALL have one fix
pass: the accepted findings fixed in one batch by one fixer, every finding a fixer brief and none
applied by the lead (DEC-3), then the full gates once more only if the pass changed code, and CI where
the merge policy makes it the full run. The fixer's brief SHALL carry `max_red_runs` (the PLAN MAY set it; default 3) and "one pass"; at
the bound the fixer SHALL stop and return the base report with `result: blocked`, the failing check
verbatim in one line, its hypothesis and what it tried in at most five lines. The lead SHALL then
send one fresh fixer briefed with that report, without asking; a second `blocked` report SHALL
stop the stage when the finding is Critical, and a third fixer SHALL NOT be dispatched on the same
finding. An item the verifier finds unmet, a finding that arrives after the fix pass and a disputed
re-label SHALL each be fixed once, as a `D-n`, by one fixer and, if that fixer changed code, one
full-gates run, without asking and without a second fix pass; if that fails, the item SHALL become a
follow-up issue, or stop the stage when it is Critical. Under `merge-on: ci` a red CI run or a
refused merge SHALL NOT be a review round: only that failure is fixed and no new finding is
accepted (DEC-4, DEC-12, D-5; delivery-economy DEC-7, D-7; stage-sessions DEC-3, DEC-4, D-6).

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

#### Scenario: A one-line finding
- **WHEN** a Critical finding changes one line of a file the lead has read
- **THEN** the lead briefs the fixer and does not edit the file itself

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
- **WHEN** the verifier finds an item of the fix pass unmet
- **THEN** the lead fixes it once as a `D-n` with one fixer, runs the full gates again if that fixer changed code, asks nobody, and starts no second fix pass; if it fails again it becomes a follow-up issue, or stops the stage when Critical

#### Scenario: The checker disagrees with a re-label
- **WHEN** the verifier does not agree that a re-labelled Warning is Critical
- **THEN** the lead settles it as an unmet item is: one fix as a `D-n`, then a follow-up issue or a stop, and asks nobody

#### Scenario: A late tester finding
- **WHEN** the tester's report arrives after the fix pass
- **THEN** its findings are settled as an unmet item is, and no second fix pass starts

#### Scenario: A red CI run
- **WHEN** the repository says `merge-on: ci` and CI is red after the fix pass or the merge is refused
- **THEN** only that failure is fixed, the hand-over note is re-committed last, and no new review finding is accepted

### Requirement: A challenge or check result ends in one line
The report of a tester, a reviewer and the verifier SHALL end in one result line, so that a script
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
delivery-economy DEC-18; stage-sessions DEC-8, D-7). The verifier's line keeps `role=checker`,
because the workflow role `checker` stays (D-7):

```text
result: stage=<s> role=tester tests=<n> failed-first=<n> findings=<n> accepted=<n|->
result: stage=<s> role=reviewer lens=<correctness|design|security> findings=<n> accepted=<n|-> [critical=<n>]
result: stage=<s> role=checker verdict=<pass|fail> findings=<n> accepted=<n|->
result: stage=<s> role=late source=<checker|tester|ci|after-merge> lens=<correctness|design|security> findings=<n> accepted=<n>
```

#### Scenario: A reviewer report
- **WHEN** a reviewer finishes
- **THEN** its report ends with its `role=reviewer` line and `accepted=-`

#### Scenario: A verifier report
- **WHEN** the verifier finishes
- **THEN** its report ends with its `role=checker` line and `accepted=-`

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
One session SHALL deliver one stage. The lead SHALL apply no chore itself: every finding SHALL be
a fixer brief, with no light chore and no `lead-fixed` path (DEC-3, D-6). The lead SHALL read a
worker's report, `git diff --stat` and the gate verdict line, and nothing else of a stage: no code
file of the diff, no spot-check of the files a report names and no gate log, the reviewers and the
verifier reading the code. The lead SHALL run independent spawns in one message, and every brief
SHALL end with the report shape: the base report, its purpose extension and the line cap from
`session-thresholds.json`. The lead SHALL compact at a safe point once its context passes
`compact_offer_tokens`, and SHALL offer no `/compact` at a stage merge. The lead SHALL read several
known files in one call, and reading that would cross more than a few files SHALL go to an
exploring subagent (DEC-3, DEC-7, DEC-13, D-6, D-8).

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
and stated once, in `epic-delivery`'s stage loop. Under `merge-on: ci` the command SHALL, in this
order: read the head commit of the pull request; wait for every workflow run of that commit; wait
for the pull request's checks; confirm that the commit has at least one run and that every run ended
in success, skipped or neutral; confirm that the pull request lists at least one check and that
every check passed or was skipped; and merge only that commit (`--match-head-commit`). A script of the
skill MAY do the waits and confirmations; the merge SHALL stay visible in the command. The
confirmations SHALL stand between the waits and the merge, because `gh pr checks
--watch` exits 0 when a newer push cancels the run before the new run reports (#283), a pipe
after the watch (`| tail`) hides its non-zero exit when no check is registered yet (#337), and the
pull request's checks can miss a queued workflow run (#407). Under `merge-on: local-gates`, the
default, the command is the one the `merge-policy` spec describes, no CI wait runs and no CI state
refuses the merge. At step 6 only, after the hand-over note is committed and the approval (or the grant) is
given, and where the repository has required checks, `gh pr merge <n> --auto --merge
--delete-branch` MAY run in its place, so that the platform merges when the checks pass. The
`--auto` form SHALL NOT run when the pull request opens. The lead SHALL NOT re-read a running
task's output. On a non-zero exit the lead SHALL first run `gh pr view <n> --json
state,mergeStateStatus`, `gh pr checks <n>` and `gh run list --commit <sha>` to tell a red check, a check or run not yet registered or
still running, a refused merge and a merge already done. The merge method SHALL follow the
repository's own. Without the developer's grant for the EPIC, the developer SHALL approve the
merge before the command runs (lean-delivery D-23). A fix after a red check SHALL be committed
before the hand-over note, the note re-committed as the last commit, and the command run again
(lean-delivery DEC-6, D-7, D-24; issues #283, #337, #407; delivery-economy DEC-9, D-2; stage-sessions DEC-4).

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
- **WHEN** under `merge-on: ci` the command starts before the head commit lists any workflow run or the pull request any check
- **THEN** the command looks once more after a minute; when there is still none, nothing is merged, it exits non-zero, and the lead starts it again, at most three times before asking the developer

#### Scenario: A queued workflow beside a passing third-party check
- **WHEN** under `merge-on: ci` the pull request lists one passing secret-scanner check and the head commit's CI workflow is still queued
- **THEN** the command waits for that run and merges only when it succeeded

#### Scenario: A run cancelled by a newer push
- **WHEN** under `merge-on: ci` the hand-over note is pushed while CI runs, the first run is cancelled and the watch exits 0 before the new run reports
- **THEN** the command finds the cancelled run or the changed head commit, nothing is merged, and the command exits non-zero

#### Scenario: No merge authority granted
- **WHEN** the developer has granted no merge authority for the EPIC
- **THEN** the lead asks the developer to approve the merge before either command runs

#### Scenario: A red check
- **WHEN** the repository says `merge-on: ci` and a check fails
- **THEN** nothing is merged and the lead reads the pull request's state and the failing check

#### Scenario: A red check under local-gates
- **WHEN** the repository merges on `local-gates` and a CI run is red
- **THEN** the command prints `ci: red (advisory)` and merges, and the red run is a follow-up

#### Scenario: A fix after a red check
- **WHEN** under `merge-on: ci` a check fails and that failure is fixed
- **THEN** the fix is committed, the hand-over note is re-committed as the last commit, and the command runs again

### Requirement: The adversarial tester works by stated methods
The adversarial tester's brief SHALL take the adversary stance of `test-strategy` (`ROB`, `RSK`)
and SHALL name its methods by pointing to the `cosmic-python` testing checklist: property-based
tests and stateful tests with Hypothesis, and Schemathesis where the project has an OpenAPI
contract. The tester SHALL state one property per invariant in the PLAN's `## Invariants`
section, or per error-matrix row of the stage where the PLAN has none. (stage 2) For each invariant it SHALL
name the existing test and assert that already proves it, or write the missing test, in the
feature file of the capability, and SHALL write a test only where none proves it (testing checklist,
the minimal set rule; DEC-9, D-11). Its report SHALL hold one row per property and
per test added: what it attacks, the test (new or existing), the method, and whether it failed on
its first run. A report on a Python stage without these rows is incomplete and the lead SHALL
return it. Where a stage changes no Python code, the tester SHALL say so and report the edge
cases it tried instead. The tester remains a brief for `implementer` (harden-checks-and-tests
DEC-9, DEC-14, DEC-16).

#### Scenario: A stage that changes a parser
- **WHEN** the tester is dispatched on a stage that changed a parser and its serialiser, and no test proves the round trip
- **THEN** its report has a row for the round-trip property with the Hypothesis test it wrote, in the feature file, and whether it passed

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

#### Scenario: An invariant with no proving test (stage 2)
- **WHEN** no test proves the invariant INV-3 of the PLAN
- **THEN** the tester writes the missing test in the capability's feature file, and no later pass deletes it

### Requirement: One session runs one stage
The lead SHALL write `openspec/changes/<id>/handover.md` as the last commit of each stage's pull
request, after the check and before the merge command, with five headings and nothing else: Done,
Decided since the PLAN (the `D-n` ids only), Open, Next and Prompt, last. It SHALL point to
`design.md` and SHALL NOT copy decisions from it. The template SHALL live once, as
`skills/epic-delivery/assets/templates/handover.md`. After the merge command the lead SHALL write
one line, "stage n merged; start a fresh session: <Prompt>", and end its turn; it SHALL offer no
`/compact` and SHALL start no next stage's Prepare (DEC-1, D-4). The next stage SHALL run in a fresh
session that starts from `handover.md` and the PLAN. The session of the last build stage SHALL run
accept, docs and archive. The note SHALL be the resume point: when a session ends or idles past
`idle_reset_minutes`, a fresh session SHALL start from its Prompt. A new EPIC SHALL start in a fresh
session (flow-delivery DEC-3, D-4; stage-sessions DEC-1, D-4, INV-3).

#### Scenario: A stage merges and the next one starts
- **WHEN** stage 1's pull request is merged by the merge command
- **THEN** the lead writes the one line "stage 1 merged; start a fresh session: <Prompt>", offers no `/compact`, starts no Prepare for stage 2 and ends its turn

#### Scenario: The session ended between stages
- **WHEN** a new session is given only the note's prompt and the change folder
- **THEN** it reaches stage 2's first brief without asking what was decided and without reading `inputs/` or archived changes

#### Scenario: The last stage merges
- **WHEN** the last build stage merges
- **THEN** the lead writes the fresh-session line, and the fresh session that follows runs the acceptance demo, the docs decision and the archive

#### Scenario: A note that copies the design
- **WHEN** a note restates decisions of `design.md`
- **THEN** the template is cut back to `D-n` ids and pointers

### Requirement: The lead holds the grant by default and building asks nothing
In building the lead SHALL hold, by default, the developer's grant to commit, push, open the pull
request and merge for the EPIC, within the repository's merge policy (`merge-on: local-gates` when
the repository names none, DEC-4) and the grant's existing limits. The developer MAY withdraw it for
one named EPIC. The lead SHALL ask the developer only for a scope change or a breaking change to a
public interface. Every other choice SHALL take the PLAN's recommendation, or the lead's where the
PLAN has none, recorded as a `D-n` with its undo under `## Delivery decisions`. A stage that cannot
finish inside the PLAN SHALL stop, not ask: a Critical finding still open after the second fixer, a
merge refused three times, or a stage blocked as a whole by our library; the lead writes it under
Open in `handover.md`, commits, pushes and ends the session (flow-delivery DEC-4, DEC-5, D-5;
stage-sessions DEC-4).

#### Scenario: A choice in building
- **WHEN** a stage meets a choice the PLAN did not settle that changes no scope and no public interface
- **THEN** the lead takes its recommendation as a `D-n` with its undo, and asks nobody

#### Scenario: A repository that names no merge policy
- **WHEN** a repository's `AGENTS.md` and rules name no `merge-on`
- **THEN** the lead merges on `local-gates` within the grant, and merges on CI only where the repository says `merge-on: ci`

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
- **WHEN** a task's impact lines in `tasks.md` report HIGH for a symbol it changes
- **THEN** the lead splits the task, records the split as a `D-n` and briefs the parts, without asking

### Requirement: One task per brief
(stage 2) A builder brief SHALL carry the tasks of `tasks.md` it is given: the lead SHALL send
consecutive tasks marked `· small <n>` to one builder in sequence while the sum of their `n` (the
estimated added lines outside tests and docs) stays within the workflow file's
`small_stage.max_added_lines`, and SHALL give the stage's riskiest task and every
unmarked task its own builder; a bundle that would pass the limit SHALL be split. The builder SHALL
write one report section per task (DEC-5, D-9). A brief that runs past `task_target_minutes` or
`task_target_tool_calls` of `guardrails/assets/session-thresholds.json` SHALL be noted under Open in
the hand-over note; nothing SHALL stop the builder mid-run (flow-delivery DEC-6, D-6).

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

#### Scenario: A long brief
- **WHEN** a builder's run took three times `task_target_minutes`
- **THEN** the hand-over note lists it under Open, and the run was not interrupted

## REMOVED Requirements

### Requirement: A stage's adversarial tests are distilled before the stage merges
**Reason**: (stage 2) The tester no longer writes freely and deletes afterwards; it names the proving test for
each invariant or writes the missing one in the feature file (DEC-9, D-11), so no post-hoc sort
remains.
**Migration**: The requirement "The adversarial tester works by stated methods" carries the rule; the
floor rule for a tester's failed test stays in "Findings pass a severity floor and a stage has one fix
pass"; the stage loop loses its sort step.

## RENAMED Requirements

- FROM: `### Requirement: One session runs an EPIC from its first stage to its archive`
- TO: `### Requirement: One session runs one stage`
