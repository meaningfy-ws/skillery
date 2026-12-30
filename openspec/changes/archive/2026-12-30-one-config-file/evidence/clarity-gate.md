# Clarity gate: one-config-file

run 1, 2026-12-30, 8.1/10, fail
run 1, 2026-12-30, gap check of 8.1/10: 10 of 10 gaps closed, pass

Run 1 was scored by the agent `gate-runner` on Opus, after the attack by `plan-attacker` on Opus;
the gap check was made inline by the planner. No `DEC-` of `proposal.md` changed after run 1.
Scenario sign-off is skipped (rule R-0033). The `.feature` files are step 1 of their tasks and are
not in the planning pull request, which carries spine files only.

| Gap | Items | What was wrong | How it was closed |
|---|---|---|---|
| G1 | 10 | `inputs/qa.md` called the invariants proposed and not confirmed | Each row is a requirement that the task states in its own words; `inputs/qa.md` quotes them. The owner has not confirmed the wording separately: the task forbade a question, and the pull request says so |
| G2 | 7, 11 | The move of a default repository deletes two files and writes none, and the guard reported `profile deleted` | D-6 compares a deleted file of either generation by what the settings give; the finding `profile deleted` goes; a scenario and an error-matrix row were added, and task 1.8 names the changed test |
| G3 | 7 | The refusal of older scripts looked beside the reader, which may be the template's | D-8 step 1 looks in `<root>/scripts/quality/`, and reads the style table there |
| G4 | 7 | "With the registry, the recorded tier is `tier`" could be read as no recorded tier without a registry | D-7 says: a written `tier`; else, with the registry, the style's default; else none |
| G5 | 5 | Task 1.4 expected a finding for a case that is now clean | Step 3 drops that parameter, makes it a clean case and adds one that gives the finding |
| G6 | 1 | `show --styles` had no effect; a style missing from the table and a `gate` that is no list were undefined | `--styles` is dropped from `show`; D-3 gives the error line of each case; a matrix row was added |
| G7 | 3 | Two wordings of the `AGENTS.md` style finding | D-5, the matrix, the scenario and task 1.4 keep today's "the record holds" |
| G8 | 7 | The import of the reader would leave bytecode in the repository | D-5 sets `sys.dont_write_bytecode` before the import and names the folder; tasks 1.4 and 1.6 keep the test |
| G9 | 7 | A kept `AGENTS.md` naming the old file would get the "add the tier line" warning | D-7 and task 2.3 match the line's prefix, with a test |
| G10 | 5 | Task 1.6 did not say what its fixture needs | Its first step gives the fixture the reader and the style table and leaves the settings files out of its manifest |
