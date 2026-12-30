# test-strategy Specification

## Purpose
The catalogue holds one discipline for knowing how any work succeeds and how it fails, before the
work starts: the `test-strategy` skill. This capability covers what that skill owns (the loop, the
definition of a test, the six questions, the five stances), the matrix that maps each activity
family and question to the check that answers it, the inventory behind the matrix, and the proofs
that keep them honest (inventory coverage, one home per fact, the trigger probes).

## Requirements

### Requirement: One discipline, stated once
The catalogue SHALL hold one skill, `test-strategy` in `meaningfy-core`, that owns four things, two of them the loop every activity follows (state how the work succeeds and how it fails before doing it, do it, challenge it against those criteria, decide, revise) and the definition of a test (a criterion agreed before the work, a pass or fail result, and its evidence) (EPIC DEC-1..DEC-4, DEC-7).

#### Scenario: Looking up what a test is
- **WHEN** a contributor asks what counts as a test for an offer review
- **THEN** `test-strategy` defines it, and `executive-communication` states no competing definition

#### Scenario: A review finding without a criterion
- **WHEN** a reviewer reports "this section feels weak" with no criterion
- **THEN** the skill's rule turns it into a criterion or records it as an opinion, not as a failed test

### Requirement: The questions and stances are owned and cited
`test-strategy` SHALL also own the other two of its four things, the six questions (`VAL`, `VER`, `ADQ`, `ROB`, `CLR`, `RSK`) and the five stances (verifier, validator, adversary, cold reader, checker) (EPIC DEC-1..DEC-4, DEC-7).
Other skills SHALL cite the loop, the definition, the six questions and the five stances, not restate them.

#### Scenario: Another skill needs the questions
- **WHEN** another skill needs the six questions
- **THEN** it cites them and does not restate them

### Requirement: Every activity family has a matrix
`test-strategy` SHALL have one reference per activity family (software, documentation, DevOps, UI,
shaping, modelling, architecture, generic writing), each a table of question, check with its id,
technique owner, tool, moment, decided by (a person for every `VAL` row) and status `exists`, `gap`
or `accepted`, with at least one row for each of the six questions; a `gap` row SHALL name the EPIC
expected to fill it or "none yet", and an `accepted` row SHALL state why the gap is left open.

#### Scenario: A family with no checks today
- **WHEN** the UI family is read
- **THEN** its file lists the six questions, each with a check or a `gap` row naming its EPIC

### Requirement: Closed families and the cross-cutting reference
A closed family (requirement *A closed family stays closed*) SHALL hold no `gap` row. A
`cross-cutting` reference with the same columns MAY hold checks that apply to every family; it is
exempt from the six-question rule (DEC-6, design D-2; activity-test-profiles DEC-2).

#### Scenario: A closed family
- **WHEN** the documentation family is read after it was closed
- **THEN** its file lists the six questions, each with a check or an `accepted` row stating why the gap is left open

### Requirement: The matrix covers every check the catalogue has
Every check found in the catalogue SHALL appear in `references/inventory.md` with an id `CHK-<n>`
(an unpadded number), and every id SHALL be cited by at least one family file or the
`cross-cutting` reference; `make validate` SHALL fail on an uncited or an undefined id, and on a
family file without a row for one of the six questions (DEC-12, design D-7).

#### Scenario: A check left out of the matrix
- **WHEN** `inventory.md` defines `CHK-7` and no family file nor `cross-cutting.md` cites it
- **THEN** `make validate` fails, naming `CHK-7`

#### Scenario: A family without a robustness row
- **WHEN** `devops.md` has no row for `ROB`
- **THEN** `make validate` fails, naming `devops.md` and `ROB`

#### Scenario: A family file cites an unknown check
- **WHEN** `software.md` cites `CHK-99` and the inventory has no such id
- **THEN** `make validate` fails, naming `software.md` and `CHK-99`

### Requirement: Techniques stay with their owners
A family file SHALL name the owning skill of each technique and SHALL NOT restate its steps; each
owning skill SHALL carry one line naming the questions it answers in the matrix (DEC-5, DEC-8,
design D-8).

#### Scenario: The Python testing checklist
- **WHEN** a contributor looks for how to write a property test
- **THEN** `software.md` points to `cosmic-python`'s testing checklist, which holds the rule

