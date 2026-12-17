## MODIFIED Requirements

### Requirement: Findings pass a severity floor and a stage has one fix pass
A review finding SHALL become a fix only when it is Critical on the scale of `meaningfy-code-review`,
unless the developer chose the option **fix every finding** for the EPIC.
Findings under the floor SHALL be rejected with the reason "under the floor" and listed, one line
each, in one follow-up issue per EPIC, which `## Delivery decisions` in `evidence/decisions-log.md` links; the pull
request body SHALL give their number. The lead SHALL open or extend that issue under the same
approval as the pull request; where no issue can be opened, the list SHALL stay under
`## Delivery decisions` in `evidence/decisions-log.md`. Under the option *fix every finding*, recorded as a `D-n` when the developer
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
accepted (DEC-4, DEC-12, D-5; delivery-economy DEC-7, D-7; stage-sessions DEC-3, DEC-4, D-6; lean-shaping-planning DEC-6; D-5).

#### Scenario: A Warning is rejected
- **WHEN** a reviewer reports a Warning
- **THEN** the lead rejects it as "under the floor", lists it in the EPIC's follow-up issue, which `evidence/decisions-log.md` links under `## Delivery decisions`, and the PR body gives the number of such findings

#### Scenario: The second stage has Warnings too
- **WHEN** stage 2 rejects three findings and stage 1 already opened the follow-up issue
- **THEN** the three lines are added to that issue and no second issue is opened

#### Scenario: No issue can be opened
- **WHEN** the repository has no issue tracker the lead may write to
- **THEN** the lines stay in `evidence/decisions-log.md` under `## Delivery decisions`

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

### Requirement: The lead holds the grant by default and building asks nothing
In building the lead SHALL hold, by default, the developer's grant to commit, push, open the pull
request and merge for the EPIC, within the repository's merge policy (`merge-on: local-gates` when
the repository names none, DEC-4) and the grant's existing limits. The developer MAY withdraw it for
one named EPIC. The lead SHALL ask the developer only for a scope change or a breaking change to a
public interface. Every other choice SHALL take the PLAN's recommendation, or the lead's where the
PLAN has none, recorded as a `D-n` with its undo under `## Delivery decisions` in `evidence/decisions-log.md`. A stage that cannot
finish inside the PLAN SHALL stop, not ask: a Critical finding still open after the second fixer, a
merge refused three times, or a stage blocked as a whole by our library; the lead writes it under
Open in `handover.md`, commits, pushes and ends the session (flow-delivery DEC-4, DEC-5, D-5;
stage-sessions DEC-4; lean-shaping-planning DEC-6; D-5).

#### Scenario: A choice in building
- **WHEN** a stage meets a choice the PLAN did not settle that changes no scope and no public interface
- **THEN** the lead takes its recommendation as a `D-n` with its undo in `evidence/decisions-log.md`, and asks nobody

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
