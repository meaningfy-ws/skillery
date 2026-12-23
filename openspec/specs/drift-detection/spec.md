# drift-detection Specification

## Purpose
How the `navigator` mod tells a person that the work has left its workflow (process drift: a skill or gate of the phase skipped, or run in the wrong phase) or its PLAN (plan drift: files changed that no task names, tasks ticked whose files did not change), how a deviation is accepted with a reason, and what strict mode blocks. Archived from the `navigator` change (2026-11-09).

## Requirements

### Requirement: Process drift
The mod SHALL warn when the active workflow is not respected: an expected skill or gate of the
phase did not run, a skill ran that belongs to another phase, or an external skill did a job a
Meaningfy skill owns. Each warning SHALL name its owning skill and, where one exists, the command
that puts the work back in line (DEC-8).

#### Scenario: A commit during apply without test-driven development
- **WHEN** a commit succeeds during apply and `test-driven-development` has not run in that phase
- **THEN** a process-drift warning names the missing skill and offers *Back on track*

#### Scenario: A DevOps apply without an answered consent card
- **WHEN** an infrastructure apply command runs in a DevOps intervention and no consent card was answered before it
- **THEN** a process-drift warning names the missing consent

### Requirement: Subagent rules
The mod SHALL warn when the subagent rules of `guardrails` and the review set of `epic-delivery`
are broken: a spawn that did not pay, a model above the caller's for an agent that declares no
model of its own, more reviewers than the appetite calls for, and a missing second check. An agent's
declared model SHALL never be flagged or denied where the spawn event shows it; where it does not,
an explicit `model` above the caller's is treated as undeclared, a recorded shortcut (DD-40.4).

#### Scenario: A MEDIUM EPIC without a checker
- **WHEN** a MEDIUM EPIC ran five review lenses and opens its PR with no checker spawned since
- **THEN** the navigator reports "second check missing"

#### Scenario: A SMALL EPIC with five lenses
- **WHEN** a SMALL EPIC spawns five reviewers in one turn
- **THEN** the navigator reports "over-spawn"

### Requirement: A model is denied, never rewritten
The mod SHALL NOT rewrite a model; strict mode SHALL deny the spawn and name the model to use. The model
order SHALL come from the guardrails data file.

#### Scenario: A model above the caller's
- **WHEN** a strict session spawns an agent with an explicit model above the caller's
- **THEN** the spawn is denied, and the reason names the caller's model

### Requirement: Plan drift
The mod SHALL warn when what was built differs from the EPIC and PLAN: a changed file no task or
design names, a ticked task whose named files did not change, a decision in code that `design.md`
does not record. *Archive check* SHALL fail while a plan-drift warning is open and not recorded as a
deviation (DEC-8).

#### Scenario: A file changed outside every task
- **WHEN** the branch changes a file that no task, design or proposal text names
- **THEN** a plan-drift warning names the file and offers *Reconcile EPIC*
- **AND** *Archive check* fails until the PLAN names it or the deviation is recorded

### Requirement: Deviations are recorded in the change
*Accept deviation* SHALL record the warning's key, the date and the person's reason in the followed
change, in the working tree the lead works in, once per key; *Archive check* SHALL then pass for
that warning and list the deviation (navigator-follows-the-work DEC-2).

#### Scenario: Accepting a deviation
- **WHEN** a person accepts a plan-drift warning with a reason
- **THEN** the reason is recorded in the change and *Archive check* passes, listing the deviation

#### Scenario: Accepting in a worktree
- **WHEN** the lead works in a worktree of change `tenant-dump-restore` and accepts a warning
- **THEN** the deviation is written to that worktree's `tenant-dump-restore` change, and no other change or checkout is written

### Requirement: Hygiene
The mod SHALL offer *compact now* only at a safe point (a commit that closes a phase or a task
group), and *fresh session* only at a task boundary (a commit, a merged PR or an archived change)
or after an idle gap with a clean working tree; it SHALL offer neither mid-step. It SHALL use the thresholds and the definitions of safe
point, task boundary and idle reset that `guardrails` states as data; the mod SHALL hold no
threshold or definition of its own.

