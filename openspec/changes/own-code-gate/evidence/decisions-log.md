# Decisions log: own-code-gate

## Shaping and planning

2026-12-25 · DEC-1 to DEC-7 · written as the planner's assumptions · round 1 had no answer and the coordinator's run told the planner to decide
2026-12-25 · DEC-1 to DEC-6 · confirmed · the owner accepted the recommendations of round 1
2026-12-25 · DEC-1 · the checks are the ones the scaffold ships, from its templates, and a test compares the settings · the owner's comment on Q1
2026-12-25 · DEC-5 · the syntax tree comparison runs once instead of being a check; the pull request waits for no open pull request and for the release; blame and changelog lines added · the review of the decisions, and Q9
2026-12-25 · DEC-7 · from "the feature files stay documents" to "sort them first in own-code-repository-tools, then decide" · the owner chose option C of Q7
2026-12-25 · DEC-2, DEC-4 · decided as recommended, each with one part left to the open question on the shipped checks · the review found that the correction would change every scaffolded project's gate, which is a scope change
2026-12-25 · success measure, no-gos · test count, added gate time and the unattended scripts added · Q8 and Q9
2026-12-25 · DEC-8 · added: this EPIC also corrects two shipped checks, the format check in the shipped `make lint` and the guard's rule for list entries · the owner answered the open question "Yes to both (Recommended)"
2026-12-25 · DEC-2, DEC-4 · the parts left to the open question are closed by DEC-8; the Open question section is removed · the same answer
2026-12-25 · outline, success measure, demo, no-gos, What Changes, Impact · the two shipped corrections, their cost to an upgrading project and RISK-5 added; the no-go on a scaffolded project's gate narrowed to "other than the two of DEC-8" · the scope grew by DEC-8
2026-12-25 · appetite · stays MEDIUM, at its upper edge; a third change to a shipped check is a no-go · one line of the shipped Makefile and one rule of a guard the EPIC already changes are neighbours touched lightly
2026-12-25 · question rounds · closed at the cap of three; the gaps left are written as assumptions in DEC-8 and `inputs/qa.md` · MEDIUM allows three rounds
2026-12-25 · PLAN derived · `design.md`, `tasks.md` (4 stages, 13 tasks), the scenarios and two spec deltas written; `skip_specs` removed from `.openspec.yaml` · the owner marked pull request 1062 ready and asked for the plan
2026-12-25 · figures · measured again after merging `origin/develop` (release 5.4.0), in `evidence/plan-measurements.md`; the formatter count of the baseline included Markdown files · the task asked for it
2026-12-25 · byte budget · proposal, design and tasks hold 32,196 bytes against the MEDIUM recommendation of 22,528 · the proposal alone is 11,938; the table of allowed settings differences, the guard's rule table and the error matrix need their exact text, and cutting them would move decisions to delivery (P-0018)
2026-12-25 · task 1.1 · changes 274 files, above `task_max_files` · all are the formatter's output, counted as generated; DEC-5 wants them in one commit
2026-12-25 · spec delta of `test-integrity-guard` · the requirement "A decision line lifts a finding on its path only" is not modified; the added requirement "An added list entry is lifted by its key" names itself its one exception · the modified text would pass the 500 characters that strict validation allows
2026-12-25 · code index · 593 commits behind, `impact` found no symbol; the callers in `tasks.md` come from a text search · not re-indexed in a planning session
2026-12-25 · gate · run 1 8.7/10, fail, four gaps; gap check 4 of 4 closed, pass · scored inline at MEDIUM (P-0006)
2026-12-25 · closing round · answered · the owner: "Accept all as recommended"; every question of `inputs/closing-round.md` takes its recommended option; RISK-1 to RISK-8 accepted, `mypy==1.20.2` confirmed, the six planner assumptions stand, the size over the recommended budget is accepted and nothing is cut
2026-12-25 · DEC-5 · re-shaped in place: from "when no other pull request is open" to "when no open pull request changes a file it reformats" · Q5 of the closing round, option A; a pull request that touches none of those files cannot conflict
2026-12-25 · gate · run 2, a fresh run after the change of DEC-5: 9.2/10, pass · a changed `DEC-` is a large revision
2026-12-25 · re-shape · the EPIC is made smaller: 3 stages and 9 tasks instead of 4 and 13 · the owner asked "is the size and complexity of this epic justified? could we make it significantly smaller with similar effect?", the planner named two parts that cost most and buy least now, and the owner answered "reshape and replan please"
2026-12-25 · DEC-2 · re-shaped in place: strict mypy no longer blocks here; it starts in `own-code-repository-tools` · 233 of 284 files would start on its list, and it needs 21 script roots and a workaround for the `rpds` stubs; given up: no type check on new code until that EPIC
2026-12-25 · DEC-3 · re-shaped in place: the list is Ruff's `per-file-ignores` only · follows DEC-2
2026-12-25 · DEC-4, DEC-8 · re-shaped in place: the guard gains only `--settings` and keeps today's rule; DEC-8 keeps only the format check in the shipped `make lint` · the entry-by-entry rule was about 80 lines in a script every project copies and a breaking change, for precision only; given up: a removed entry needs a decision line, and a line naming the settings file covers any added entry. This reverses the second half of the owner's "Yes to both" of round 3
2026-12-25 · appetite, outline, success measure, demo, no-gos, What Changes, Capabilities, Impact · follow the re-shape; the appetite stays MEDIUM, at its lower edge · the planner's reading; SMALL was not asked
2026-12-25 · closing round · Q6 (mypy pin) and items 3 and 4 of Q7 no longer apply; RISK-4 and the guard half of RISK-5 no longer arise; item 6 of Q7: the three files now hold 25,389 bytes against the recommended 22,528, of which the proposal is 11,551 with the initiative table of DEC-6; the owner accepted the larger size and asked to cut nothing for it · the re-shape
2026-12-25 · `openspec/roadmap.yaml` · the row of `own-code-repository-tools` says the type check starts there · DEC-2
2026-12-25 · gate · run 3, a fresh run after the re-shape: 9.3/10, pass · changed `DEC-`s are a large revision
2026-12-25 · re-shape · confirmed as made: both cuts are taken (Ruff and the formatter only), the appetite stays MEDIUM, and strict type checking moves to `own-code-repository-tools`, whose PLAN is held and derived again at its turn · the owner, through the coordinator; the planner's two readings are no longer open
2026-12-25 · success measure · the Ruff list is "at most 229" files, as in task 2.2, no longer 232 · 229 is the figure measured at planning after merging `develop`, fixtures included, so it is an upper bound; 232 was the baseline before that merge. A blind review found the two figures; no part of the PLAN changed, so no gate run
2026-12-25 · `openspec/roadmap.yaml` · the row of `own-code-gate` names Ruff and the formatter only; the initiative note says the other three EPICs are shaped on their own branches · the same review; their rows still say "Not shaped." and are left to their own pull requests

## Delivery decisions

2026-12-25 · D-1 · stage 1 · review found 0 Critical, 2 Important (the contract-example comparison reads as a substring; the changelog list omits `prepare_model.py`) and 1 Minor (272 planned, 267 changed) · all rejected under the floor, listed in issue #1076 · undo: fix them from the issue
2026-12-25 · D-3 · stage 2 · the guard's lift reads a decision line naming the settings file in any open change, so an unrelated open change's line (design.md of this change and of `own-code-architecture` hold such lines) would lift it for every pull request · from now on the guard is lifted only by a line of the change the pull request belongs to (RISK-12 of `own-code-repository-tools`; owner 2026-12-25: decide by recommendation); task 2.1 gets the test that an unrelated change's line does not lift it, and D-3 and the error matrix of design.md follow in stage 2 · undo: lift by any open change, as designed
2026-12-25 · D-2 · stage 1 · the formatter changed 267 Python files, not the 272 planned, and `tests/test_design_by_contract.py` was edited by hand (error matrix, row 2) · accepted as built; 272 was the count at planning
