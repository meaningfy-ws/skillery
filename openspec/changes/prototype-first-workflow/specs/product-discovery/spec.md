## ADDED Requirements

### Requirement: The narrative is drafted into requirements and a model
The skill `product-discovery` SHALL draft, from the user's story, use cases, architecture drivers and
a model with example instances without asking the user to define terms one by one, and SHALL show the
draft in the read-back, before the go: terms in plain words, example records, the needs heard and a
diagram of the model. Nothing is written to the repository before the go.

#### Scenario: The draft is shown in the read-back
- **WHEN** the story and the round's answers have been drafted
- **THEN** the user reads terms, example records, needs heard and a diagram, with no LinkML, and the change's folder is still unchanged

#### Scenario: A need the story does not state is asked
- **WHEN** the story says nothing about who may see the data
- **THEN** no driver is written for it and the question goes into the session's question round

#### Scenario: A project without an architecture folder
- **WHEN** the go is given in a repository with no `architecture/` folder
- **THEN** no record row is written and the model stays inside `prototype/`

#### Scenario: The person knows where they are
- **WHEN** the draft is shown
- **THEN** the message says that it is unreviewed, what comes next and the options

### Requirement: The person corrects a diagram of the model
The diagram SHALL be generated from the model at every showing, never drawn or edited by hand, and a
correction SHALL change the model, pass the check and be shown in a new diagram.

#### Scenario: A correction at the read-back
- **WHEN** the person says that each request also has a due date
- **THEN** the model gains it, the check passes and the new diagram shows it, with only that claim confirmed again

#### Scenario: A removal reaches the diagram
- **WHEN** the person says that a thing in the diagram does not exist
- **THEN** the model loses it and the new diagram no longer shows it

#### Scenario: A screen correction changes the model
- **WHEN** a correction on a screen changes the model
- **THEN** that message shows the new diagram and asks no new question round

### Requirement: No drafted model element lacks the user's words
Every class, attribute, slot, enumeration and value the draft adds, except an identifier, SHALL carry
a `source` annotation quoting words the user typed, and the check SHALL fail otherwise.

#### Scenario: An invented field fails the check
- **WHEN** the draft holds an attribute with no `source`, or a quote that the user did not type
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
