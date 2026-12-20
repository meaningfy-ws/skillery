## MODIFIED Requirements

### Requirement: One lead talks to the developer
In an epic session the main session SHALL act as the lead: it alone SHALL talk to the developer,
write briefs, read each diff, commit, keep the spine and docs current and archive the change. A
member subagent SHALL NOT ask the developer, commit or file an issue; it SHALL report to the lead
(DEC-1, DEC-5). The lead SHALL ask in the question format of `live-conversation` (its DEC-2).

#### Scenario: A member needs a decision
- **WHEN** a builder meets an open decision during its task
- **THEN** it reports the question to the lead and does not ask the developer
- **AND** the lead asks the developer in the question format of `live-conversation`

#### Scenario: Several open questions
- **WHEN** the lead holds three open questions, none depending on another's answer
- **THEN** it asks them in one round
