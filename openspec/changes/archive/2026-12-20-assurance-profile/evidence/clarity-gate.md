# Clarity gate: `assurance-profile`

EPIC readiness check (lightweight), 2026-12-19: ready with assumptions. The problem, appetite,
no-gos and decisions are stated; DEC-2, DEC-3 (four added rows), DEC-7 (flag name), DEC-8 (Script
without CI) and DEC-12 are proposed and go to the owner's question round.

Plan attack, inline, 2026-12-19: three findings fixed in the PLAN. The advisory test could not run
on a Standard scaffold (task 2.1 now uses `MAKEFILES` and command-line lists). The unreadable-tier
message now names the expected line. The lead's six interface points are answered in one section
(now D-10).

- run 1, 2026-12-19, 8.8/10, fail: task 3.2 did not name the tests its scenarios map to; the skill-body decision did not name the Common mistakes rows
- run 2, 2026-12-19, 9.2/10, pass: both gaps fixed; the proposed DECs stay owner questions, each with a recommendation
- re-check, 2026-12-19, 9.0/10, pass: the PLAN compacted to the MEDIUM budget (22,409 of 22,528 bytes); D-n and DEC ids renumbered; every task still names its files, tests and done condition; the registry rows, refusals, invariants and interfaces kept
- re-check, 2026-12-19, 9.0/10, pass: round 2 edits only (DEC-2, DEC-13, DEC-14, DEC-15, D-8, D-9, tasks 1.1, 1.2, 3.1, 3.3); D-8's byte sum is exact (187 added, 198 deleted) and task 3.1 measures it; `questions.tsv` has a test; D-10, DEC-10, DEC-11 unchanged; open questions closed
- re-check, 2026-12-19, 9.0/10, pass: cross-check edits only (DEC-9, DEC-11, D-1, INV-2, task 2.1, spec scenarios); lists are stated from the registry, no test hard-codes them or their order; ids kept

Scenario sign-off: not asked of the developer (R-0033, owner decision 4).

Accepted DEC ids below the gate: none.
