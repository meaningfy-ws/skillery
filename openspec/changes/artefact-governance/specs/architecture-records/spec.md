## ADDED Requirements

### Requirement: The file a row names exists
`make check-records` SHALL fail with one line, naming the table, the record and `file`, when the file
that a present row or a planned decision names does not exist or lies outside the project: a decision's
relative to the architecture pages, any other's relative to the project's root. A draft row, an empty
cell, a contract's `https://` address, and a planned row of another kind, whose file is written by the
change that builds it, SHALL pass; so SHALL a present row whose file is at the path that a planned row of
the same id names.

#### Scenario: A decision page is deleted
- **WHEN** ADR-0001 is present and its page is deleted
- **THEN** the check prints one line naming `decisions.csv`, `ADR-0001` and `file`, and exits 1

#### Scenario: A planned contract is not built yet
- **WHEN** CT-2 is planned and the contract file it names does not exist yet
- **THEN** the check passes the row, and fails it once CT-2 is present and the file is still missing

#### Scenario: A file outside the project
- **WHEN** a present contract names `../other-project/api.yaml`
- **THEN** the check prints one line saying that the file is outside the project, and exits 1

### Requirement: A use case file is named by a row and well formed
`make check-specs` SHALL fail with one line per problem, naming the use case file, when no row of
`use-cases.csv` names the file, when a scenario has no scenario id, has one of another use case or
repeats one, when no row names the file for one of its requirements, and when a present row's id is not
in its file.

#### Scenario: A use case folder that no row names
- **WHEN** `architecture/use-cases/refund/spec.md` exists and no row names it
- **THEN** the check prints one line naming that file, and exits 1

#### Scenario: A scenario id repeated
- **WHEN** a use case file holds two scenarios with the id `UC-W1.E2a`
- **THEN** the check prints one line naming the file and `UC-W1.E2a`, and exits 1
