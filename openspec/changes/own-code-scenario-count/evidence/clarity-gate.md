# Clarity gate: own-code-scenario-count

run 1, 2026-12-25, 8.9/10, fail
run 1, 2026-12-25, gap check of 8.9/10: 3 of 3 gaps closed, pass
run 1, 2026-12-25, change check of 8.9/10: 2 of 2 parts sound, pass

Both were inline, by the planner who wrote the PLAN (SMALL; rule P-0006); no independent reader
scored it. The attack before run 1 was inline too and is recorded in `decisions-log.md`.

Run 1 scored actionability 9, specificity 9, consistency 8.5, structure 9.5, disambiguation 8.5,
reference clarity 9.5. Checklist: 13 of 14 items held; item 14 (necessary) had gap 2. Item 10 holds:
INV-1 and INV-2 each name kind, home, the six write paths and a check, and both rest on answers the
owner gave (`inputs/qa.md`, Q4, Q6, Q7); the demo is a `@manual` scenario.

Its gaps and how each was closed:

1. D-2 did not say whether "the lead" or "the navigator" is an agent or a program, the most common
   doubt in these files. D-2 now names role names as agents and tool names as programs, and limits
   the passive voice to steps about a file.
2. The table's fourth figure, "of which proved", traced to no decision. D-3 now ties it to DEC-1's
   table and to option B of D-5; the owner can drop it in the closing round (Q2).
3. The three files are 20.7 KB against the SMALL budget of 14.3 KB with no reason given. The reason
   is logged in `decisions-log.md`.

Scenario sign-off: skipped (rule R-0033). Accepted gaps: none.
