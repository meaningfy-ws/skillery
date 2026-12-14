## ADDED Requirements

### Requirement: Every economy rule and requirement has one owner and an id

Each token-economy rule and requirement SHALL be stated once, under a stable id, in the catalogue
artefact that owns it (the meta principle, R1, R2, the four skill types, and each SK, BU, CO, SY, C
and LI requirement);
a doc that explains them SHALL point to that owner and SHALL NOT restate the rule.

#### Scenario: A check cites a requirement

- **WHEN** a lint check, a quality check or an EPIC enforces a token-economy requirement
- **THEN** it cites the requirement's id, and the id resolves to exactly one entry in the owning file

#### Scenario: The handbook doc restates a rule

- **WHEN** `docs/development/token-economy.md` gives the text of R1 instead of pointing to `guardrails`
- **THEN** review rejects it under the single-source rule of `AGENTS.md`
