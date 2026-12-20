# Decisions log: architecture-records

## Shaping and planning

2026-12-20 · DEC-1 · source folder `architecture/`, layout A' · spike rule from round 1 Q-1 (main session default, shown to the owner): A' needs two lines of `antora.yml` and `start_paths`, no generator, no copy
2026-12-20 · DEC-2 · form R, one CSV table per kind · spike: least hand-written code failing all six cases
2026-12-20 · DEC-9 · the schema's home is `quality/architecture-records/records.yaml`, owned by `architecture` · revises round 1 claim C-9 and INV-5's wording ("an asset of architecture"): bundles install apart, so a sibling-path copy breaks
2026-12-20 · Appetite · kept LARGE, not MEDIUM · the migration moves about nine template files and the three shaped files measure 28 KB, over MEDIUM's 22.5 KB budget
2026-12-20 · D-6 · the folder renders where the pages did (`WITH_DOCS=1`, every tier) · plan writing: the ROOT pages link it, so rendering it only above Script would leave dangling xrefs; the spec's Script scenario became a `--no-docs` one
2026-12-20 · PLAN · plan attack and gate run 1 gaps applied · `evidence/clarity-gate.md`
2026-12-20 · task 4.3, What Changes · this EPIC edits the `architecture` row of the table of homes in `skills/living-specification/SKILL.md` when it lands, offset inside that skill's 6,144-byte body cap · cross-check F10, main session default, shown to the owner (that skill's DEC-3: a later EPIC edits its row)
2026-12-20 · D-3 · Decision `file` relative to `pages/`, UseCase `file` relative to the repository root · cross-check F11b, main session default, shown to the owner
2026-12-20 · not edited · cross-check F2 (a use case's typed fields) · `use-case-requirements` modifies the requirement by a delta of its own; main session default, shown to the owner

## Delivery decisions