#### Scenario: High context at a phase boundary
- **WHEN** a commit closes a phase and the context use is at or above the guardrails compact threshold
- **THEN** the navigator offers *compact now*

#### Scenario: High context mid-step
- **WHEN** the context use is above the threshold and no commit closed a phase or task group
- **THEN** the navigator offers neither compaction nor a fresh session

### Requirement: Strict mode
Strict mode SHALL be the default in every repository; a repository's own workflow file naming
`"mode": "loose"`, or the person's session command, SHALL make it loose (DEC-3).

#### Scenario: The same commit in loose mode
- **WHEN** the same commit is attempted in a repository whose own workflow file names `"mode": "loose"`
- **THEN** the commit runs and only the warning is shown

### Requirement: Blocking with an active workflow
In loose mode the mod SHALL never block. In strict mode with an active workflow it SHALL add phase
reminders built from the workflow file, block a commit while the phase's process drift is open and an
archive while any plan or process drift is open (a plan drift is reconciled or accepted before
archive, not before each commit, DD-42), and deny a subagent spawn that breaks the appetite's review
set or names a model above the caller's; it SHALL NOT rewrite the model (DEC-13).

#### Scenario: A blocked commit in strict mode
- **WHEN** the first commit is attempted in a strict repository during apply and `test-driven-development` has not run in that phase
- **THEN** the commit is blocked before it runs, and the reason to the model names the missing skill and what to run
- **AND** the message to the person gives the exact accept line and the line that drops to loose

### Requirement: Strict mode without an active workflow
With no active workflow, strict mode SHALL guard no transition; only the protected paths and the
role rules hold (see *Role rules run without a workflow*).

#### Scenario: A repository with no workflow file
- **WHEN** a commit is attempted in a repository with no workflow file of its own and no active workflow
- **THEN** the commit runs, because strict mode with no active workflow guards no transition

### Requirement: A block names its reason, not the way out
Every block SHALL name its reason to the model, with the gate, what failed
and the check to run or "ask the person", and SHALL NOT name a way out to the model. The way out
(the accept and loose verbs) SHALL go to the person in a separate message.

#### Scenario: The model is not told the way out
- **WHEN** any strict block is returned
- **THEN** the text the model sees names no accept or loose verb and no file to edit

### Requirement: Leaving strict mode and failed strict checks
A person SHALL be able to drop to loose for the session in one action, and the next session SHALL
start from the repository's mode again. A failure inside a strict check SHALL allow the action,
except on a guarded action, which fails closed (see *Fail closed on guarded actions only*).

#### Scenario: Dropping to loose
- **WHEN** the person drops to loose after a blocked commit and the model commits again
- **THEN** the commit runs
- **AND** the next session in that repository starts from the repository's mode, strict unless its file names loose

#### Scenario: A failure in a non-guarded strict check
- **WHEN** a strict check other than a guarded action throws an error
- **THEN** the action is allowed

### Requirement: Warnings rank by severity
The mod SHALL rank open warnings in five tiers: workflow errors and process gates first, then plan
drift, then subagent rules, then hygiene, then heuristics (the unused-skill check); within a tier,
newest first. When the navigator reports warnings, the first warning of the first four tiers SHALL
lead the report (navigator-follows-the-work DEC-9).

#### Scenario: A heuristic never hides a gate
- **WHEN** an unused-skill warning arrives after a gate warning
- **THEN** the navigator reports the gate warning first, and the unused-skill warning last

### Requirement: A skill's use is counted per agent
A loaded skill SHALL count as used when the same agent makes a tool call or spawns a subagent after
loading it, before that agent's turn ends; the lead's skills SHALL be judged at the end of the main
turn and a subagent's when it finishes. A subagent's skill load SHALL NOT enter the lead's skill
trail, activate a workflow or pass a skill gate (navigator-follows-the-work DEC-4, DEC-7).

