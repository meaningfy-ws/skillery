## ADDED Requirements

### Requirement: Engineered realisation starts from what is already recorded or told
After a promotion, the engineered phases SHALL start from what discovery recorded. Engineered
realisation SHALL NOT ask the person for what a record or the person has already answered, and a
recorded fact SHALL be cited, not written again. Each approved need, use case and screen of a
promotion SHALL be named in the EPIC that builds it, or listed as left out.

#### Scenario: Shaping after a promotion
- **WHEN** a promoted project is shaped and a record or the person already answers what shaping would ask, such as a need named in discovery
- **THEN** the answer is taken from there and the person is not asked to tell it again

#### Scenario: The architecture page meets a recorded fact
- **WHEN** the architecture page is written and the purpose or what is out of scope is already recorded
- **THEN** the page points to the record and does not write the fact again

#### Scenario: A recorded no-go
- **WHEN** the work is shaped and something left out of it is already recorded
- **THEN** the shape cites the record and writes out only what is new

### Requirement: A waiting message asks only what is new and says what comes next
Discovery SHALL NOT ask the person for what they have already told or confirmed, and a message of
discovery or shaping that waits for the person SHALL say what comes next.

#### Scenario: A topic already told
- **WHEN** discovery sends its question round and the person has already told one of its topics
- **THEN** that topic is not asked and is shown as a claim to confirm

#### Scenario: A claim already confirmed
- **WHEN** discovery comes to the fate question and the person has confirmed a claim or accepted a screen
- **THEN** they are not asked about it again, and both promotion approvals are still asked

#### Scenario: A waiting message while shaping
- **WHEN** shaping waits for the person
- **THEN** the message says where the work stands, what comes next and the options

### Requirement: Architecture records are current after each delivered change
In a repository that keeps architecture records, each delivered change SHALL leave them claiming
nothing that is not built and missing nothing built that they cover.

#### Scenario: A delivered change
- **WHEN** a change that adds or removes something the records cover is delivered
- **THEN** the records say so once it is delivered

#### Scenario: A module with no record
- **WHEN** a change is delivered and a top-level module of the product has no record, even an empty one or the start command
- **THEN** the change adds its component record

#### Scenario: An interface with no specification
- **WHEN** a change is delivered and the product serves an HTTP interface that has no specification of its own
- **THEN** the records still hold that interface
