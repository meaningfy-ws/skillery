## ADDED Requirements

### Requirement: A Critical project has a changed-code mutation run outside every gate
A project scaffolded by `project-setup` SHALL have a target, `make mutate-changed BASE=<ref>`, that
mutates only the modules changed against `BASE`, runs each changed layer's own tests first, and
prints one line `file:line: survivor: <mutant>` for each surviving mutant on a line the diff adds
or changes, and nothing else. It SHALL stop with one line and no survivor line when the layer's
tests fail before mutating, SHALL exit 0 with no output when no module changed, and SHALL leave
the working tree as it found it. The target, and the optional CrossHair and beartype targets,
SHALL NOT be in `CHECKS`, in a CI template or in any gate target, in any tier
(mutation-on-changed-code DEC-6, DEC-11).

#### Scenario: An assertion-free test
- **WHEN** a stage changed one domain function and its only test calls it and asserts nothing, and `make mutate-changed` runs
- **THEN** the output names a survivor on the changed line of that function

#### Scenario: A survivor on an unchanged line
- **WHEN** a changed module holds a function the stage did not touch, and a mutant of it survives
- **THEN** the output holds no line for that mutant

#### Scenario: Nothing changed
- **WHEN** no module differs from `BASE`
- **THEN** the target prints nothing and exits 0

#### Scenario: A red baseline
- **WHEN** a changed layer's own tests fail before any mutant is applied
- **THEN** the target prints one line naming the failing baseline, no survivor line, and exits non-zero

#### Scenario: The working tree after a run
- **WHEN** a run ends, or is interrupted
- **THEN** `git status --porcelain` shows no change to a source file

#### Scenario: The full gates
- **WHEN** `make check-all` runs in a Script, Standard or Critical project
- **THEN** no mutation, CrossHair or beartype step runs
