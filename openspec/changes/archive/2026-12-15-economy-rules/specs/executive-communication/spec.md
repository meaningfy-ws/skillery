## MODIFIED Requirements

### Requirement: A message is written against stated criteria and read by a busy recipient
`executive-communication` SHALL hold the message profile in a `## Review profile` section, for
decision requests, client messages (sales emails and follow-ups included, design D-38), and
internal messages: what makes the message succeed and fail, the reader's role (a busy recipient)
and what that reader attacks. The criteria SHALL be stated from the profile after the diagnosis and
before drafting, without waiting for a confirmation. When the recipient is outside Meaningfy, the
reader SHALL run by the brief of `guardrails` before the message is handed over, and the criteria
SHALL go to the owner with the draft. For an internal message the reader SHALL run only on
request. A message that states scope or price is an offer and takes the profile of
`proposal-writing`; for sales emails and follow-ups the attended and scheduled rules of
`sales-method-ownership` apply (generic-task-test-profiles DEC-1, DEC-3, DEC-5; economy-rules
DEC-10).

#### Scenario: A recommendation for a client
- **WHEN** the user asks for a recommendation email to a client's head of data
- **THEN** the skill states the criteria after the diagnosis, drafts at once, and a busy-recipient reader reports against them before the message goes to the owner with the criteria

#### Scenario: A proposal email
- **WHEN** the user asks for an email that states the price and the scope of an engagement
- **THEN** the offer profile of `proposal-writing` applies, with its sceptical-buyer reader, and no second reader runs

#### Scenario: An internal status note
- **WHEN** the user asks for a status note to the team
- **THEN** the skill states the criteria in one or two lines, drafts without waiting, and starts no reader

#### Scenario: An internal note the owner wants read
- **WHEN** the user asks for an internal decision request and says "have it read"
- **THEN** the busy-recipient reader runs and reports against the stated criteria
