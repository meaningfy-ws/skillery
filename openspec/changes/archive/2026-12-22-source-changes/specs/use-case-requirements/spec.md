## MODIFIED Requirements

### Requirement: Stewardship names the use cases among the specs
`spec-stewardship` SHALL state that a project's use cases live in `architecture/use-cases/` and `openspec/specs/` holds their projection, that a spec a `use-cases.csv` row names is a use case, that a change adding a use case adds its planned row, how an archive starts, is confirmed and absorbed, that `make records-flip CHANGE=<id>` makes the change's planned rows present, what it leaves to write by hand, and how a use case file is retired.

#### Scenario: The skill states the row rule and the archive steps
- **WHEN** `spec-stewardship` is read
- **THEN** it names `architecture/use-cases/`, `use-cases.csv` as what makes a spec a use case, and the planned row a change adds with a use case
- **AND** before an archive `make check-specs`, and after it `make specs-absorb CHANGE=<id>`, which refuses a change that was not archived, and the reading of each `removed` line
- **AND** by hand: the placeholder title and Purpose, a Blue use case moved to its White one's file, the row of a removed use case removed
- **AND** `make records-flip CHANGE=<id>`, which makes planned rows present, before `make specs-project`
- **AND** that a whole use case file is retired by deleting its folder and rows, then `make specs-project`
