# Docs owed: one-config-file

The EPIC changed what a scaffolded repository holds and added a move for existing ones, so docs are
owed. The other pages went in with stages 1 and 2: `conformance-and-drift.adoc`, the bundle page of
`meaningfy-building`, the profile row of `upgrading-to-5.adoc` and `CHANGELOG.md`.

| Page | Owed | Type | Check |
|---|---|---|---|
| `docs/modules/ROOT/pages/development/upgrading-to-5.adoc` | A row in *Optional* for the single settings file, linking to the steps of the move; today the page does not lead to it (#1191) | How-to | Cold reader |
| `skills/project-setup/references/modernizing-existing-projects.md`, *Moving to `skillery-conf.toml`* | Step 1: the scaffold needs `-p` and `-n`. One sentence: the help texts of an existing `Makefile` still name the old files (#1191) | How-to | Cold reader, with the row that leads to it |