### Requirement: A non-code activity uses the skill
The skill's Quick Start SHALL take a non-code activity (a LinkedIn post) through the loop: its
success and failure stated first, then the checks taken from the `generic-writing` matrix, each
citing its row (DEC-12).

#### Scenario: Writing a post
- **WHEN** an agent is asked to write a LinkedIn post and loads `test-strategy`
- **THEN** it states how the post succeeds and fails before drafting, and runs the checks the `generic-writing` rows name

### Requirement: The skill's trigger is proven against its neighbours
`tests/trigger_probes.yaml` SHALL hold two positive probes for `test-strategy` and near-miss probes
against `clarity-gate`, `bdd-gherkin`, `technical-writing` and `meaningfy-code-review` (DEC-12).

#### Scenario: A Gherkin request
- **WHEN** the probe "write Gherkin scenarios for this acceptance criterion" is evaluated
- **THEN** it expects `bdd-gherkin`, as a near-miss of `test-strategy`

### Requirement: The matrix names the audit of a test suite
The software matrix SHALL hold an `ADQ` row for the test suite audit, owned
by `test-suite-care` (the UI matrix row is deferred with stage 2, design D-43). The rows of the
testing checklist SHALL name the developer's lanes among their moments.
The matrix's questions, stances and columns SHALL NOT change (test-suite-care
DEC-9; design D-13).

#### Scenario: Which check says a suite is worth its cost
- **WHEN** someone reads the software matrix for the adequacy of the tests
- **THEN** a row names the test suite audit, its owner `test-suite-care` and "the developer" as the one who decides

### Requirement: The UI matrix has no open gap
The UI family file SHALL name `ui-testing` as the technique owner of its `VER`, `ROB`, `ADQ` and
`RSK` rows, with `ADQ` held by the broken-screen check and `RSK` by the browser and device matrix,
each with its own check id in the inventory; `CHK-58` SHALL point to `ui-testing` (DEC-3, DEC-4,
design D-7).

#### Scenario: Who checks that UI scenarios catch a broken screen
- **WHEN** someone reads the `ADQ` row of the UI matrix
- **THEN** it names the broken-screen check, its id, the owner `ui-testing` and status `exists`

### Requirement: A check runs only when its result is uncertain
`test-strategy` SHALL state, once, that a test run whose result is already known is not run, and
that the next gate which runs that test anyway is its evidence. A non-test check (lint, types,
architecture, docs) MAY be re-run, because it is cheap. Its *Before you hand over* rows SHALL
re-run only the checks whose result is now uncertain. `epic-delivery` SHALL apply the principle
and cite it, never restate it (epic-delivery-test-gates DEC-2).

#### Scenario: A certain result
- **WHEN** a check's last run was green and nothing it reads has changed in a way that could change the outcome
- **THEN** it is not re-run, and the next scheduled gate is its evidence

#### Scenario: A cheap non-test check
- **WHEN** a formatting fix follows a green lint run
- **THEN** lint may be re-run, and no test is

### Requirement: The gate ladder names each rung's owner and queue
`test-strategy` SHALL state the gate ladder once, in `references/software.md`.

#### Scenario: Where the ladder is stated
- **WHEN** a reader looks for the gate ladder in `test-strategy`
- **THEN** it is stated once, in `references/software.md`

