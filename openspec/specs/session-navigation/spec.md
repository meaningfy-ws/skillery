# session-navigation Specification

## Purpose
What the `navigator` mod shows over a Claude Code session: the status line and the band (who runs what, the stage and phase, appetite against actual, warnings), the actions that run the person's own commands, and the session-hygiene prompts. Archived from the `navigator` change (2026-11-09).

## Requirements

### Requirement: Actions are commands
Every action the navigator offers SHALL run a command a person could type, visible in the transcript as if
typed; the mod SHALL hold no decision logic beyond matching events to workflow phases (DEC-6). An
action whose command is not installed SHALL say so and run nothing.

#### Scenario: Reconcile EPIC
- **WHEN** a person presses *Reconcile EPIC*
- **THEN** the change-update command runs, then the clarity-gate command, each in the transcript as typed

#### Scenario: Report to skillery (cut line)
- **WHEN** the *Report to skillery* action is built and a person presses it on a warning
- **THEN** the skillery-feedback command runs with the warning's evidence, in the transcript as typed
- **AND** if the action is cut (EPIC *Cut line*), its absence does not fail this requirement

#### Scenario: A command that is not installed
- **WHEN** a person presses *Review* and the review skill is not installed
- **THEN** the navigator says the skill is not installed and nothing runs

### Requirement: Documented for two audiences
The change SHALL ship a user guide for the CLI and the desktop (install, what the progress report
shows, the two modes with strict as the default and the way out, every action, settings, disable
and uninstall, a worked example of a drift caught and fixed) and a developer guide (the Mod type,
the mod's structure and state contract, the workflow-file schema and repo files, adding a check or
an action, hand checks on both surfaces, bundling) (DEC-11).

#### Scenario: A cold reader installs navigator
- **WHEN** a fresh reader given only the user guide installs and disables navigator on the CLI
- **THEN** they succeed without other help

### Requirement: The navigator follows the worktree being worked
The `navigator` mod SHALL read every repository fact (open changes, branch, tasks, deviations, the
plan-drift diff, the clean-tree check) in the git working tree the lead works in: the session's
root at start, then the working tree of the lead's latest file write when that tree belongs to the
same repository, whether it lies inside or beside the main checkout. It SHALL NOT use the main
working tree of a worktree session.

#### Scenario: A session moves into a worktree
- **WHEN** a session started in the main checkout writes a file in a worktree of the same repository on branch `feature/tenant-dump-restore`, where that change has 4 of 8 tasks ticked
- **THEN** after the turn the progress report shows `tenant-dump-restore` with 4 of 8 tasks done, and names the worktree as the checkout read

#### Scenario: A sibling worktree
- **WHEN** the session writes into a worktree that lies beside the main checkout (`../repo-topic`) of the same repository
- **THEN** the navigator follows that worktree's branch and change

#### Scenario: A write elsewhere
- **WHEN** the lead writes a file outside any repository, or in another repository
- **THEN** the followed worktree and change do not change

