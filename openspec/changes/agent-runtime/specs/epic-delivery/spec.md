## ADDED Requirements

### Requirement: A fault that stops delegation stops the run once
When a fault stops every delegation, such as an expired login, the lead SHALL stop the run, tell the person
once what failed and what they must do, and SHALL NOT repeat the same report in later turns (D-13).

#### Scenario: The login has expired
- **WHEN** two spawns in a row fail because the login has expired
- **THEN** the lead stops, names the fault and the command that renews the login, and spawns nothing until the person answers

### Requirement: An archived change points to its retrospective
The archive procedure of `spec-stewardship` SHALL end with one line that asks the person to type
`/meaningfy-building:session-retrospective` for the archived change (DEC-9, D-4).

#### Scenario: A change is archived
- **WHEN** the archive of a change has finished
- **THEN** the closing message holds the command once, and the model does not run the retrospective itself
