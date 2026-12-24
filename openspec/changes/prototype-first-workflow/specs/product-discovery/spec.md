## ADDED Requirements

### Requirement: The narrative is drafted into requirements and a model
After the go, the skill `product-discovery` SHALL draft, from the user's story, use cases,
architecture drivers and a model with example instances without asking the user to define terms one
by one, and SHALL show the draft in plain words before the first screen.

#### Scenario: The draft is shown in plain words
- **WHEN** the story is written and the draft is made
- **THEN** the user reads the things the tool keeps track of, example records and the needs heard, with no schema text

#### Scenario: A need the story does not state is asked
- **WHEN** the story says nothing about who may see the data
- **THEN** no driver is written for it and the question goes into the session's question round

#### Scenario: A project without an architecture folder
- **WHEN** the repository has no `architecture/` folder
- **THEN** no record row is written and the drafted model is under `prototype/model/`

#### Scenario: The person knows where they are
- **WHEN** the draft has been shown
- **THEN** the reply says what was drafted, that it is unreviewed, what comes next and the options

### Requirement: No drafted model element lacks the user's words
Every class, attribute, slot, enumeration and value the draft adds, except an identifier, SHALL
carry a `source` annotation quoting the user, and the check SHALL fail otherwise.

#### Scenario: An invented field fails the check
- **WHEN** the draft holds an attribute with no `source`, or a quote found in no source file
- **THEN** the check names the element and exits 1

#### Scenario: An existing model is left alone
- **WHEN** the project already had a model before the draft
- **THEN** only the elements added since then need a `source`

### Requirement: The drafted model stays a draft until the technical owner reviews it
At a promotion the technical owner SHALL review the drafted model's definitions before approving, and
the seed SHALL name the reviewer and the date.

#### Scenario: A promotion without the review
- **WHEN** the technical owner has not reviewed the drafted model
- **THEN** nothing is promoted
