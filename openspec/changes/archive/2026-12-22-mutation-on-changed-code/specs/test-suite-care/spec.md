## ADDED Requirements

### Requirement: A Critical project has a changed-code mutation run outside every gate
A project scaffolded by `project-setup` SHALL have a target, `make mutate-changed BASE=<ref>
HEAD=<ref>`, that mutates only the modules changed between `BASE` and `HEAD`, runs only each
changed layer's own unit tests, first without a mutant, and prints on standard output one line `file:line: survivor: <mutant>` for
each surviving mutant on a line the diff adds or changes, and nothing else; a mutant that spans lines
is still one output line. A mutant that a test kills SHALL NOT be printed. The run SHALL use the
`gate` profile for property tests, so that two runs on the same code print the same lines.

Every completed run SHALL print one line on standard error with the number of changed files, of
killed, surviving and undecided (timed out or errored) mutants, and the changed files that no unit
test folder covers. A run that cannot be done, because the layer's tests fail before mutating, the
source in the working tree differs from `HEAD`, or a tool fails, SHALL print one line with the reason
on standard error, nothing on standard output, and exit non-zero. The run SHALL leave the working
tree as it found it. The target, and the optional beartype target, SHALL NOT be in `CHECKS`, in a CI
template or in any gate target, in any tier (mutation-on-changed-code DEC-6, DEC-11).

#### Scenario: A test that asserts too little
- **WHEN** a stage changed one domain function and its only test asserts just the type of the result, and `make mutate-changed` runs
- **THEN** the output names a survivor on the changed line of that function

#### Scenario: A test that asserts the value
- **WHEN** a stage changed a domain function whose test fails on every mutant of the changed line
- **THEN** standard output holds no line for that function, and standard error counts those mutants as killed

#### Scenario: A mutant that spans lines
- **WHEN** a mutant of a condition written over three changed lines survives
- **THEN** the output holds exactly one line for that mutant

#### Scenario: A survivor on an unchanged line
- **WHEN** a changed module holds a function the stage did not touch, and a mutant of it survives
- **THEN** the output holds no line for that mutant

#### Scenario: Nothing changed
- **WHEN** no module differs between `BASE` and `HEAD`
- **THEN** standard output is empty, standard error counts no changed file, and the target exits 0

#### Scenario: A changed file without unit tests
- **WHEN** a changed module sits in a layer that has no unit test folder
- **THEN** standard error names the file as untested

#### Scenario: Every mutant times out
- **WHEN** no mutant of the changed lines can be decided within its time limit
- **THEN** standard error counts them as undecided, so the empty output does not read as clean

#### Scenario: A change with nothing to mutate
- **WHEN** only a comment changed in a module
- **THEN** standard error counts the file and no killed, surviving or undecided mutant, and the target exits 0

#### Scenario: A red baseline
- **WHEN** a changed layer's own tests fail before any mutant is applied
- **THEN** standard error holds one line naming the layer, standard output is empty, and the target exits non-zero

#### Scenario: Source that moved past the range
- **WHEN** a source file in the working tree differs from `HEAD` of the range
- **THEN** no mutant is run, standard error names the file, and the target exits non-zero

#### Scenario: The working tree after a run
- **WHEN** a run ends, or is interrupted
- **THEN** `git status --porcelain` shows no change to a source file

#### Scenario: The full gates
- **WHEN** `make check-all` runs in a Script, Standard or Critical project
- **THEN** no mutation or beartype step runs
