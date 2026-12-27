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
recommended with its reason, a picture or its path where one exists, and never a bare id; open
questions SHALL go together in one message, unless an answer changes the next question.

#### Scenario: Two independent decisions
- **WHEN** the agent holds two decisions, neither depending on the other
- **THEN** it asks both in one message, each with options and one recommended with its reason

### Requirement: A decision question stands alone
A decision question SHALL be answerable from its own text: the decision in plain words with no
unexplained id; two or three lines of context, more only when there is nothing to link to, saying what the choice changes and what happens on each
answer; a permalink to the exact section to read first, file and lines at the committed head; and the
recommendation with its reason (#1149).

#### Scenario: A closing round about a pushed plan
- **WHEN** a planner asks the owner to accept a risk that the pushed `design.md` describes
- **THEN** the question says in plain words what could go wrong and what follows from each answer, and links to the lines of that risk at the head commit

### Requirement: A relayed round is held to the same rule
A coordinator that relays another agent's round to the person SHALL hold each question to the
requirement *A decision question stands alone* (#1149).

#### Scenario: A coordinator relays a short line
- **WHEN** a worker returns "RISK-8: infra hands over the dump. Recommended: yes." for the owner
- **THEN** the coordinator adds the missing parts from the plan or sends the question back, and the owner never sees that line alone

### Requirement: A question with nothing to link to
Where nothing pushed can be linked, a decision question SHALL give the file, the lines and a quotation
of the lines that decide, or say that nothing is written (#1149).

#### Scenario: Nothing is written yet
- **WHEN** a decision question comes before any file exists
- **THEN** its *Read first* line says that nothing is written, and its context holds all that is needed to answer

### Requirement: Confirmation in the fewest words
Before it writes, the agent SHALL state its understanding as numbered claims for the person to mark
only what is wrong; a claim it is unsure of SHALL show its strongest other reading for the person to
pick; it SHALL write only on an explicit yes (DEC-10).

#### Scenario: One claim is wrong
- **WHEN** the agent confirms five numbered claims and the person answers "3 is wrong: nightly, not hourly"
- **THEN** the agent corrects claim 3, writes nothing until the person says yes, and re-asks none of the other four
