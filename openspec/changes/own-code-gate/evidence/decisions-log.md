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
