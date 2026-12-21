# Derivations

Per input and requirement: the target and the derived EPIC. All targets below are this repository.

## Modelling and architecture handover (MA 1 to 9) and living specification handover (LS 1 to 11)

Analysed 2026-12-20 by the main session. The slicing is the main session's proposal, shown to the
owner, who answered "work, do not stop"; it is not an owner decision.

| Package | Derived EPIC | State |
|---|---|---|
| MA 8, MA 9 (reduced) | `shape-kinds` | archived 2026-12-20 |
| MA 1 (reduced), MA 2 (ladder) | `model-behaviour` | archived 2026-12-20 |
| LS 1, LS 11, LS 6 (the four questions), MA 8 (ride-along rule) | `living-specification` | shaped, PLAN gated 2026-12-20 (PR #766) |
| MA 4 (form and validity), MA 5, LS 3 (status field), LS 11 (read-by field), LS 5 (two missing homes) | `architecture-records` | shaped, PLAN gated 2026-12-20 (PR #766), after `living-specification` |
| LS 10 | `use-case-requirements` | shaped, PLAN gated 2026-12-20 (PR #766), after `architecture-records` |
| LS 2 (git is the merge, no delta format), LS 3 (flip at archive), LS 9, LS 6 (script) | `source-changes` | shaped, PLAN gated 2026-12-20 (PR #766), after `use-case-requirements` and `integrity-guard` |
| LS 4 (use cases in the site only), MA 4 (generation of the import contracts) | `generated-views` | shaped, PLAN gated 2026-12-20 (PR #766), after `source-changes` |

The owner approved the main session's round 2 proposal for the five EPICs of PR #766 on 2026-12-20
("go"). Two things stay the owner's to name: the project whose records are read back before
`source-changes` starts, and a durable private home for the two handover originals. The guard's fix
for archive moves is PR #767, outside the five.

## Derived nothing, with the trigger that reopens it

| Package | Trigger |
|---|---|
| MA 3 model versions | a model has a second consumer |
| MA 1 (lifecycles, classification, generator templates), MA 2 (fixture gate) | `contracts-in-code` archived |
| MA 6 failure rules and trust boundaries | the first Critical-tier project |
| MA 7 the thread as a graph | `architecture-records` used on a real project |
| MA 8 (`Protected changes`, `Assurance tier` sections) | none: the integrity guard's decision line and `quality-profile.toml` hold those facts |
| LS checks 7 (vocabulary) and 14 (coverage) | none yet |
| LS 4 (typed page headers) | a tool reads the page type |
| LS 4 (single-home lint) | a project page is recorded restating a requirement |
| LS 7 orientation index | a recorded session shows an agent reading a whole document for a few facts |
| LS 8 pages owed | `source-changes` archived |
