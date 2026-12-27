# Clarity gate: own-code-gate

Scored inline by the planner as the independent reader (MEDIUM, rule P-0006). Criteria: actionability
9, specificity 8, consistency 8, structure 9.5, disambiguation 8.5, reference clarity 9.5. Item 10's
invariants clause holds: both rows name kind, home, the six write paths and a test per path.

Gaps of run 1:

1. Specificity: task 3.1 ends on "at most 232 added keys"; the measured figure is 229 files.
2. Consistency: the error matrix installs mypy by `pip install -r requirements-quality.txt`, task 4.2
   says `make install`.
3. Specificity: D-6 and task 3.4 say "both pins" and "the two pins" without naming them.
4. Readability (item 7), sentences read twice: D-1 "the template's block for third-party limits";
   D-3 "each names a tracked file (a module, through its root)"; D-7 "Because:
   `test_settings_are_the_templates` then proves the format settings are the same"; D-6 has a
   paragraph broken in mid-sentence.

run 1, 2026-12-25, 8.7/10, fail

Gap check after the revision: gap 1 closed (229, with its source); gap 2 closed (the matrix row
names the command and says it is the file `make install` reads); gap 3 closed (D-6 names both pins,
task 3.4 points to D-6); gap 4 closed (the four passages rewritten).

run 1, 2026-12-25, gap check of 8.7/10: 4 of 4 gaps closed, pass

Run 2, a fresh run of the whole PLAN by the same reader, because the closing round rewrote DEC-5 (a
large revision): the reformatting waits only for an open pull request that changes a file it
reformats. Changed with it: the third error-matrix row of `design.md` and the steps of task 1.1.
Criteria: actionability 9.5, specificity 9, consistency 9, structure 9.5, disambiguation 9,
reference clarity 9.5. All 14 items hold; item 10's invariants clause holds as in run 1. No gap
listed. Noted, not a gap: a pull request opened after the check of task 1.1 and before the merge
can still conflict; that is RISK-1 as accepted, and its author rebases.

run 2, 2026-12-25, 9.2/10, pass

Run 3, a fresh run of the whole PLAN by the same reader, after the re-shape that the owner asked for
("reshape and replan please"): DEC-2 without mypy, DEC-4 and DEC-8 without the guard's new rule. The
PLAN now has 3 stages and 9 tasks, 6 decisions, 9 error-matrix rows, 6 scenarios and 2 manual ones.
Before the run the PLAN was attacked inline; one fix: D-2 speaks of the added keys, because the
template's own keys hold wildcards. Criteria: actionability 9.5, specificity 9, consistency 9.5,
structure 9.5, disambiguation 9, reference clarity 9.5. All 14 items hold; item 10's invariants
clause holds: both rows name kind, home, the six write paths and a test per path. No gap listed.

run 3, 2026-12-25, 9.3/10, pass
