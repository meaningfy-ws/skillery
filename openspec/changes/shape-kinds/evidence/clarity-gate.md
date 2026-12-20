# Clarity gate: shape-kinds

- run 1, 2026-12-19, 8.75/10, fail (epic-planner, inline, owner asked for subagents but a planner subagent cannot spawn; item 10 manual scenarios; gaps 1 to 5)
- run 2, 2026-12-19, 8.9/10, pass (epic-planner, inline, reading only gaps 1 to 5; 8.8 or more accepted by the owner's standing rule)

Scenario sign-off: skipped by the owner's standing rule (scenarios are not signed off by the owner).

## Plan attack (inline, before run 1)

1. The table's header row would be read as a kind. Fixed: D-5 skips header and `|---|` rows; error-matrix row.
2. A multi-line `<!-- -->` under `## Kind` hid the first line. Fixed: D-5 removes comments first.
3. `**general**` would fail. Fixed: D-5 strips `*`.
4. `roadmap-dates` has 7 bytes of change budget; a kind line breaks `change_budget`. Fixed: D-6 bare
   word plus a history clause cut, put to the owner in the closing round.
5. A change that reaches `develop` before stage 2 (for example from `feature/coding-contracts`)
   fails the new check and blocks the task gate. Fixed: D-6 rule, error-matrix row.
6. The byte measure was undefined. Fixed: D-3 counts `SKILL.md` plus `references/`.

## Run 1: the gaps

1. Item 10: the two readiness scenarios are manual and had no `@manual` feature; the modelling-proof
   scenario had no test. Fixed: `tests/features/shape-kinds.feature`; `test_kind_rows_cite_their_skill` in task 2.3.
2. Item 10: INV-1's bulk cell named no test. Fixed.
3. Item 12: skill sections cited without paths. Fixed for D-2; D-3 names sections by their bold title.
4. Anti-patterns: fewer rows with no reason line. Fixed.
5. Change budget: 2 bytes left. Fixed by cuts (proposal Rabbit-holes and Impact, design Context).

Remaining deduction (run 2): D-3's cut lists name sections by title, not anchor; structure leans on
prose in D-2, which is the text to insert.