### Requirement: Subagents and the followed change
A subagent's events SHALL use the subagent's own directory, and
a subagent's write SHALL NOT change what the lead follows. The followed change SHALL be the open
change the followed branch names, matched on whole name segments (the longest wins), else the
archived change it names; with neither, the mod SHALL follow no change and say so. It SHALL NOT
pick a change by modification time (navigator-follows-the-work DEC-2, DEC-3, #185).

#### Scenario: A branch that names no change
- **WHEN** the followed branch is `docs/shape-backlog` and the open changes are `aggregate-events` and `release-pipeline`
- **THEN** the navigator says there is no change for branch `docs/shape-backlog`, and no change's tasks, gates or warnings are reported

#### Scenario: A subagent in its own worktree
- **WHEN** a subagent spawned with its own worktree writes files there
- **THEN** its writes are matched against file gates relative to its worktree, and the lead's followed change does not change

### Requirement: A deferred change is not followed
An open change whose `proposal.md` opens with the deferral note of `epic-portfolio-review` SHALL NOT
be followed, nor another in its place, until the note is removed (#513).

#### Scenario: A deferred change
- **WHEN** the followed branch is `feature/tenant-dump-restore` and that change's `proposal.md` holds "DEFERRED 2026-12-16 by owner decision: ..." above its first section
- **THEN** the navigator follows no change, and a workflow that only the open change starts guards no commit, push or merge and raises no deviation; a workflow that is not about a change, or that a skill or command starts afterwards, has its own gates

### Requirement: The navigator warns of a worker without a mark
On Claude Code, the navigator SHALL warn, once per session and at the end of the turn, when the lead
has dispatched a worker (an `implementer` or `code-reviewer` it spawned itself) in a session that
has an open change and has shown no mark line. A mark counts when it stands as a whole line, outside
a code block, in a turn's last message, the only text the navigator receives (design D-22). The
warning SHALL NOT block the dispatch, also in strict mode.

#### Scenario: First worker without a mark
- **WHEN** the lead dispatches the first worker of a session with an open change and no mark line
- **THEN** the navigator shows a warning and the worker still starts

#### Scenario: First worker after a mark
- **WHEN** the lead writes a mark line and dispatches its first worker in the same turn
- **THEN** the navigator shows no warning

#### Scenario: A reader is not a worker
- **WHEN** the lead dispatches an `Explore` reader in a session with no mark line
- **THEN** the navigator shows no warning

#### Scenario: A second unmarked turn
- **WHEN** the lead dispatches a worker in a later turn, still with no mark line
- **THEN** the navigator shows no second warning

### Requirement: The navigator warns in tokens
The `navigator` mod SHALL read the session's context size from `usage.context.tokens` first and
SHALL fall back to the `*_percent` keys of `session-thresholds.json` only when the CLI reports no
token count. It SHALL offer a fresh session at `fresh_offer_min_tokens` (90 000), a compaction at
`compact_offer_tokens` (100 000) and warn at `context_warn_tokens` (250 000), reading the three
keys from `skills/guardrails/assets/session-thresholds.json`.

#### Scenario: A session passes the compaction threshold
- **WHEN** `usage.context.tokens` reads 102 300 at the end of a turn, right after a commit
- **THEN** the navigator reports `102 300 tokens — compact at a safe point` with its Accept action, and the next turn runs whether or not the person accepts

#### Scenario: Below the compaction threshold
- **WHEN** `usage.context.tokens` reads 98 000 right after a commit, with no task boundary
- **THEN** the navigator offers no compaction

#### Scenario: The CLI reports no token count
- **WHEN** the event carries no `usage.context.tokens` and the context stands at 61 % of the window
- **THEN** the navigator uses `compact_offer_percent` and the warning reads `61 % (no token count from the CLI)`

#### Scenario: A large window
- **WHEN** a session on a 1 M window reads 260 000 tokens, 26 % of the window
- **THEN** the navigator warns at `context_warn_tokens` with `260 000 tokens`, although the percent keys alone would stay silent

### Requirement: Hygiene warnings show their number and block nothing
Every hygiene warning SHALL print
the number it used and its unit (tokens, or percent with the fallback said), and SHALL NOT block
any action, also in strict mode (D-1, DEC-4; lead-economy DEC-3).

#### Scenario: Strict mode
- **WHEN** strict mode is on and a session passes 250 000 tokens
- **THEN** the warning shows and no action, dispatch or edit is blocked

### Requirement: Enforcement runs as command hooks
The navigator SHALL do all enforcing in command hooks (`hooks.json` under `hooks`, beside `modules`)
over one core library, so it holds in the Claude Code CLI, the desktop app, Orca and subagents
(DEC-12). The hook adapter SHALL derive the state by replay (workflow-definitions, *State is derived,
never written by the model*) and act on `PreToolUse`, `PostToolUse`, `UserPromptSubmit`,
`SessionStart` and `Stop`.

#### Scenario: A denial in an Orca session
- **WHEN** an Orca session in a strict repository runs `git commit` while the phase's process drift is open
- **THEN** the `PreToolUse` command hook denies the commit, although the in-app module is not loaded

### Requirement: Subagent actions and the in-app module
A subagent's guarded action SHALL be checked against the session's state,
as the lead's is. The in-app module SHALL stay as an optional extra that tracks the session and
answers the `/navigator` commands; it SHALL NOT decide, so a session with both never denies or
reports twice.

#### Scenario: A subagent commits
- **WHEN** a subagent runs `gh pr merge` while a required gate is `open`
- **THEN** the hook denies it as it would the lead's call

#### Scenario: Both runtimes in one session
- **WHEN** the in-app module and the hooks both run in a session and a guarded action is refused
- **THEN** the person sees one denial and the module adds none

### Requirement: The core boundary and the hook time budget
The core files added by this change SHALL import no skillery-specific module, and a
test SHALL check it (DEC-6). Each hook SHALL declare a `timeout` of 30 seconds and decide within 25.
A call that is not a guarded action SHALL be decided within 300 milliseconds at the 95th percentile
(design D-1, D-7).

#### Scenario: The core stays free of skillery names
- **WHEN** a new core file imports `change.ts`, `plan-drift.ts`, `lean.ts` or `dispatch.ts`
- **THEN** the boundary test fails, naming the file

### Requirement: A progress report after important points
After a tool call that changes the phase, the state of a gate or the stage, the navigator SHALL
return one JSON line as additional context: the change, the phase, stage n of m, tasks done of
total, gates passed, failed and open, the most severe open warning with a count of the others, and
the next step; with it one instruction: show this progress as an inline card with
`orca-chat-visuals` when `ORCA_CHAT_SCRATCH_DIR` is set, else as one line.

#### Scenario: A phase change
- **WHEN** the navigator moves from `apply` to `accept`
- **THEN** the next hook response carries the progress line with the new phase and the instruction to show it

#### Scenario: A gate result
- **WHEN** a `check` gate goes from `open` to `fail`
- **THEN** the progress line shows the gate as failed

#### Scenario: Outside Orca
- **WHEN** `ORCA_CHAT_SCRATCH_DIR` is not set
- **THEN** the instruction asks for one text line, not a card

### Requirement: The progress report's stage, silence and advisory nature
The stage SHALL be the
first numbered section of `tasks.md` with an open task. It SHALL return nothing when the progress did not change. The engine SHALL produce the data
and the model SHALL render it; the report SHALL be advisory and SHALL NOT block any action
(DEC-2, RISK-4).

#### Scenario: A stage end
- **WHEN** the last task of a stage is ticked
- **THEN** the progress line shows the next stage and its number

#### Scenario: Nothing changed
- **WHEN** a hook call changes no phase, gate state or stage
- **THEN** no progress report is returned

### Requirement: The reminder comes from the hooks
At `SessionStart` (startup, resume and compact) and at `UserPromptSubmit`, the hook adapter SHALL
return the workflow's phase reminders, with the runner command of each `check` gate of the phase, as
additional context, so they reach the model in every runtime; the prompt composer of the in-app module SHALL be removed (design D-14).

#### Scenario: A resumed session
- **WHEN** a session resumes in a strict repository with an active workflow in phase `apply`
- **THEN** the session start hook returns the reminder for `apply`

#### Scenario: A new prompt
- **WHEN** the person sends a prompt in an Orca session
- **THEN** the prompt hook returns the current phase's reminder

### Requirement: The navigator offers a fresh session at a stage merge and a phase exit
The `navigator` mod SHALL read the events at which it offers a fresh session from the data key
`fresh_offer_at` of `skills/guardrails/assets/session-thresholds.json`. At those events (a stage
merge and a phase exit) the offer SHALL be `fresh`, with no token floor. This supersedes DD-44, under which a stage
merge was a compaction (DEC-2, D-3).

#### Scenario: A stage merges inside an open EPIC
- **WHEN** a stage's pull request merges while tasks of the EPIC remain unticked and the context stands at 40 000 tokens
- **THEN** the navigator offers a fresh session, not a compaction, and the offer does not wait for `fresh_offer_min_tokens`

#### Scenario: The events are data
- **WHEN** `fresh_offer_at` lists only `pr-merged`
- **THEN** a phase exit after a commit raises no fresh offer

### Requirement: When a boundary counts for the fresh offer
`pr-merged` SHALL count
only when a change is open with an unticked task, so that the last stage's merge and any other
merge keep today's rule; `phase-left` SHALL count only when the working tree is clean, that is,
after a commit. One offer SHALL be made per boundary.

#### Scenario: A non-stage merge
- **WHEN** a pull request merges and no change is open with an unticked task
- **THEN** the navigator offers nothing new, and today's rule applies

#### Scenario: A phase exit after a commit
- **WHEN** the session leaves a phase right after a commit, with a clean tree
- **THEN** the navigator offers a fresh session

#### Scenario: A phase exit with uncommitted work
- **WHEN** the session leaves a phase with uncommitted changes
- **THEN** the navigator offers nothing for that exit

#### Scenario: A merge then an archive in one turn
- **WHEN** one turn holds a stage merge and then a phase exit by archive
- **THEN** the navigator offers a fresh session once
