# live-conversation Specification

## Purpose

How a lead agent reports, asks and confirms with a person in a live session, including the
question format; one skill owns it and the other skills and agents cite it.

## Requirements

### Requirement: One home for the live conversation
`live-conversation` in `meaningfy-core` SHALL own how a lead agent reports, asks and confirms with a
person in a session, including the question format; other skills and agents SHALL cite it and SHALL
NOT restate it. A decision taken later and alone SHALL use the decision card of
`executive-communication` (DEC-1, DEC-2, DEC-3).

#### Scenario: A neighbour cites the format
- **WHEN** `epic-delivery` tells its lead how to ask the developer
- **THEN** it cites the question format of `live-conversation` and lists no option or recommendation rule of its own

### Requirement: The result comes first, a picture before prose
A lead agent's message to the person SHALL open with its result or recommendation; three or more
parallel items SHALL be shown as a table or a diagram before any prose about them; each term the
person may not know SHALL be explained in one plain sentence, in the words of the person's role.

#### Scenario: A business owner gets the result
- **WHEN** the person has said they are the business owner and the agent reports a design direction with three parts
- **THEN** the message opens with the direction, shows the three parts as a table, and names no internal id without explaining it

### Requirement: Open questions while no options exist
While the agent cannot yet name options, it SHALL ask open questions (who, what, when, where, why,
how), one concern each, and SHALL NOT invent options; once options are known, it SHALL ask decision
questions (DEC-9).

#### Scenario: A vague goal
- **WHEN** the person asks for a design with only a one-line goal
- **THEN** the agent asks open questions about who uses it, what changes and why, and offers no options

### Requirement: A proposed picture to correct
When the subject has parts, steps or relations, the agent SHALL offer, as one elicitation method, a
table or a text diagram of its current understanding and ask its questions on that picture, asking
what is wrong or missing; how the picture is drawn SHALL follow the skill that owns that notation
(DEC-8).

#### Scenario: The modeller shows its draft concepts
- **WHEN** the modeller has heard enough to name four concepts
- **THEN** it shows them in a table with their relations and asks what is wrong or missing in it

### Requirement: Decision questions in one round
A decision question SHALL give the context to decide and no more, two to four options, one marked
recommended with its reason, a picture or a path where one exists, and never a bare id; open
questions SHALL go together in one message, unless an answer changes the next question.

#### Scenario: Two independent decisions
- **WHEN** the agent holds two decisions, neither depending on the other
- **THEN** it asks both in one message, each with options and one recommended with its reason

### Requirement: Confirmation in the fewest words
Before it writes, the agent SHALL state its understanding as numbered claims for the person to mark
only what is wrong; a claim it is unsure of SHALL show its strongest other reading for the person to
pick; it SHALL write only on an explicit yes (DEC-10).

#### Scenario: One claim is wrong
- **WHEN** the agent confirms five numbered claims and the person answers "3 is wrong: nightly, not hourly"
- **THEN** the agent corrects claim 3, writes nothing until the person says yes, and re-asks none of the other four
