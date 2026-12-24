# Decisions log

## Shaping and planning

2026-12-24 · closing round · answered · RISK-3 and RISK-4 accepted; DEC-6 has two measures, messages and elapsed time; any business or engineering role runs the trial
2026-12-24 · RISK-6 · added from the lead's cross-check · `prototype-first-workflow` and `static-page-medium` edit the same skill and manual feature

2026-12-24 · shaping · no further question round · the owner's answers of the shared round settle the scope (`inputs/qa.md`)
2026-12-24 · attack · inline; fixed: a resumed session lost the confirmed claims (D-2), confirmed values that cannot be recorded (spec), a resume with no `architecture/` folder (error matrix), installed plugins mixing into the trial's branch run (task 1.7)

## Delivery decisions

2026-12-24 · D-6 · review of PR 964 (head 43feaf10), one fix pass under the floor rule; no issue is opened for the rejected findings, the lines below are the follow-ups. Undo: revert the fix commit.
- Accepted, Critical: `skills/product-discovery/SKILL.md:39-50`, the read-back names the existing records it will use.
- Rejected under the floor, Major, follow-up: `skills/product-discovery/SKILL.md:75-82`, added screens and answered open items have no stated home in the story file, so a resume can lose them.
- Rejected under the floor, Major, follow-up: `skills/product-discovery/SKILL.md:65-66` against `:28-31` and `:85-86`, "ask only about a claim that cannot be recorded" before the first screen conflicts with "ask first" and "ask at the screen that needs it".
- Rejected under the floor, Minor, follow-up: `skills/product-discovery/SKILL.md`, the body is over the lean target (RISK-6); move resume and record-writing detail to `references/`.

2026-12-24 · D-9 · owner accepted the acceptance report (PR 969, item 215, event e2289) with the trial 1.7 and two D-6 follow-ups still open; no docs owed (`evidence/docs-owed.md`). Archive follows with those recorded as open todos. Undo: none, the accept is the owner's.

2026-12-24 · D-8 · owner rejected the acceptance report (PR 966, item 215): "fix the lost-screens gap first". Fix stage 2, task 1.8: the skill states where screens added in a session and open items answered in it are written and when, a resumed session reads them back, a manual scenario covers the resume. The other two D-6 findings stay follow-ups; the trial 1.7 stays the owner's todo. Undo: drop task 1.8.

2026-12-24 · D-7 · owner (item 214) skips the trial, task 1.7, until after the release: PR 964 merges on local gates without it; 1.7 stays an open todo in tasks.md and the hand-over Open is none. Undo: tick 1.7 back into the roadmap list.
