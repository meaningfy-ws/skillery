# Clarity gate: orca-optional-lead

run 1, 2026-12-25, 8.7/10, fail
run 2, 2026-12-25, gap check of 8.7/10: 4 of 4 gaps closed, pass
run 3, 2026-12-25, change check of 8.7/10: 2 of 2 parts sound, pass

Both runs were inline, by the planner (SMALL). Run 1 scored actionability 9, specificity 8.5,
consistency 9, structure 8, disambiguation 8.5, reference clarity 9. Its gaps:

1. The invariants table left out the internal write path and named no test for INV-3 (item 10).
2. Task 3.2 listed five files, over the limit of three; it is now 3.2 and 3.3.
3. Tasks 3.1 and 3.2 were done when "the docs build passes", with no command named; now `make build-docs`.
4. D-1 said that stage 2 does not start on a fail and was silent on stage 3; now nothing else is built.

Run 3 read the two parts changed after a recheck: task 3.2 names its three files in full, and task
2.3 is estimated at 30 lines so that stage 2 stays within 150.

Accepted gaps: none.
