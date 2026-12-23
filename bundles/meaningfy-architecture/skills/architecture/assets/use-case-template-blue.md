<!-- Append to the White use case's file. A Blue use case states only the realisation deltas: it
restates nothing of its White one. Its row's `refines` names that White one. Add its context to the
file's Purpose, under the same labels.
Leave this comment out; no Markdown links, tables or HTML comments; cite identifiers. -->

### Requirement: UC-B1.1 <the concrete interaction that realises it>
The system SHALL <realisation delta> and SHALL <boundary or correlation rule>.
**Level:** Blue · **Primary actor:** <as the White one> · **Scope:** <realising surface> · **Supporting actors:** <component, and its one-line role>

#### Scenario: UC-B1.1.MS Main success
- **WHEN** 1. <the concrete trigger on this surface>
- **AND** 2. <which component does what, across which boundary>
- **THEN** <what this path adds to the White guarantee>

#### Scenario: UC-B1.1.E1a <failure specific to this path>
- **WHEN** at step 1 <condition>
- **THEN** <the error it returns and what still holds>
