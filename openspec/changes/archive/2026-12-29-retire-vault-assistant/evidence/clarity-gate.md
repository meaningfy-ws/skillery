# Clarity gate: retire-vault-assistant

run 1, 2026-12-29, 8.7/10, fail
run 1, 2026-12-29, gap check of 8.7/10: 5 of 5 gaps closed, pass

Run 1 was scored by the agent `gate-runner` on Opus; the gap check was made inline by the planner.

| Gap | Items | What was wrong | How it was closed |
|---|---|---|---|
| G1 | 1, 11 | The error matrix stopped the builder when a generator changed a file outside `docs/modules/ROOT/pages/`, which a correct run of task 3.1 does | The row lists the generated files expected in stage 3; task 3.1 names them in its acceptance |
| G2 | 10 | The scenario asked the page of external dependencies to show "optional", which the generator never prints there | The scenario reads the install commands on that page and "optional" on the bundle's page; *Context* records the fact |
| G3 | 11 | The completeness test of the removal list matched tests, lint lines and generators only | D-7 also matches each failed `make` target and says what row such a target gets |
| G4 | 10 | INV-2 asked the announcement to be true after the removal, which its own text is not | INV-2 covers the skills and the register in both states, and the announcement until the removal, with no date |
| G5 | 10 | INV-3 named no internal write path, and the rows were said to be those of `inputs/qa.md` unchanged | INV-3 names the generated files; the section says which rows were reworded and that the closing round accepts it |
