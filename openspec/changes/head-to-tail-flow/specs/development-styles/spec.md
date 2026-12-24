## ADDED Requirements

### Requirement: A promotion carries the story into engineered realisation
After a promotion, the engineered phases SHALL start from what discovery recorded, and SHALL NOT ask
the person again for what they have already told. Each approved need, use case and screen SHALL be
named in the EPIC that builds it, or listed as left out.

#### Scenario: Shaping after a promotion
- **WHEN** a promoted project is shaped and the person has named a need in discovery
- **THEN** the need is taken from the record and the person is not asked to tell it again

### Requirement: Architecture records are current after each delivered change
In a repository that keeps architecture records, each delivered change SHALL leave them claiming
nothing that is not built and missing nothing built that they cover.

#### Scenario: A delivered change
- **WHEN** a change that adds or removes something the records cover is delivered
- **THEN** the records say so once it is delivered