### Requirement: The gate ladder has four rungs
The ladder SHALL have four rungs:
the narrow check (the builder, each edit, the edited test file and lint, unqueued); the task gate
(the builder, once per task, the selected tests plus the non-test checks, unqueued except its
fast-lane fallback); the seed (the lead, at stage start, in the background, queued); the full gates
(the lead, once per stage and once after the fix pass, queued; where the repository's merge policy
makes CI the full run, the one after the fix pass is CI's).

#### Scenario: A builder's runs
- **WHEN** a builder reads the ladder before editing
- **THEN** it runs the edited test file and lint per edit, and the task gate once per task, and neither takes the queue

#### Scenario: The lead's runs
- **WHEN** a lead starts a stage that builders will follow
- **THEN** the ladder gives it the seed in the background and the full gates once before the PR and once after the fix pass, both through the queue where the project has one

#### Scenario: CI is the full run after the fix pass
- **WHEN** the repository's merge policy is `merge-on: ci` with `ci-lanes: all`
- **THEN** the ladder gives the lead no local full gates after the fix pass

### Requirement: Heavy lanes queue and the ladder is cited
Heavy lanes SHALL queue where the
project has the queue (`rdf_persistence_test_control.run_queue`, one lock per user); narrow runs and
CI SHALL NOT. The ladder SHALL cite *When a check runs* and not restate it, and `epic-delivery`
SHALL cite the rungs and never restate them (test-gate-ladder DEC-1, DEC-2, DEC-7;
delivery-economy DEC-9).

#### Scenario: CI
- **WHEN** CI runs a heavy lane
- **THEN** the ladder says it does not queue

#### Scenario: One home for the rungs
- **WHEN** a reader looks for the rung table in `epic-delivery`
- **THEN** `stage-loop.md` step 2 cites `test-strategy` `references/software.md`, *The gate ladder*, and has no table of its own

### Requirement: The seed's testmon traps are stated once
The seed rung SHALL state two facts of pytest-testmon 2.4.0, and no other skill SHALL state them:
with `-m` or `-k`, testmon turns selection off unless `--testmon-forceselect` is set; beside
pytest-cov with branch coverage on, it raises `TestmonException` and records nothing, so the seed
runs without coverage, as its own run (test-gate-ladder DEC-3, DEC-8).

#### Scenario: A seed filtered by marker
- **WHEN** a seed or a selection run passes `-m "unit or feature"`
- **THEN** the rung says it also needs `--testmon-forceselect`, or testmon selects nothing

#### Scenario: A seed folded into the coverage run
- **WHEN** someone proposes recording the selection data in the full gates' coverage run
- **THEN** the rung says testmon 2.4.0 aborts there with `TestmonException` and records nothing, so the seed stays a run of its own without coverage

#### Scenario: A copy elsewhere
- **WHEN** a skill other than `test-strategy` states `--testmon-forceselect` or `TestmonException`
- **THEN** `tests/test_test_strategy.py` fails and names the file

### Requirement: The software rows name the static and import-contract checks
The inventory of `test-strategy` SHALL hold one `CHK-<n>` for each of: the wider Ruff selection,
the Meaningfy Semgrep rules, the ls-lint and checkmake checks, the
import-contract check and the tester's stateful and contract-driven methods. The software family
file SHALL cite each with status `exists`, and SHALL hold no row with status `gap → B`. The
mutation row (`ADQ`, whether the tests bite) SHALL have status `accepted`, with the reason that
the weekly mutation runs were dropped.

#### Scenario: Do the tests bite
- **WHEN** a contributor looks up `ADQ` in the software family file
- **THEN** the mutation row has status `accepted` and states that the weekly mutation runs were dropped

#### Scenario: A gap left behind
- **WHEN** the software family file holds a row with status `gap → B`
- **THEN** `make validate` fails, naming the row

### Requirement: Software rows point to the catalogue for rule detail
A row SHALL point to the "Checked by" column of the `cosmic-python` catalogue for the per-rule detail
and SHALL NOT list rules (harden-checks-and-tests DEC-2, DEC-14, D-35).

#### Scenario: Which rule does Semgrep check
- **WHEN** a contributor looks up the static rules in the software family file
- **THEN** the row points to the catalogue's "Checked by" column and holds no rule list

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
- **WHEN** a stage's survey finds no failure for a gap row of its family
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

### Requirement: The generic-writing matrix holds the profiles as rows
`test-strategy`'s `references/generic-writing.md` SHALL hold, for each of the three profiles (offer,
public post, and message, which covers sales messages), one `VAL` row for the criteria stated before
drafting, decided by the owner, and one `ROB` row for the adversarial reader.

#### Scenario: Two rows for each profile
- **WHEN** a contributor reads `generic-writing.md`
- **THEN** each of the three profiles has one `VAL` row and one `ROB` row

### Requirement: The profile rows carry a status, a check id and an owner
`test-strategy`'s `references/generic-writing.md` SHALL hold, for each of the three profiles (offer, public post, and message), that `VAL` row and that `ROB` row each with status `exists`, the profile's check id defined in `references/inventory.md`, and the owning skill as technique owner (`proposal-writing`, `meaningfy-voice`, `executive-communication`, in that order; design D-38). A technique owner in a plugin of the
marketplace `vaultsmith` SHALL be named as the plugin and the skill.

#### Scenario: Looking up the check for an offer
- **WHEN** a contributor reads the `ROB` rows of `generic-writing.md`
- **THEN** one row names `proposal-writing` of the plugin `meaningfy-sales` as technique owner and a subagent briefed per `guardrails` as the tool, with status `exists`

