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
