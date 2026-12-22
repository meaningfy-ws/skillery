## ADDED Requirements

### Requirement: A stage close records its date
In the commit of the stage's last task, before the full gates run, the lead SHALL add one line
`stage <n>, <YYYY-MM-DD>, closed` to `openspec/changes/<id>/evidence/stages.md`, creating the file
on stage 1, so the roadmap reads the stage's date from the tree and the merge check finds no file but
the hand-over note and the roadmap pages changed after the gates (roadmap-dates DEC-1).

#### Scenario: Stage 2 closes
- **WHEN** the lead commits the last task of stage 2 of EPIC `x` on 2026-12-18
- **THEN** that commit adds `stage 2, 2026-12-18, closed` to `evidence/stages.md`
