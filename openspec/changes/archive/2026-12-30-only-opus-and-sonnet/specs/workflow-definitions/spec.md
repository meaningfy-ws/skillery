## MODIFIED Requirements

### Requirement: Every workflow phase states its iteration contract
Every phase of a default workflow file SHALL state `loads`, `proponent`, `opponent` and
`next`, and no `model`: it is the one of the `proponent` role; its goal and done condition SHALL be its
`criteria.succeeds`. A `next` trigger SHALL be one
of `continue`, `developer`, `merge`, `ci`, `schedule`, `webhook` or `none` (DEC-3 to DEC-8, DEC-13).

#### Scenario: A phase without an opponent
- **WHEN** the lint runs on a default workflow file in which one phase names no opponent
- **THEN** the lint reports the file, the phase and `SK-5`, as a note while the check is advisory
  and as a failure once it is blocking
