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
`lead-automation.py --form cron` SHALL print a start script and its cron line, and run neither. It SHALL
require the harness's headless command, the scripts folder and the path to save to, with no default,
and SHALL write no harness name or harness folder of its own (`orca-optional-lead` DEC-9, D-2, D-3).

#### Scenario: A harness command is given
- **WHEN** the cron form is printed with `my-harness --run` as the headless command
- **THEN** the script runs `my-harness --run` with the prompt as its last argument when the precheck exits 0, and names no other harness

#### Scenario: Nothing may start
- **WHEN** the script runs and the precheck exits 1 or 2
- **THEN** the harness command does not run and the script exits with the same code

#### Scenario: A setting is missing
- **WHEN** the cron form is asked for without the headless command, the scripts folder or the path to save to
- **THEN** it exits 2 with one stderr line naming the setting and prints no script

### Requirement: Both forms carry the same precheck and prompt
For the same arguments, the Orca form and the cron form SHALL carry the same precheck script, the same
limits and the same prompt; only the scripts folder may differ. With no form named, the renderer SHALL
print the Orca form (`orca-optional-lead` DEC-6, INV-2).

#### Scenario: A limit is changed
- **WHEN** both forms are printed with `--max-per-day 2`
- **THEN** both prechecks pass `--max-per-day 2` and both prompts are the same text
