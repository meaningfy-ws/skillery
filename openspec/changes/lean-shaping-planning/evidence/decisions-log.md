# Decisions log: lean-shaping-planning

## Shaping and planning

## Delivery decisions

2026-12-16 · D-13 · `tools/migration_facts.py` prints the checklist; the migrator saves it with `> evidence/fact-checklist.md` · tasks 1.4 says the tool only reads, D-9 says it writes the file; printing keeps it read-only and the file still lands. Undo: add an `--out` option.