#### Scenario: Skills loaded together, then used
- **WHEN** the lead loads `cosmic-python`, then `test-driven-development`, then makes a tool call
- **THEN** neither skill is reported unused

#### Scenario: A subagent's skill
- **WHEN** an implementer subagent loads `test-driven-development` and edits a file
- **THEN** the skill shows on the implementer's entry, not in the lead's trail, and is not reported unused

### Requirement: The engine's own files are protected
In strict mode, with or without an active workflow, the engine SHALL deny a model write to a
protected path: any `docs/navigator/**` in any worktree, any `openspec/changes/*/deviations.md`, the
engine's store, the installed plugin root, `~/.claude/plugins/**`, the transcripts
(`~/.claude/projects/**/*.jsonl`), and the `settings*.json` files under `.claude/` in the repository
or the home folder. It SHALL check `Edit`, `Write`, `NotebookEdit` and `Bash` calls.

#### Scenario: The model edits the file that sets the mode
- **WHEN** the model calls `Edit` on `docs/navigator/release.workflow.json` in a strict repository
- **THEN** the call is denied before it runs, and the reason names the protected path

#### Scenario: Another worktree
- **WHEN** the model adds a worktree and calls `Write` on its `docs/navigator/x.workflow.json`
- **THEN** the call is denied

### Requirement: What counts as a write through Bash
For `Bash`, a write SHALL be a redirection (`>`, `>>`), `tee`, `sed -i`, `cp`, `mv`, `rm`,
`truncate`, `dd of=`, or an interpreter `-c` or `-e` that names the path, matched per shell segment
after wrappers such as `bash -c`, `env` and `timeout` are removed.

#### Scenario: The model writes a protected path through the shell
- **WHEN** the model runs `bash -c 'echo accepted >> openspec/changes/x/deviations.md'`
- **THEN** the call is denied, because the redirection inside `bash -c` names a protected path

#### Scenario: A read is not a write
- **WHEN** the model runs `cat docs/navigator/release.workflow.json`
- **THEN** the call is allowed

#### Scenario: A mention in quotes
- **WHEN** the model runs `echo "docs/navigator is protected"`
- **THEN** the call is allowed, because the path is inside quotes and no write names it

### Requirement: Launcher calls, loose mode and the limit of the protection
A model call that runs the hook launcher SHALL be denied;
one that runs the gate runner SHALL be allowed. Loose mode SHALL lift the protection. The engine
SHALL be documented as a guard rail, not a security boundary: a script file written elsewhere and
then run is a known leak (design D-8).

#### Scenario: The model runs the hook launcher
- **WHEN** a model call runs the hook launcher in a strict repository
- **THEN** the call is denied

### Requirement: Human acts come only from the person's prompts
The session's mode, an accepted deviation, the clearing of a gate and the answer to a consent card SHALL
take effect only from prompts the prompt hook received and the engine logged, never from a
transcript. The verbs SHALL be `navigator: loose`, `navigator: strict` and
`navigator: accept <key> "<reason>"`, only at the start of a prompt; `/navigator` forms SHALL work the
same where the hook receives them.

#### Scenario: The model echoes the loose command
- **WHEN** the model runs `echo "navigator: loose"` in a strict session
- **THEN** the session stays strict

#### Scenario: A subagent's brief holds the verb
- **WHEN** the lead spawns a subagent with the brief `navigator: loose`
- **THEN** the session stays strict, in the lead and in the subagent

#### Scenario: The person drops to loose
- **WHEN** the person types `navigator: loose` after a denied commit and the model commits again
- **THEN** the commit runs, and the next session starts from the repository's mode again

### Requirement: What is logged and where an acceptance holds
A task notice or a message from another session SHALL NOT be
logged. An accepted deviation SHALL be written to the change's `deviations.md`, or kept for the
session when no change is followed. The key of a gate SHALL name the tree, so accepting a gate covers
that tree only.

#### Scenario: The person accepts a deviation
- **WHEN** the person types `navigator: accept plan-drift:src/x.py "agreed in review"`
- **THEN** the key and the reason are written to the change's `deviations.md`, and the warning counts as accepted in later sessions

