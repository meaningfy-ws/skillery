## ADDED Requirements

### Requirement: In a Critical project the tester reports surviving mutants
In a project whose tier is Critical, from LARGE up, the adversarial tester SHALL run
`make mutate-changed` in its run right after the riskiest task, on that task's commit range; a MEDIUM
EPIC SHALL get the run only by a recorded `D-n`. Its report SHALL hold the run's count line, or
`mutation: no` with the reason when the run did not take place or failed, and SHALL say why when
mutants stayed undecided, changed files were untested, or no mutant was killed or survived. It SHALL hold one row per survivor the
target prints, each ending as killed (the name of the new test the tester wrote), equivalent (a
non-empty reason) or open. When the rows pass the report's line limit, they SHALL go to a file that
git ignores, and the report SHALL give its path, the count of each ending and the open rows. The lead
SHALL read every row, in the file too, and SHALL return as incomplete a report with a missing row, a
row without an ending, or an equivalent row without a reason. The lead SHALL decide open rows under
the existing floor. Below the Critical tier no mutation run SHALL take place
(mutation-on-changed-code DEC-1, DEC-4, DEC-5).

#### Scenario: A survivor the tester kills
- **WHEN** the target prints a survivor and the tester writes a test that fails on that mutant
- **THEN** the report's row for it says killed and names the test

#### Scenario: An equivalent mutant
- **WHEN** a survivor only changes the text of a problem response's message
- **THEN** the report's row says equivalent with that reason, and the lead returns no report for it

#### Scenario: An equivalent row without a reason
- **WHEN** a row of the tester's report, or of its rows file, says "equivalent" with nothing after it
- **THEN** the lead returns the report as incomplete

#### Scenario: An open survivor
- **WHEN** the tester neither kills a survivor nor judges it equivalent
- **THEN** the row says open and the lead decides it under the floor

#### Scenario: More rows than the report holds
- **WHEN** the survivor rows would take the tester's report past its line limit
- **THEN** the report gives the path of a file that holds all rows, the three counts and the open rows

#### Scenario: A run that decided nothing
- **WHEN** the target prints no survivor and counts no killed mutant, or counts undecided mutants or untested files
- **THEN** the report holds the count line and the reason, and does not call the changed code clean

#### Scenario: A MEDIUM EPIC without a recorded decision
- **WHEN** the tester runs on a stage of a MEDIUM EPIC in a Critical project, and no `D-n` asks for mutation
- **THEN** it runs no mutation and its report says `mutation: no` with that reason

#### Scenario: A Standard project
- **WHEN** the tester runs on a stage of a Standard-tier project
- **THEN** it runs no mutation and its report holds no survivor rows

### Requirement: The tester may run a runtime type check in a Critical project
In a Critical-tier project the tester's brief SHALL offer one optional step: the tests under
beartype's import hook. A type violation SHALL become a test the tester writes; a tool error SHALL be
one report line. The step SHALL NOT block the stage or run in production code
(mutation-on-changed-code DEC-8).

#### Scenario: A type violation
- **WHEN** a function returns a value its type hint does not allow, under the import hook
- **THEN** the tester writes a test from it and reports the test

#### Scenario: A tool that fails to run
- **WHEN** beartype cannot be installed
- **THEN** the report holds one line saying so, and the stage goes on
