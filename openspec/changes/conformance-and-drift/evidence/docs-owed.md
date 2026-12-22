# Docs owed: conformance-and-drift

Change: two new `make` targets in a scaffolded project, `check-profile` and `check-setup` (D-10).
Out of scope: install docs and upgrade notes (issue 686).

Old-wording search: the change adds commands and alters no old one. `grep` for `check-profile` and
`check-setup` finds them only in skills, the template, the CHANGELOG (already has the line) and
change folders; no `docs/` page names them.

| Page | Owed | Type | Check |
|---|---|---|---|
| `docs/development/conformance-and-drift.md` (new) | How to find out whether a project honours its quality profile (`make check-profile`) and has drifted from the scaffold (`make check-setup`, `FAN=1`, `RUBRIC=1`): when to run, what a line means, what to do | How-to | Cold reader |
| `docs/development/README.md` | A catalogue row for the new page | Reference | Clarity check |
| `README.md` | A task-table row pointing at the page | Reference | Clarity check |
