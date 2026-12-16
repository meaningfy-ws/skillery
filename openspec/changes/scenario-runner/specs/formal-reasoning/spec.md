## ADDED Requirements

### Requirement: A rule-set pass covers the rules as written
`formal-reasoning` SHALL say that `PASS` covers the rules and facts as written, not the translation from
the text or the data, and that the report names the rules and facts checked and who read the paraphrases.

#### Scenario: Reporting a passing policy
- **WHEN** every test of a policy's rule set passes
- **THEN** the report says which rules and facts were checked, and does not say that the policy itself is consistent