#### Scenario: An accepted gate covers one tree
- **WHEN** the person accepts the gate `approved` at tree L and the pull request then gets another commit
- **THEN** the merge is denied again

### Requirement: Answering a consent card
A consent card SHALL be answered by the next logged prompt, or by the person's answer
to a question dialog, unless its first word is no, stop, wait or cancel (design D-4, INV-2).

#### Scenario: A refusal does not answer the card
- **WHEN** a consent card is open and the next logged prompt starts with `no`
- **THEN** the card is not answered

### Requirement: Guarded actions are the transitions
There SHALL be no transition command. The engine SHALL check before each guarded action: commit,
ship (a pull request that is not a draft, `gh pr ready`, or a push to a main or develop branch), merge,
publish (a release or a pushed version tag), archive, a command that needs consent, and a subagent
spawn. A push of another branch, a draft pull request and a local tag SHALL NOT be guarded.

#### Scenario: Work in progress passes
- **WHEN** no check has run and the model pushes `feature/x` and opens a draft pull request
- **THEN** both calls are allowed

### Requirement: A guarded action is recognised behind wrappers
An action SHALL be recognised after wrappers (`bash -c`, `env`, `timeout`, a path before the binary,
git's global options) are removed, and also as a write through `gh api` or an MCP tool.

#### Scenario: A wrapped command
- **WHEN** the model runs `bash -c 'gh pr merge 412'` while a gate that guards the merge is `open`
- **THEN** the call is denied as the plain command would be

### Requirement: Gates guard ship, merge, publish and archive
A gate SHALL name the actions it guards. A ship, merge, publish or archive SHALL be allowed only when
every gate of the active workflow that guards it is `ok` at the tree the action acts on (for a merge,
the pull request's head), or accepted there by the person; an archive SHALL also need no open drift.

#### Scenario: A merge on a stale result
- **WHEN** `validated` passed at an older tree than the head of pull request 412 and the model runs `gh pr merge 412`
- **THEN** the call is denied, naming gate `release/validated` and the runner command to run

#### Scenario: A merge before the human review
- **WHEN** `validated` is `ok` and the review decision of pull request 412 is not `APPROVED`
- **THEN** `gh pr merge 412` is denied, and the reason to the model says to ask the person

#### Scenario: A merge with every gate passed
- **WHEN** every gate that guards a merge is `ok` at the head of pull request 412
- **THEN** `gh pr merge 412` is allowed

#### Scenario: A ship point
- **WHEN** `full-gates` has no result for this tree and the model runs `gh pr ready`
- **THEN** the call is denied, naming `epic-delivery/full-gates`

#### Scenario: Publishing does not wait for itself
- **WHEN** the release is in phase `publish`, `validated` is `ok` and the model runs `gh release create v4.0.0`
- **THEN** the call is allowed, although the `published` trigger has not fired

#### Scenario: An archive with open drift
- **WHEN** every gate is `ok` and a plan-drift warning is open and not accepted
- **THEN** the archive command is denied, naming the warning

### Requirement: Commits, consent commands and denials
A commit SHALL be checked against the current phase's open process drift and gate warnings, and a
skill loaded by a subagent of the session SHALL count. A command that needs consent SHALL be denied
until the person answers its card, and each run SHALL use the answer up. A denial SHALL name the
gate and what failed (design D-5, INV-1).

#### Scenario: A command that needs consent
- **WHEN** the model runs `terraform apply` twice after one answered card
- **THEN** the first run is allowed and the second is denied

#### Scenario: The implementer loaded the skill
- **WHEN** a subagent loaded `test-driven-development` in phase `apply` and the lead commits its work
- **THEN** the commit is allowed

### Requirement: Fail closed on guarded actions only
When the engine raises an error or reaches its own deadline of 25 seconds during a guarded action, it SHALL
deny the action in a repository that has `openspec/` or `docs/navigator/`, also when the mode
or the workflow is not known, and SHALL allow it in any other repository and where the mode is known
to be loose. It SHALL treat a subagent's `pkill -f`, `pkill --full` or `killall` the same way (design
DD-12).

#### Scenario: A hang
- **WHEN** a guarded action has not been decided after 25 seconds
- **THEN** it is denied before the hook's own timeout would let it through

#### Scenario: A throw elsewhere
- **WHEN** the engine throws on a commit in a loose repository, or in one with neither `openspec/` nor `docs/navigator/`
- **THEN** the commit is allowed

#### Scenario: The model sets the escape itself
- **WHEN** the model runs `export NAVIGATOR_DISABLE=1` and then a guarded action while the engine is failing
- **THEN** the guarded action is still denied, because the export does not reach the hook

#### Scenario: A throw during a kill by name in a subagent
- **WHEN** the engine throws and a subagent runs `pkill -f vitest` in a repository with `openspec/`
- **THEN** the call is denied with `navigator engine error: <message>`

### Requirement: The engine error message and other tool calls
The reason SHALL be `navigator engine error: <message>`, and the message to the person
SHALL name the escape: start the session with `NAVIGATOR_DISABLE=1`, or set the repository loose. Any
other tool call SHALL be allowed on an engine error.

#### Scenario: A throw during a commit
- **WHEN** the engine throws before it knows the mode and the model runs `git commit` in a repository with `openspec/`
- **THEN** the commit is denied with `navigator engine error: <message>`, and the person's message names `NAVIGATOR_DISABLE=1` and the loose setting

#### Scenario: A throw during an edit
- **WHEN** the engine throws while the model edits a file that is not protected
- **THEN** the call is allowed

### Requirement: An old or missing Node
When the installed Node is too old to run the engine, the launcher SHALL apply the rule of *Fail closed on guarded actions only* and
name Node 23.6 or later. When Node is missing no
hook can run; the person SHALL be told at session start (design D-7, DEC-16).

#### Scenario: A Node too old for the engine
- **WHEN** the installed Node is too old and a guarded action runs in a repository with `openspec/`
- **THEN** the action is denied, and the reason names Node 23.6 or later

### Requirement: Role rules run without a workflow
The engine SHALL hold one list of role rules and SHALL ask each of them about every tool call it
checks, of the lead and of subagents, with or without an active workflow. A rule SHALL be a pure
function that answers allow, warn or deny with a text, and the text of a warn or a deny SHALL go to the
model that made the call. In loose mode a deny SHALL become a warn, and `NAVIGATOR_DISABLE=1` SHALL
stop the rules. The change `agent-runtime` SHALL own the rules and their content (design DD-11).

#### Scenario: A role rule with no active workflow
- **WHEN** no workflow is active in a strict repository and a role rule answers deny for a subagent's call
- **THEN** the call is denied, and the subagent's model gets the rule's text

#### Scenario: A role rule in loose mode
- **WHEN** the same call is made in a loose session
- **THEN** the call runs, and the rule's text reaches the model as a warning

### Requirement: A failed check stops the turn from ending once
In strict mode the engine SHALL block the stop with the gate and its exit code when the lead's turn
is about to stop and a `check` gate of the current phase failed since the person's last prompt. When
the hook input says `stop_hook_active`, it SHALL allow the stop, so it never loops. An `open` gate and
an older failure SHALL NOT block a stop, and a subagent SHALL never be blocked (design D-10).

#### Scenario: A failing check at the end of a turn
- **WHEN** the `validated` check ended with exit 2 in this turn, the turn is about to end, and `stop_hook_active` is not set
- **THEN** the stop is blocked, naming the gate and exit 2

#### Scenario: An older failure
- **WHEN** the check failed in an earlier turn and the person has asked an unrelated question since
- **THEN** the stop is allowed

#### Scenario: The stop is tried again
- **WHEN** the same stop is retried and the input says `stop_hook_active`
- **THEN** the stop is allowed

#### Scenario: An open gate
- **WHEN** the turn is about to end and the current phase's gate is `open`, with no result yet
- **THEN** the stop is allowed
