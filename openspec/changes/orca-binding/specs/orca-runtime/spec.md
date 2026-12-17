## ADDED Requirements

### Requirement: A stall sweep starts the stage an event missed

The system SHALL run a scheduled sweep (a bot automation, or a project automation where spike S-9
refutes the bot kind) that starts a fresh lead only for an eligible change that is not live and whose `handover.md`
`## Next`, read through `check-handover.py`, names a task still open in `tasks.md` on the base
branch. A change is eligible when its roadmap row, column 5, starts with `delivering`. The sweep is
a catch-up, not a second path for a normal merge, and it starts no stage 1. No session SHALL stay
alive only to wait for a merge (`design.md#d-5`, `#d-7`; DEC-18, DEC-19, DEC-21).

#### Scenario: A merge missed while Orca was closed

- **WHEN** stage 1 of `demo` merged while Orca was closed, the base holds its note naming task 2.1 open in `tasks.md`, the base head is green, no PR names the change and its worktree is clean and idle for the stale period (`design.md` Example 1)
- **THEN** the next tick starts one lead, which claims task 2.1 and delivers stage 2 from the note

#### Scenario: The last stage merges

- **WHEN** the merged note names no open task, or the change is archived
- **THEN** no session is started

### Requirement: Each named task starts one session

Every starter SHALL first claim the change and the named task, whether it is the bot's event session,
the sweep's session or a manual start from the hand-over Prompt; a claimed task SHALL NOT start a
session again until it is released (`design.md#d-5`; DEC-20; INV-1).

#### Scenario: The same task on the following tick

- **WHEN** task 2.1 is claimed and the next tick finds the same note
- **THEN** no session is started

#### Scenario: A manual start after the automatic one

- **WHEN** the developer starts a session from the Prompt while an automatic lead holds the claim
- **THEN** the manual session's claim prints nothing and it ends

#### Scenario: A bot-started stage is not swept

- **WHEN** the bot's `github.pr_merged` rule started the stage at 10:01 and claimed it, and the sweep runs at 11:00 (`design.md` Example 3)
- **THEN** the sweep finds the claim and the fresh note commit, treats the change as live, and starts nothing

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

The precheck SHALL start a lead for an eligible EPIC (roadmap row column 5 starts with `delivering`)
whose note names an open task only when it is not live: no open PR names it, its `feature/<id>`
worktree is clean and idle for the stale period, and no Orca terminal is in it. A stale claim SHALL
be reclaimed; a started session SHALL reuse that worktree (`design.md#d-5`, `#d-9`; DEC-15, DEC-19;
INV-1, INV-5).

#### Scenario: A crashed session

- **WHEN** the claim on task 2.1 is older than the stale period, no PR names the change and its worktree is clean and idle
- **THEN** the next tick reclaims the claim and starts one lead in that worktree

#### Scenario: Uncommitted work in the worktree

- **WHEN** the change's worktree holds a modified file and the claim is stale
- **THEN** no session is started

#### Scenario: A deferred EPIC

- **WHEN** the roadmap row of the EPIC does not start with `delivering`, for example it is deferred or waiting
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

### Requirement: The rendered sweep command is schedule-driven and stays local

The rendered sweep command SHALL carry a schedule and a precheck and SHALL NOT carry an event
(`--on`), a PR results target (`--results-to thread`), a pairing code or a remote environment; the
bot kind SHALL report to the bot's chat (X-9; `design.md#d-7`; DEC-18, DEC-19; INV-4).

#### Scenario: The rendered bot sweep

- **WHEN** the developer renders the sweep for the bot kind
- **THEN** the command names a trigger schedule, a precheck and the repository path, reports to the bot's chat, and names no `--on`, `--results-to thread`, pairing code or environment

#### Scenario: The rendered project sweep

- **WHEN** the developer renders the sweep for the project kind after S-9 is refuted
- **THEN** the command names a provider, a schedule, a precheck and the repository path, and names no event, results target, pairing code or environment
