# Q&A record — epic-delivery-test-gates (secondary, never groomed)

Seeds: `seeds/issue-390.md`, `seeds/issue-393.md` (verbatim bodies of meaningfy-ws/skillery#390 and
#393). #366 was a candidate seed; the developer took it out (round 2, Q2). Two rounds (the SMALL cap),
2026-11-29.

## Round 1

## Q: Where does #390's principle live, here or in #365's test-strategy change?
- Asked because: #390 and #365 both write to `test-strategy`; the order between the EPICs depends on it.
- Answer: here. One short principle in `test-strategy`; #365 builds the gate ladder around it.
- → DEC-2

## Q: Does CI on the head commit replace the lead's local full gates after the fix pass (#390 item 7)?
- Asked because: the issue rates it medium risk.
- Answer: defer. T3 stays; item 7 goes to a follow-up issue.
- → DEC-11

## Q: What is the task gate in a project with no selection (no testmon, no `test-changed`)?
- Asked because: #390's default assumes a selection exists.
- Answer: the test files the task edited or added, plus the non-test checks; full gates only at Challenge.
- → DEC-3

## Q: Risk: in a shared worktree a broken test is found late, at the lead's full gates. What do we do?
- Asked because: #393's main risk, from R-0002's general risk questions.
- Answer: mitigate. The riskiest task, or a task the lead records as needing early feedback, gets its own worktree and a normal task gate.
- → DEC-7, RISK-1

## Round 2

## Q: What must the EPIC prove?
- Asked because: the test-scenario interview; the repo's method wants a Gherkin scenario for an agent behaviour change.
- Answer: all four. A Gherkin scenario for the shared worktree; a Gherkin scenario for "no re-run when the result is certain"; a paper replay of rdf-persistence's `test-time-cuts` stage; `make validate` green.
- → DEC-12

## Q: #366's seed step needs the `test-seed` template of #363. Write it conditionally, or wait?
- Asked because: #366 is blocked by #363.
- Answer: wait for #363. #366 stays out of this EPIC.
- → DEC-1

## Q: What does T2 (parallel builders touched a shared file) do now?
- Asked because: #390 offers two forms: the shared file's tests, or nothing until the full gates.
- Answer: the shared file's tests only.
- → DEC-6

## Q: Appetite?
- Asked because: the change spans two bundles but touches one capability.
- Answer: SMALL.
- → Appetite
