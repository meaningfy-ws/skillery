<!-- Provisional, written at shaping: the PLAN completes the deltas once the owner confirms the DECs. -->

## RENAMED Requirements

- FROM: `### Requirement: Orca starts stage sessions and no hook does`
- TO: `### Requirement: A trigger starts stage sessions and no hook does`

## MODIFIED Requirements

### Requirement: A trigger starts stage sessions and no hook does
An unattended stage session SHALL be started only by an installed trigger: the Orca bot's automations,
or a cron line where there is no Orca (`orca-optional-lead` DEC-1). Neither SHALL be required for the
other to work. The hooks SHALL read GitHub with `gh` only (`gh pr view`, `gh api` without a write
method or field) and SHALL NOT start, resume or stop a session or write to Orca (DEC-1, D-4, INV-3).

#### Scenario: A hook makes reads only
- **WHEN** the feed or the gate runs on any input
- **THEN** every external call it made is a `gh pr view` or a `gh api` read, and no `orca` or `claude` command ran

#### Scenario: The lead runs without Orca
- **WHEN** the cron line fires on a machine with no Orca and the precheck exits 0
- **THEN** one headless session starts with the roadmap lead's prompt
