# Clarity gate: head-to-tail-flow

run 1, 2026-12-24, 7.9/10, fail
run 2, 2026-12-24, 9.0/10, pass

Run 1 was the independent reader (`gate-runner`): 13 gaps, checklist item 10's invariants clause
passed. Run 2 was inline and read only those gaps: 12 closed; the release-tag gap fell away with
DEC-9. Accepted gaps: none.

## The fix tasks (task 2.3: `tasks.md` 3.1 to 3.9 and the delta spec)

run 1, 2026-12-25, 8.5/10, fail
run 2, 2026-12-25, 9.5/10, pass

Both runs were the independent reader (`gate-runner`), a fresh one each. Run 1 found 7 gaps, one
blocking: the scaffold's page template still asked for what task 3.2 removes (now task 3.3). Run 2
read those gaps: all closed, two of them by D-17 and D-18. Accepted gaps: none.
