# Deviations: test-gate-ladder, stage 1

What was built differs from the PLAN here. Each is a delivery decision taken by the lead (R-0007),
for the developer to validate. `design.md` is at its 8,192-byte budget, so they are recorded here.

- **DD-1 (D-2, the pointer wording).** The D-2 line fails the `reference_pointers` lint, which asks
  for "Read <file> when <situation>: it adds <what>." Built: "Read `references/software.md` when you
  need which gate each role runs, and which runs queue: it adds *The gate ladder*."
- **DD-2 (D-4 step 2, the D5 row).** "pytest + pytest-bdd (`references/testing-setup.md`)" fails the
  same lint, and `SKILL.md` already points to `testing-setup.md`. Built: "pytest + pytest-bdd, tests
  split by folder"; the marker rule stays in `testing-setup.md`, the floor in the archetype table.
- **DD-3 (D-4 step 3).** The builder cut "Commit only what is safe in a public PR" as colour. It is a
  rule, and D-4 never cuts a rule, so the lead restored it (`lead-fixed: DD-3`). The budget still
  passes.
- **DD-4 (review W1, W2, re-labelled Critical).** Two more cuts removed rules that now live nowhere:
  "No `--upgrade-schema` tool until repos need a joint bump" (`spine-projection.md`) and "(lint
  debt in its own commits)" (`modernizing-existing-projects.md`). Reason for the re-label: they break
  DEC-5, which this stage claims to keep. One fixer restores both and pays for them with repetition
  only; S5 (a lost blank line in the same file) rides along.