#### Scenario: A row whose owning skill holds no profile
- **WHEN** a `ROB` row of `generic-writing.md` names `executive-communication` and that skill has no `## Review profile` section
- **THEN** `make validate` fails, naming the skill

#### Scenario: An owning skill without its rows
- **WHEN** `generic-writing.md` has no `ROB` row with status `exists` that names `meaningfy-voice`
- **THEN** `make validate` fails, naming `meaningfy-voice` and `ROB`

### Requirement: The generic-writing rows name their tool, gaps and no role
Every `ROB` row SHALL name, as
its tool, a fresh subagent briefed per `guardrails`. The `ADQ` row of that file on whether the
writing checks would catch a bad piece SHALL have status `accepted`, with the reason that this
work is assessed and reviewed, not tested (DEC-11), and no row of the file SHALL have a `gap`
status that names `generic-task-test-profiles`. No row SHALL name a reader's role.

#### Scenario: A role written into test-strategy
- **WHEN** a file under `skills/test-strategy/` names a reader's role ("sceptical buyer", "opposing counsel", "stranger scrolling", "busy recipient")
- **THEN** `make validate` fails, naming the file

### Requirement: Quotations of the generic-writing rows agree with them
Where `test-strategy`'s SKILL.md or the head of `generic-writing.md` quotes one of these rows or its status, the quotation SHALL agree with the row.
The profiles SHALL add no question, stance or
column to the matrix (generic-task-test-profiles DEC-5, DEC-6; test-strategy DEC-5, DEC-8).

#### Scenario: The skill's example for a post
- **WHEN** a contributor reads the six questions in `test-strategy`'s SKILL.md, column *Example in a post*
- **THEN** the `ROB` example is the adversarial reader's read and the `ADQ` example says the gap is `accepted`, as the rows of `generic-writing.md` do

### Requirement: A run that is already paid for is not repeated
`test-strategy` SHALL state three rules beside the gate ladder, once: the seed runs only where
builders will run the selection it records; a seed that passed on the commit being gated is that
commit's unit and feature result, so no other run of those lanes is needed before the full gates;
and the full gates are one `make check-all`, never that and its lanes again by hand (DEC-5, D-8).

#### Scenario: A stage the lead does alone
- **WHEN** no builder will run `make test-changed` in the stage
- **THEN** the rule says not to seed

#### Scenario: A seed on the gated commit
- **WHEN** the seed passed on a commit and nothing changed since
- **THEN** its result stands for the unit and feature lanes and `make test-fast` is not run

#### Scenario: Lanes by hand after the full gate
- **WHEN** `make check-all` passed
- **THEN** `make test-unit` and `make test-feature` are not run on the same commit

### Requirement: A pass names what it covers
`test-strategy` SHALL state that a pass holds only for the object checked (the inputs, the content and
the step), that a report names that object and what is not covered, and that checks not run, refused,
fallen back or timed out are counted apart from passes. It SHALL be the one home of this rule; other
skills SHALL cite it or state only their own step (`evidence-scope` DEC-2).

#### Scenario: A score on the cases used for tuning
- **WHEN** wording was revised until 20 of 20 queries passed and someone asks whether it works
- **THEN** the agent says the 20 queries were used for tuning and asks for queries its author has not seen

#### Scenario: A trusted reference that is wrong
- **WHEN** our tool and a trusted tool disagree on an input, and the specification supports ours
- **THEN** the agent settles it by the specification, against the reference, and keeps the case as a test

#### Scenario: A clean exit with nothing in it
- **WHEN** a check exits 0 and its output is empty or lacks expected rows
- **THEN** the agent counts it as not run, not as a pass

#### Scenario: A one-line fix
- **WHEN** a subagent reports a typo fix
- **THEN** its report has at most 16 lines and asks for no further run, split or review

### Requirement: Each activity names what its pass misses
`references/check-scope.md` SHALL hold one table with, per activity, what a pass covers, what it misses,
the cheapest second check and its owner. Every `CHK-` id in it SHALL be defined in
`references/inventory.md`. Where no check exists the row SHALL say "gap"; it SHALL NOT invent one.

#### Scenario: An id that the inventory does not define
- **WHEN** the table cites a `CHK-` id that `inventory.md` does not define
- **THEN** `make validate` fails and names the id
