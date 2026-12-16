## ADDED Requirements

### Requirement: A merged stage starts the next session from the repository

A scheduled local automation SHALL start a fresh lead session only when its precheck finds, on the
base branch, a change whose `handover.md` `## Next` names a task still open in that change's
`tasks.md`. No session SHALL stay alive only to wait for a merge (`design.md#d-5`, `#d-7`; DEC-5,
DEC-6).

#### Scenario: A stage merges with a next stage named

- **WHEN** the PR of stage 1 merges and the merged `handover.md` names task 2.1, open in `tasks.md`
- **THEN** the next tick starts one lead, which delivers stage 2 from the note

#### Scenario: The last stage merges

- **WHEN** the merged note names no open task, or the change is archived
- **THEN** no session is started

### Requirement: Each named task starts one session

Every lead session, started by the automation or by hand from the hand-over Prompt, SHALL first
claim the change and the named task; a claimed task SHALL NOT start a session again until it is
released (`design.md#d-5`; INV-1).

#### Scenario: The same task on the following tick

- **WHEN** task 2.1 is claimed and the next tick finds the same note
- **THEN** no session is started

#### Scenario: A manual start after the automatic one

- **WHEN** the developer starts a session from the Prompt while the automatic lead holds the claim
- **THEN** the manual session's claim prints nothing and it ends

### Requirement: No stage starts on a red base or from an unmerged note

The precheck SHALL start nothing when a check on the base branch's head commit concluded `failure`
or `timed_out`, or when the note naming the task exists only on a feature branch (DEC-7, INV-2).

#### Scenario: A red base head

- **WHEN** the merged note names an open task and the base head's CI run failed
- **THEN** no session is started and the run is recorded as skipped

#### Scenario: A note not yet merged

- **WHEN** the stage branch holds a note naming task 2.1 and the base branch does not
- **THEN** no session is started

### Requirement: A stalled EPIC restarts only when nothing is writing

The precheck SHALL start a lead for a `delivering` EPIC whose note names an open task only when it
is not live: no open PR names it, its `feature/<id>` worktree is clean and idle for the stale
period, and no Orca terminal is in it. A stale claim SHALL be reclaimed; a started session SHALL
reuse that worktree (`design.md#d-5`, `#d-9`; DEC-15; INV-1, INV-5).

#### Scenario: A crashed session

- **WHEN** the claim on task 2.1 is older than the stale period, no PR names the change and its worktree is clean and idle
- **THEN** the next tick reclaims the claim and starts one lead in that worktree

#### Scenario: Uncommitted work in the worktree

- **WHEN** the change's worktree holds a modified file and the claim is stale
- **THEN** no session is started

#### Scenario: A deferred EPIC

- **WHEN** the roadmap marks the EPIC deferred or waiting
- **THEN** no session is started whatever its note says

### Requirement: The sweep stays within a daily and a concurrent cap

The precheck SHALL start nothing when the claims dated today reach the owner's `Max per day`, or
when the fresh claims reach the concurrent cap (`design.md#d-5`; DEC-16; INV-5).

#### Scenario: The daily cap is reached

- **WHEN** today's claims equal `Max per day` and another EPIC is stalled
- **THEN** no session is started until the next day

#### Scenario: Two leads are live

- **WHEN** two fresh claims exist and a third EPIC is stalled
- **THEN** no session is started

### Requirement: The live bot rule is retired before the automation is installed

The `skillery-lead` rule on `github.pr_merged` SHALL be disabled before the local automation is
installed, because only the automation claims a task (`design.md#d-8`; DEC-14).

#### Scenario: Installing the automation

- **WHEN** the developer follows the install steps of `docs/environment/orca.md`
- **THEN** the first step disables the bot rule and the second renders the automation

### Requirement: A worker plays a catalogue agent from its spec

A worker started by the lead SHALL receive a spec made of one header line, the body of the named
agent's file without its frontmatter, and the task's brief, and SHALL run at that agent's model; a
missing agent file or model SHALL stop the start (`design.md#d-3`; DEC-9, INV-3).

#### Scenario: A builder worker

- **WHEN** the lead starts the builder of task 2.1 under Orca
- **THEN** the worker's spec holds the implementer's body and the brief of task 2.1, and it runs at the implementer's model

#### Scenario: A missing agent file

- **WHEN** the agent file named for a worker does not exist
- **THEN** no spec is written and no worker is started

### Requirement: The binding stays on the developer's machine

The automation SHALL be a project automation of the local Orca with a schedule and a precheck; it
SHALL NOT be a bot, an event rule, a paired server or a channel that sends its results out of the
machine (X-9; `design.md#d-7`, INV-4).

#### Scenario: The rendered automation

- **WHEN** the developer renders the automation for a repository
- **THEN** the command names a provider, a schedule, a precheck and the repository path, and names no bot, event, results target or server
