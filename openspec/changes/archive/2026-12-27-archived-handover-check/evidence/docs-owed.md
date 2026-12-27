no docs owed: the EPIC changed what `check-handover.py --pr` prints on a pull request that archives a
change. The script's own docstring and the `CHANGELOG.md` entry (#1134) say so and went in with #1144.
Searched `docs/modules/`, `README.md` and `skills/` for "check-handover", "not a stage PR", "archived
note" and "hand-over check": the pages that name the script only link to it, and none describes what
it prints. No use case, architecture record or installation step changed.
