## MODIFIED Requirements

### Requirement: The weekly review includes rule stewardship
The weekly review SHALL include one rules step, which asks the owner to type `/meaningfy-core:rule-steward` and goes on after it. The step covers the rule candidates waiting in
`00 Inbox/proposed/`, the usage flags, the lint findings and the failing golden examples. The owner's
decisions SHALL be applied in the same session. The general sweep of `00 Inbox/proposed/` SHALL leave `kind: rule` notes to this step.

#### Scenario: Weekly review with pending rule candidates
- **WHEN** the weekly review runs, two rule candidates wait in `00 Inbox/proposed/` and the owner types the command
- **THEN** the rules step presents them with the steward's report, and each is approved, edited, rejected or left for next week

#### Scenario: The owner skips the rules step
- **WHEN** the review asks for the command and the owner answers "not this week"
- **THEN** the review goes on, and the candidates stay where they are
