## ADDED Requirements

### Requirement: A builder brief names the source it follows
The builder brief SHALL hold a `Source:` line: the specification or reference implementation the task
follows, by path or URL, or "none". The builder SHALL report each deviation from it as a substitution.

#### Scenario: A task that ports an algorithm
- **WHEN** the lead briefs a task that ports a published algorithm
- **THEN** the brief's `Source:` line names the publication or the implementation to follow

### Requirement: A ban in a brief names its purpose
A ban in a builder brief SHALL state its purpose and how the result is checked, so that work which
keeps the words and defeats the purpose fails the check.

#### Scenario: A ban on special-casing test inputs
- **WHEN** the lead forbids code that depends on the names of the test inputs
- **THEN** the brief says that no rule may serve one known input, by name or by any other property, and
  how that is checked

### Requirement: The checker fails evidence that does not cover its item
The stage checker SHALL answer "no" on an item when the mechanism asked for was replaced and no decision
allows it, when the gate evidence names no commit or a file the item covers changed after that commit,
or when a branch or threshold exists only for one known test input. Evidence on an earlier commit SHALL
count when no file the item covers has changed since (`evidence-scope` design D-3).

#### Scenario: A replaced mechanism
- **WHEN** an item's result is right, by another mechanism than the brief named, and no decision allows it
- **THEN** the checker answers no and names the replacement

#### Scenario: A replacement that a decision allows
- **WHEN** the same replacement is recorded in a decision of `design.md`
- **THEN** the checker answers yes and cites the decision

#### Scenario: Evidence older than its file
- **WHEN** the gate ran on one commit and a later commit of the stage changed a file the item covers
- **THEN** the checker answers no and names both commits

#### Scenario: An earlier commit with nothing changed since
- **WHEN** the gate ran on the task's commit and only the hand-over note changed after it
- **THEN** the checker accepts the evidence

### Requirement: Two implementations are compared on generated inputs
Where a second implementation exists, the adversarial tester SHALL compare the two on small generated
inputs and reduce each disagreement, as `test-strategy`'s `check-scope.md` says. This SHALL NOT change
when the tester runs.

#### Scenario: A port with its original at hand
- **WHEN** the tester runs on a stage that ports a tool whose original can be executed
- **THEN** its report lists the disagreements found, each reduced to its smallest input
