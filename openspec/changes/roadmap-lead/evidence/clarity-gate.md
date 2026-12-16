# Clarity gate: roadmap-lead

Readiness check (lightweight, on the EPIC), 2026-12-16: pass. To validate: DEC-8's draft-as-consent.

Plan attack (`plan-attacker`), 2026-12-16: 15 findings (2 critical, 8 major, 5 minor), all folded
into the PLAN before run 1 (`evidence/decisions-log.md`).

run 1, 2026-12-16, 8.0/10, fail
- Gaps (`gate-runner`):
  1. The carried `branch-discipline` INV-5 contradicts D-2.
  2. I-4 is covered for plan PRs only.
  3. "D-12" does not exist.
  4. Tasks cite D-n without slug anchors.
  5. RISK-8 and RISK-9 ids collide.
  6. Five anti-pattern rows.
  7. Plan PRs against the live set.
  8. Four unspecified details.
  9. "Seven outcomes".
- Gap 3 was a false alarm: the runner read the main checkout's older copy, and `branch-discipline` D-12 exists at `9ffea2a1`.
- Gap 4 is rejected: the lean rule (`plan-shapes.md`) cites short ids and never a slug anchor.

run 2, 2026-12-16, 9.2/10, pass
- Inline, on run 1's gaps only:
  1. Fixed by INV-4, with six write paths and tests.
  2. Fixed by widening INV-3 and adding task 4.6.
  5. Fixed by naming the carried risks after their change.
  6. Fixed by a sixth anti-pattern row.
  7. Fixed by stating the plan-item exemption.
  8. Fixed by the exact label, the per-repo cap, the pending run and the named hook file.
  9. Fixed by "five outcomes".
- Remaining deduction: the branch stages read `branch-discipline`'s PLAN at `9ffea2a1` through `git show`, so a brief pastes it.
