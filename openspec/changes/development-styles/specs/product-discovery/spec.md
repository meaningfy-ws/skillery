## ADDED Requirements

### Requirement: The session ends in the fate decision
Once the user has approved the screens and records, the skill SHALL ask for the fate decision, one of
discard the prototype, promote what was approved, or drop the idea, and SHALL record it with a
decision id. It SHALL promote only with the business user's approval of the content and the technical
owner's approval of the promotion, and SHALL set screen rows to `planned` only on a promotion.

#### Scenario: Discard
- **WHEN** the fate decision is discard
- **THEN** `prototype/` is deleted, the story stays, and no seed is written

#### Scenario: One approval is not a promotion
- **WHEN** the business user approves the content and the technical owner has not approved
- **THEN** no seed is written and no row becomes `planned`

## MODIFIED Requirements

### Requirement: The prototype lives in its own folder and leaves at exit
The prototype SHALL live in `prototype/` at the project root on the change's branch, and SHALL leave
it by the fate decision: deleted on discard or drop; on promotion deleted, or the part the technical
owner keeps named in the seed for a frontend EPIC (DEC-7).

#### Scenario: The prototype has one home
- **WHEN** a prototype is built for a change
- **THEN** its code is under `prototype/` at the project root on that change's branch

#### Scenario: A kept part is named
- **WHEN** a promotion keeps part of the prototype
- **THEN** the seed's fate decision names that part

### Requirement: A screen row's status follows approval and archive
A screen row SHALL be `draft` until a promotion at the fate decision and `planned` from then,
realised by the change that holds the seed and read by that user; approving the prototype alone
SHALL NOT change it. It SHALL become `present` at the archive of the change it names, and a change
that builds the screen SHALL NOT edit it.

#### Scenario: Approval makes the rows planned
- **GIVEN** two draft screen rows the user has read and agreed with
- **WHEN** the fate decision is promote, with both approvals
- **THEN** both are `planned`, with the change that holds the seed, the user's name and the date
- **AND** the record check reports no finding for them

#### Scenario: The archive makes a screen present
- **GIVEN** a planned screen row realised by a change that has just been archived
- **WHEN** the archive step for planned rows has run
- **THEN** the row is `present`

### Requirement: A project without an architecture folder gets no records
In a project without an `architecture/` folder the skill SHALL create none and, on a promotion, SHALL
give the screens, each with its use case in words, and the UX decisions in the seed only, both headed
"no records at this tier".

#### Scenario: No architecture folder, no record
- **GIVEN** a Script-tier project without an `architecture/` folder
- **WHEN** the fate decision is promote, with both approvals
- **THEN** no `architecture/` folder is created
- **AND** the seed's screen and UX sections are filled in words, headed "no records at this tier"

### Requirement: An approved prototype becomes a seed
On a promotion the skill SHALL write `inputs/seeds/prototype.md`, which `epic-planning` reads,
holding: the approved story or its path; each screen with its `SC-` id and cited use case ids; the UX
decisions' `ADR-` ids; each domain interface with its operations.

#### Scenario: The seed holds every section
- **WHEN** the prototype is promoted
- **THEN** `inputs/seeds/prototype.md` exists and holds each of the listed sections

### Requirement: The seed also holds the model used, the gaps, the commit and the approval
On a promotion the skill SHALL write `inputs/seeds/prototype.md`, which `epic-planning` reads,
holding: the model classes and example instances used; each field the screens needed that the model
lacks, sent to the fit test (`skills/living-specification/SKILL.md#fit-test-and-ride-along`); the
prototype's commit; the fate decision with its id, both approvals and the kept part; and the user's
approval and date (DEC-10).

#### Scenario: A field the model lacks goes to the fit test
- **GIVEN** a screen field that no model class carries
- **WHEN** the seed is written
- **THEN** the field is listed in the seed as sent to the fit test of `living-specification`

### Requirement: The discovery is merged before shaping
The seed and the records SHALL be merged before the change has a `proposal.md`; a change that has one
SHALL NOT be used for a new discovery.

#### Scenario: Discovery is merged before shaping
- **GIVEN** a promoted prototype whose rows and seed are on the change's branch
- **WHEN** the user asks to shape the EPIC
- **THEN** the branch is merged first, without a `proposal.md`, and shaping starts on a new branch
