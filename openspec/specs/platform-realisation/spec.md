# platform-realisation Specification

## Purpose

The change cycle on Appsmith, NocoDB and n8n for a `low-code` repository: git holds files that recreate the platforms' structure, secrets and live business data stay out, and a live target changes only on the person's yes.

## Requirements

### Requirement: One skill owns the platform phases
The skill `platform-realisation` SHALL own platform setup, build, operation and the workflow prototype
on Appsmith, NocoDB and n8n, and SHALL offer only those ways of changing a platform that its
references record as proven by a reload.

#### Scenario: A low-code repository reaches platform setup
- **WHEN** a `low-code` repository has finished its story, use cases and model
- **THEN** the agent sets up `platform/` against the named instances and does not stop for a missing owner

### Requirement: Git holds the latest platform state
After a capture or a load that succeeds, the repository's platform folders SHALL equal a fresh
normalised export of that target; a load SHALL NOT run while the target holds a change that was not
captured; live business data SHALL NOT be written to the repository.

#### Scenario: A hand edit before a change
- **GIVEN** a page edited by hand on the platform since the last capture
- **WHEN** the agent loads a change
- **THEN** the load is refused until the hand edit is captured and committed

#### Scenario: Recreation
- **GIVEN** empty instances and the connections' secrets
- **WHEN** the repository is loaded into them
- **THEN** the application works, and everything it lacks is named in `platform/limits.md`

### Requirement: No secret enters the repository
A capture SHALL write nothing when a literal secret is found by its name rules or by `gitleaks`, or
when `gitleaks` is absent, and SHALL NOT print the value.

#### Scenario: A token written into a workflow
- **WHEN** a workflow holds a literal value under an authorization header
- **THEN** the capture fails, names the workflow and the rule, and changes no file

### Requirement: A live target is changed only on the person's yes
A target with no declared kind SHALL be `live`. A load into a live target SHALL need the person's yes
for that load, SHALL NOT write or delete a record, and SHALL NOT remove structure without a
confirmation that names it.

#### Scenario: A field would be removed
- **WHEN** a load would remove a field of a live target and it is not named in the confirmation
- **THEN** nothing is removed and the field is named
