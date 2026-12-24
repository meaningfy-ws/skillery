## MODIFIED Requirements

### Requirement: The brainstorm writes nothing before the go
The `product-discovery` skill SHALL run the brainstorm with the question round, read-back and words
per role of `live-conversation`, citing it and restating none of them, and SHALL write the business
user's story, the use cases and the model with its example instances only after the user's explicit
go on the read-back (DEC-1).

#### Scenario: Nothing is written before the go
- **GIVEN** a brainstorm in which the user has not yet said go
- **WHEN** the change's folder is read
- **THEN** no file has been written or changed by the brainstorm

#### Scenario: The story lands after the go
- **WHEN** the user says go after the read-back
- **THEN** the story is written to the change's `inputs/` and read back to the user

#### Scenario: A go with a correction is not yet a go
- **WHEN** the user answers the read-back with a correction
- **THEN** only the corrected claim is confirmed again and nothing is written before the go

## ADDED Requirements

### Requirement: Discovery is one session with one question round
The story, use cases, model and screens phases SHALL run as one session led by `product-discovery`:
one message holding every question about the story, the use cases and the model, then one read-back
of all three with the list of screens and the open items.

#### Scenario: One round before the first screen
- **WHEN** a person brainstorms a feature in a project with no model
- **THEN** one message asks about the story, the use cases and the model, one read-back confirms them,
  and the next message that waits for the person shows the first screen

#### Scenario: An unanswered question stays open
- **GIVEN** a round in which the person did not say what a rejected request looks like
- **WHEN** the read-back is given
- **THEN** that item is listed as open and is asked at the screen that needs it

#### Scenario: What is already recorded is not asked again
- **GIVEN** a project that already holds a model with example instances and a use case for the feature
- **WHEN** the round is asked
- **THEN** it asks only what they do not answer, and the read-back names the records it will use

### Requirement: The go writes the records without further questions
On the go the skill SHALL first write the confirmed read-back to the change's story file, then the
other records. Between the go and the first screen it SHALL ask nothing, except about a confirmed
claim that cannot be recorded as stated.

#### Scenario: Two confirmed values cannot both be recorded
- **GIVEN** a go on example values that contradict each other once written as instances
- **WHEN** the model check fails
- **THEN** the skill asks about that claim only and changes no other confirmed claim

### Requirement: An open item is never filled by a guess
An open item SHALL be asked at the screen that needs it, or inside the read-back when it leaves no
screen buildable.

#### Scenario: Nothing can be built yet
- **GIVEN** answers from which no screen can be listed
- **WHEN** the read-back is given
- **THEN** it asks only what the first screen needs

### Requirement: The one session writes the same records and passes the same checks
The session SHALL write each record in the form of its owning skill and SHALL pass the same checks:
the story; each use case's text and row; the model and example instances, the competency questions
with their agreed answers and the domain person's review; the screen rows; the UX decisions; the
three gates; the record check.

#### Scenario: A finished session leaves every record
- **WHEN** a session in a project with an `architecture/` folder reaches the approval
- **THEN** each record listed above exists and the record check reports no finding

### Requirement: Screens are shown and corrected one at a time
The skill SHALL show one screen, take the person's corrections and acceptance, and only then show the
next. A correction that proves a recorded claim wrong SHALL update that record in the same turn and
say which, with no new question round.

#### Scenario: One screen per turn
- **GIVEN** a confirmed list of three screens
- **WHEN** the first is ready
- **THEN** only that screen is shown for correction, as screen 1 of 3

#### Scenario: A screen correction reaches its record
- **WHEN** the person says on a screen that a step of the use case is wrong
- **THEN** the use case is updated in that turn and the message says so

### Requirement: Each pause says where the session stands
Every message of the session that waits for the person SHALL say where the session stands, what comes
next and the options the person has.

#### Scenario: Status at a screen
- **WHEN** the second of three screens is shown
- **THEN** the message says screen 2 of 3, what follows it, and that they may correct it, accept it or stop

#### Scenario: A resumed session
- **GIVEN** a session stopped after the first screen was accepted and its row written
- **WHEN** it is resumed
- **THEN** the first message says what is recorded, what comes next and the options, and asks no
  answered question again
