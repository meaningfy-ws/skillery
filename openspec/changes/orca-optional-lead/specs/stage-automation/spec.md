<!-- Provisional, written at shaping: the PLAN completes the deltas. -->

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
- **THEN** one headless session of the harness the user configured starts with the roadmap lead's prompt

## ADDED Requirements

### Requirement: The plain trigger names no harness
The cron line SHALL take the harness's headless command as a setting with no default, and SHALL name
no harness of its own (`orca-optional-lead` DEC-9).

#### Scenario: A harness command is given
- **WHEN** the cron line is rendered with `my-harness --run` as the headless command
- **THEN** the line runs `my-harness --run` when the precheck exits 0, and no other harness name or harness folder is in the line, its precheck or the prompt
