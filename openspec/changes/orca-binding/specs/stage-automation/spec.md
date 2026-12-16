## MODIFIED Requirements

### Requirement: Orca starts stage sessions and no hook does
A stage session SHALL be started only by the Orca bot's automations (`github.pr_merged` for the next
stage, `github.pr_opened` with `EPIC` in the title for planning) or, for a stage the event missed, by
the stall sweep of `orca-runtime` (orca-binding DEC-18, DEC-19). Every starter SHALL claim the named
task first, so a stage starts once (orca-binding DEC-20). The bot's hooks SHALL read GitHub with `gh`
only (`gh pr view`, `gh api` without a write method or field) and SHALL NOT start, resume or stop a
session or write to Orca (DEC-1, D-4, INV-3).

#### Scenario: A hook makes reads only
- **WHEN** the feed or the gate runs on any input
- **THEN** every external call it made is a `gh pr view` or a `gh api` read, and no `orca` or `claude` command ran

#### Scenario: A merge while Orca is closed
- **WHEN** a stage PR merged while Orca was closed, so the `github.pr_merged` event started nothing, and the change is not live after the stale period
- **THEN** the sweep starts the next stage once, after claiming the named task
