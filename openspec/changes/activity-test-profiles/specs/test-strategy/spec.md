<!-- Re-shape 2026-12-03 (design D-48, D-53): the families narrowed to documentation and shaping;
     re-signed in task 0.4 (D-54): *A gap without a failure*, *A family that left the EPIC*,
     *Vale on the docs tree*, *A tool with nothing to read*, *A closed family*, and *A gap row added
     later* (its requirement changed by D-30's rejection). The other scenarios
     are as signed off on 2026-11-14. -->

## ADDED Requirements

### Requirement: A family's gaps are filled from recorded failures or accepted
For the documentation and shaping families, a check SHALL be added only where a recorded failure
exists that it would have caught, one technique or tool per gap, in the skill that owns the
activity. Once a family is closed, each of its matrix rows SHALL have the status `exists` or
`accepted`, and an `accepted` row SHALL state why (activity-test-profiles DEC-2, DEC-6, DEC-7,
DEC-9).

#### Scenario: A gap with a recorded failure
- **WHEN** the shaping stage's survey records a PLAN whose invariant missed a write path, found only by the tester after the stage was built
- **THEN** the stage adds the invariants technique to `epic-planning`, with a worked example showing it catching that failure, and the row becomes `exists`

#### Scenario: A gap without a failure
- **WHEN** the documentation stage's survey finds no failure for the `RSK` question
- **THEN** no check is added, and the row becomes `accepted` with the reason and the sources searched

#### Scenario: A stage with no failure at all
- **WHEN** a stage's survey records no failure for any gap row of its family
- **THEN** the stage ships only the survey record and the `accepted` rows, and edits no skill other than the family's rows in `test-strategy`

### Requirement: A gap row left by its EPIC is accepted
When the developer takes a family out of the EPIC that a `gap` row names, the row SHALL become
`accepted`, decided by the developer, with a reason that says it was not surveyed, names the EPIC
and the date, and says that an issue recording a failure reopens it; no survey SHALL be needed for
it (activity-test-profiles DEC-3, DEC-9; design D-53).

#### Scenario: A family that left the EPIC
- **WHEN** the DevOps family leaves `activity-test-profiles` with its `ADQ` row still `gap → C`
- **THEN** the row becomes `accepted` with a reason naming the EPIC, the date and "not surveyed", and no row in `devops.md` names C

### Requirement: A family's failures come from a recorded survey
A change that fills a family's `gap` rows, or accepts them after a survey, SHALL keep the survey in
its `evidence/` folder: the rows, the failures found with their sources, the sources searched, and
one decision per gap row and per candidate check, `fill` or `accept`; the developer SHALL confirm
the decisions before a check is written. A tool's findings SHALL count as a failure only for a rule
the developer marks as worth fixing (activity-test-profiles DEC-3, DEC-7; design D-5, D-6).

#### Scenario: A candidate tool with only noise
- **WHEN** a tool's run on a real docs tree produces findings and the developer marks none of its rules as worth fixing
- **THEN** the tool is not adopted, its `gap` row becomes `accepted`, and the run's summary stays in `evidence/`

#### Scenario: A check proposed without a failure
- **WHEN** a diff adds a check whose decision line names no failure id
- **THEN** the checker reports it and the check is removed before the PR

### Requirement: A closed family stays closed
`make validate` SHALL fail when a closed family's file holds a row whose status is not exactly
`exists` or `accepted`, or an `accepted` row without a reason. A family is closed when its file is
in the list of closed families that the tests of `test-strategy` hold. A closed family SHALL stay
gap-free: a failure found later SHALL be recorded as an issue, and the change that takes the issue
reopens the row (design D-11, D-30).

#### Scenario: A gap row added later
- **WHEN** a later change adds a `gap → D` row to `documentation.md`, which is a closed family
- **THEN** `make validate` fails, naming `documentation.md` and the row

### Requirement: A tool is adopted only after a run on a real tree
A tool SHALL be adopted as a check of a family only after one recorded run on a real tree of the
kind it will check. The run SHALL be read-only, and its summary, kept in the change's `evidence/`
folder, SHALL name no host, address, client, person or secret path. A tool that found nothing to
read SHALL be recorded as not run and SHALL NOT be adopted (activity-test-profiles DEC-7; design
D-7, D-17).

#### Scenario: Vale on the docs tree
- **WHEN** Vale is run on skillery's `docs/` with the candidate packages
- **THEN** the tree is unchanged afterwards, and `evidence/toolrun-vale.md` holds the version, the command, counts per rule and three examples per rule

#### Scenario: A tool with nothing to read
- **WHEN** a candidate tool finds no file of the kind it checks in the tree
- **THEN** its summary says so, and the tool is not adopted

## MODIFIED Requirements

### Requirement: Every activity family has a matrix
`test-strategy` SHALL have one reference per activity family (software, documentation, DevOps, UI,
shaping, modelling, architecture, generic writing), each a table of question, check with its id,
technique owner, tool, moment, decided by (a person for every `VAL` row) and status `exists`, `gap`
or `accepted`, with at least one row for each of the six questions; a `gap` row SHALL name the EPIC
expected to fill it or "none yet", and an `accepted` row SHALL state why the gap is left open. A
closed family (requirement *A closed family stays closed*) SHALL hold no `gap` row. A
`cross-cutting` reference with the same columns MAY hold checks that apply to every family; it is
exempt from the six-question rule (DEC-6, design D-2; activity-test-profiles DEC-2).

#### Scenario: A family with no checks today
- **WHEN** the UI family is read
- **THEN** its file lists the six questions, each with a check or a `gap` row naming its EPIC

#### Scenario: A closed family
- **WHEN** the documentation family is read after it was closed
- **THEN** its file lists the six questions, each with a check or an `accepted` row stating why the gap is left open
