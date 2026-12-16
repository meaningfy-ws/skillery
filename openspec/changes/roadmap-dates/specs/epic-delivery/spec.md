## ADDED Requirements

### Requirement: A stage close records its date
In the stage's last commit before its pull request merges, the lead SHALL add one line
`stage <n>, <YYYY-MM-DD>, closed` to `openspec/changes/<id>/evidence/stages.md`, creating the file
on stage 1, so the roadmap reads the stage's date from the tree (roadmap-dates DEC-1).

#### Scenario: Stage 2 closes
- **WHEN** the lead prepares the stage 2 pull request of EPIC `x` on 2026-12-18
- **THEN** its last commit adds `stage 2, 2026-12-18, closed` to `evidence/stages.md`
