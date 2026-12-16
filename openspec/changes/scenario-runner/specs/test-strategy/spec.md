## ADDED Requirements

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
