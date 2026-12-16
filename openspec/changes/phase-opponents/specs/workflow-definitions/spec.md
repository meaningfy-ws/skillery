## ADDED Requirements

### Requirement: Every phase of the five default workflows names a real opponent
Each phase of the five default workflows SHALL name an `opponent` that is a `role` of
`role-inventory.json` or a `human`, never `none_yet` (DEC-6, DEC-11); the five are `release`,
`documentation`, `devops`, `architecting` and `modelling`. A phase whose output a later read of the same workflow sees SHALL name that read's opponent, and each of
these workflows SHALL add at most one new agent read to a run (DEC-6, DEC-13).

#### Scenario: A placeholder is left
- **WHEN** the data test reads `release.workflow.json` and the phase `bump` names
  `{"none_yet": "phase-opponents"}`
- **THEN** the test fails, naming the file and the phase

### Requirement: A phase read is placed by its owning skill
A default workflow whose phases, other than documentation's `cold-read`, name `cold-reader` SHALL
have, in its owning skill's `SKILL.md`, exactly one line that places the read at the exit of one of
those phases (DEC-13, DEC-15).

#### Scenario: A phase covered by a later read
- **WHEN** the data test reads `documentation.workflow.json`, whose `inventory` and `write` name
  `{"role": "cold-reader"}`
- **THEN** it passes only if `skills/technical-writing/SKILL.md` holds one line placing the read at
  the exit of `write`

#### Scenario: A paper opponent
- **WHEN** `modelling.workflow.json` names `{"role": "cold-reader"}` for `model` and `generate` and
  `skills/conceptual-modelling/SKILL.md` places no read
- **THEN** the data test fails, naming the workflow and the missing line

### Requirement: An opponent is fresh and read-only
In every default workflow, a phase's opponent role SHALL differ from its proponent role, and the
role's `tools.allow` in `role-inventory.json` SHALL exist and hold no `Edit`, `Write` or
`NotebookEdit` (R2, DEC-8).

#### Scenario: The proponent opposes itself
- **WHEN** a phase with proponent `lead` names `{"role": "lead"}` as its opponent
- **THEN** the data test fails, naming the file, the phase and the role

#### Scenario: An opponent that can write
- **WHEN** a phase names `{"role": "builder"}` as its opponent
- **THEN** the data test fails, naming the role and the write tool it holds

### Requirement: The release and documentation criteria name their recorded failures
The `fails` line of release `bump` SHALL also name a changelog line that states a behaviour the
release's merged changes do not have, or that another line of its section contradicts (FC-2). The
`fails` line of documentation `write` SHALL also name a page listed in `evidence/docs-owed.md` that
still states the behaviour the change replaced (FC-3, DEC-12).

#### Scenario: A false highlight fails the bump
- **WHEN** a release's changelog section says delivery runs one session per EPIC while its merged
  changes and another line say one session per stage
- **THEN** the `bump` phase's own `fails` line names that defect

#### Scenario: A stale passage in a listed page fails the write
- **WHEN** `docs-owed.md` lists a page as updated and the page still says a stage merge offers no
  fresh session after the change made it offer one
- **THEN** the `write` phase's own `fails` line names that defect
