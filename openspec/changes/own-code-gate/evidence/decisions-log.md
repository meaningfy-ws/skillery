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
