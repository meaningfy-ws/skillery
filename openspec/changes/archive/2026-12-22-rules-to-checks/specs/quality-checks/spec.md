## MODIFIED Requirements

### Requirement: Every Meaningfy Semgrep rule has a fixture test
A Meaningfy Semgrep rule SHALL have the id prefix `mfy-`, SHALL carry in its message the text of the
rule it checks and the fix in one sentence, and SHALL ship with a fixture file beside it that marks
at least one bad case (`ruleid:`) and one good case (`ok:`) (harden-checks-and-tests DEC-15, design
D-3, D-8, D-40; rules-to-checks DEC-10).

#### Scenario: A rule file with another extension
- **WHEN** a change adds `quality/semgrep/rules/mfy-x.yml`
- **THEN** `make validate` fails, naming the file

#### Scenario: A rule that cites the contract entries
- **WHEN** `mfy-contract-violation-caught` cites `design-by-contract:AP-CONTRACT-WEAKENED` in its message
- **THEN** the message form is accepted and `make validate` stays green

#### Scenario: A Semgrep rule without a fixture
- **WHEN** a rule file under `quality/semgrep/` has no fixture file beside it
- **THEN** `make validate` fails, locally and in CI, naming the rule

#### Scenario: A fixture with no good case
- **WHEN** a rule's fixture has a `ruleid:` line and no `ok:` line
- **THEN** `make validate` fails, naming the fixture

#### Scenario: A rule that stops matching
- **WHEN** a rule is edited so that it no longer flags its `ruleid:` line, and Semgrep is installed
- **THEN** the local `make validate` fails, naming the rule

## ADDED Requirements

### Requirement: A Meaningfy rule cites the owner of what it checks
A Meaningfy Semgrep rule SHALL cite in its message the owner of what it checks: a catalogue entry
id, a testing checklist item, an entry id of `design-by-contract`, or for the suppression rule the
suppression convention of `project-setup`.

#### Scenario: A rule that cites a checklist item
- **WHEN** a rule's message cites testing checklist item 17
- **THEN** the message form is accepted and `make validate` stays green

### Requirement: Rule files end in yaml and the fixture check needs no Semgrep
A rule file SHALL end in `.yaml`; a `.yml` file under `quality/semgrep/` SHALL be refused. The
fixture check SHALL need no Semgrep installation (rules-to-checks DEC-19).

#### Scenario: A fixture check on a machine without Semgrep
- **WHEN** `make validate` runs where Semgrep is not installed
- **THEN** the fixture check still runs and passes for a rule with a good and a bad case

### Requirement: A new Meaningfy rule gates after a trial on a real project
A new Meaningfy Semgrep rule SHALL start in `quality/semgrep/report-only/`, SHALL be run on one real
project, and SHALL move to `quality/semgrep/rules/` only after its findings there were read and the
owner approved the move in the pull request. Only a rule in `rules/` SHALL count as a check that
takes an entry out of review (rules-to-checks DEC-7).

#### Scenario: A rule proven on a real project
- **WHEN** `mfy-test-without-assert` ran report-only on the trial project, its findings were read, and the owner approved the move
- **THEN** it moves to `quality/semgrep/rules/` and testing rule 17's "Checked by" value names it

#### Scenario: A rule not yet proven
- **WHEN** a new rule has not run on a real project
- **THEN** it stays in `report-only/` with an end date, and its entry still counts as reviewed

### Requirement: A report-only Meaningfy rule carries an end date
Every rule under `quality/semgrep/report-only/` SHALL carry an end date in its `metadata`. By that
date it SHALL gate or be removed. `make validate` SHALL fail a report-only rule that has no end date
and one whose end date has passed, naming the rule and the date. External rule sources SHALL NOT
need an end date (rules-to-checks DEC-8).

#### Scenario: No end date
- **WHEN** `mfy-dict-as-model` stays in `report-only/` with no end date in its `metadata`
- **THEN** `make validate` fails, naming the rule

#### Scenario: The end date has passed
- **WHEN** a report-only rule's end date is earlier than today
- **THEN** `make validate` fails, naming the rule and its date

#### Scenario: An external source
- **WHEN** an entry of `quality/semgrep/external.json` has mode `report-only` and no end date
- **THEN** `make validate` stays green

### Requirement: Edge layers carry a lower complexity ceiling
A scaffolded project's `make lint` SHALL run a second Ruff pass, `C901` only, over its
`entrypoints/` and `adapters/` folders with a maximum complexity of 5, beside the project-wide
ceiling of 10 (rules-to-checks DEC-9).

#### Scenario: A branchy adapter
- **WHEN** a function in `adapters/` has a cyclomatic complexity of 6
- **THEN** `make lint` fails with one `C901` line for it

#### Scenario: The same function in a service
- **WHEN** a function in `services/` has a cyclomatic complexity of 6
- **THEN** `make lint` passes

### Requirement: Every feature scenario is bound to a test
A scaffolded project SHALL have a make target, `check-features`, that fails when a scenario of a
`.feature` file under its feature test folder is bound to no test, or a test binds a scenario name
that no `.feature` file holds, printing one line per finding. It SHALL run in the project's full
gates (rules-to-checks DEC-13).

#### Scenario: An unbound scenario
- **WHEN** `tests/feature/example.feature` gains a scenario that no test module binds
- **THEN** `make check-features` fails with one line naming the file and the scenario

#### Scenario: A freshly scaffolded skeleton
- **WHEN** `make check-features` runs on a new skeleton
- **THEN** it passes and prints nothing beyond its result line
