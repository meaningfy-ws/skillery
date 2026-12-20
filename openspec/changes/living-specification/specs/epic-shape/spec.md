## ADDED Requirements

### Requirement: Seed intake runs the fit test
`epic-planning`'s seed intake SHALL run the fit test of `living-specification` on each new
requirement before elicitation and SHALL record its `fit:` line in `inputs/qa.md`; the test's
questions SHALL be cited, not restated (living-specification DEC-4).

#### Scenario: A seed with a new requirement
- **WHEN** a planner takes in a seed that adds an optional field
- **THEN** its `inputs/qa.md` holds a `fit:` line naming question 3 and the identifiers it consulted before the first question round
