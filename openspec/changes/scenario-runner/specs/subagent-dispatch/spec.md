## ADDED Requirements

### Requirement: The base report names what was substituted
The base report SHALL hold a `Substituted:` line: what was asked, what was delivered instead and why, or
"none". A delivery smaller than the task asked for counts as a substitution. The coordinator SHALL count
progress from the work itself, not from a status file (`evidence-scope` DEC-3).

#### Scenario: Another method, and a smaller delivery
- **WHEN** a brief asks for a named algorithm on four formats and the subagent delivers a simpler one on three, with all tests green
- **THEN** its report names both the other algorithm and the missing format on the `Substituted:` line

#### Scenario: Nothing was substituted
- **WHEN** the subagent delivered what was asked
- **THEN** the line reads `Substituted: none`
