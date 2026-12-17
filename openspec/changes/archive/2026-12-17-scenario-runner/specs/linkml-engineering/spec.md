## ADDED Requirements

### Requirement: A stable artefact is not a correct one
`linkml-engineering` SHALL say that a generated file equal to its golden file shows stability, not
meaning, and SHALL ask for one valid and one invalid instance per constraint as the second check.

#### Scenario: A golden file regenerated after a schema change
- **WHEN** a schema change alters a generated file and the golden file is regenerated to match
- **THEN** the agent validates one valid and one invalid instance of the changed constraint before it calls the output right
