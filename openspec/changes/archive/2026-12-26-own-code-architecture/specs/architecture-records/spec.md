## ADDED Requirements

### Requirement: The catalogue's records cover its code
The `package` cell of a row of the catalogue's `components.csv` SHALL hold the paths of the code it
describes, separated by spaces. Every Python file under `tools/` and `skills/` SHALL lie under the
paths of exactly one row, every named path SHALL exist, and none SHALL be a whole root. A test of
the suite SHALL fail with one line per fault, naming the file or the row.

#### Scenario: A new script with no row
- **WHEN** `tools/newthing/run.py` is added and no row's paths hold it
- **THEN** the test fails with the line `tools/newthing/run.py: no component row names it`

#### Scenario: A file under two rows
- **WHEN** `tools/newthing` is added to the `package` cells of C-22 and of C-26
- **THEN** the test fails with one line naming `tools/newthing/run.py`, C-22 and C-26

#### Scenario: A row names a path that is gone
- **WHEN** a row's `package` cell names `tools/gone` and no such path exists
- **THEN** the test fails with one line naming the row, `package` and `tools/gone`

#### Scenario: A row takes a whole root
- **WHEN** a row's `package` cell is `tools`
- **THEN** the test fails with one line naming the row, `package` and `tools`

### Requirement: Every code component of the catalogue names who runs it
Every component of the catalogue that names paths in `package` SHALL name at least one node in
`runs_on`, and every node SHALL be named by a component. The same test SHALL fail with one line
naming the component or the node.

#### Scenario: A code component names no node
- **WHEN** the row of C-11 has an empty `runs_on`
- **THEN** the test fails with the line `C-11: runs_on: names no node`

#### Scenario: A node nobody runs on
- **WHEN** `nodes.csv` holds DN-5 and no component names it
- **THEN** the test fails with the line `DN-5: no component runs on it`

#### Scenario: A bundle row names no node
- **WHEN** the row of C-1 has an empty `package` and an empty `runs_on`
- **THEN** the test passes it
