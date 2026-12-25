# Clarity gate: own-code-tests

run 1, 2026-12-25, 8.7/10, fail
run 1, 2026-12-25, gap check of 8.7/10: 5 of 5 gaps closed, pass
run 1, 2026-12-25, change check of 8.7/10: 4 of 4 parts sound, pass

Both were inline, by the planner (MEDIUM), after the inline attack (`decisions-log.md`). Run 1
scored actionability 9, specificity 8.5, consistency 9, structure 9, disambiguation 8.5, reference
clarity 8. All 14 items were read; the invariants clause of item 10 held (two rows, six write-path
kinds each, kind, home and a test per path). Its gaps:

1. Tasks 1.2, 1.3, 2.2, 3.1 and 3.3 and one error row cited rows of D-5 by position ("first row",
   "last row") (item 12); they now cite the row by the rule it names.
2. Tasks 3.1 to 3.3 gave their files as "about 45", "about 20", "about 45", and D-5 had a row "any
   other rule (under 20 findings)" (item 1, specificity); now 43, 18 and 47 files, and the row names
   its seven rules and 14 findings.
3. "The files' tests" was undefined for a helper file that holds no test, such as `tests/stubs.py`
   (disambiguation); D-4 now says the run is the test files that import it.
4. `EV/compare-<stage>.md` was named in six places and its content nowhere (item 5); D-4 now lists it.
5. Tasks 3.1 to 3.3 were done with no run of the gate, so a finding brought by a fix could reach
   3.4 (item 1); they now end on `make check-own-code`.

DEC-2 and DEC-3 rested on the planner's recommendation; the owner answered A to both
(`inputs/closing-round.md`, Q1 and Q2), so no `DEC-` changed and no fresh run is owed.

The change check read the four parts changed after the answers and the merge of `develop`: the
last sentences of DEC-2 and DEC-3 (they name the owner's answer), RISK-5 (accepted), Open Questions
(none), and the citation of `own-code-gate` in Records touched (its folder, now on `develop`; its
DEC and D ids are as cited).

Accepted gaps: none.
