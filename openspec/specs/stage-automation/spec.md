# stage-automation Specification

## Purpose

How a stage session is started and held to its hand-over: who starts it (a trigger: Orca's automation, or a plain cron start script that names no harness), what the coordinator is told at its start, what it must leave at its end (a valid hand-over), and the guard against a stale hand-over. Orca is one binding of that trigger; its two `skillery-lead` hooks do the telling and the gating, both using one hand-over check.

## Requirements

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

### Requirement: One definition of a valid hand-over
`skills/epic-delivery/scripts/check-handover.py` SHALL hold the only definition of a valid hand-over:
the five headings of the template in order, with an optional `Held until` after Open whose lines each read
`<change-id> archived` (#971); `Next` names a task id of `tasks.md`, or its first non-blank
line starts with `Accept`, or every task box under a numbered stage of `tasks.md` is ticked (#750); `Prompt` names `openspec/changes/<id>`; every `D-n` it cites exists in
`design.md`.

#### Scenario: A decision written as a heading
- **WHEN** the note cites `D-4` and `design.md` holds `### D-4 <title>`, the form of the design template (#1089)
- **THEN** the script prints nothing and exits 0

#### Scenario: A valid note passes
- **WHEN** the note has the five headings in order, `Next` names task 1.2 of `tasks.md`, `Prompt` names the change folder and its cited `D-1` exists in `design.md`
- **THEN** the script prints nothing and exits 0

#### Scenario: The last stage's note passes
- **WHEN** `Next` reads "Accept, docs and archive in this session" and names no task
- **THEN** the script prints nothing and exits 0

#### Scenario: A delivered change's note passes
- **WHEN** every build box of `tasks.md` is ticked and `Next` reads "The archive follows"
- **THEN** the script prints nothing and exits 0

#### Scenario: A broken note is named
- **WHEN** `Next` names task 9.9, absent from `tasks.md`
- **THEN** the script prints `Next names no existing task: ['9.9']` and exits 1

### Requirement: The test and both hooks share the hand-over check
`tests/test_handover.py` and both hooks SHALL use this script and define no rule of their
own (DEC-9, D-1, D-12, INV-2).

#### Scenario: A hook checks a note
- **WHEN** `tests/test_handover.py` or a hook checks a hand-over
- **THEN** it uses `check-handover.py` and defines no rule of its own

### Requirement: The hand-over check reads a pull request
Given `--pr <n> --repo <owner/name>`, the check SHALL read a stage pull request's head on GitHub (a merged
one: next requirement) and add the rule that the last commit that is not a merge changes only the note and
the roadmap page. A stage touches one change folder outside `archive/`, whose `tasks.md` exists at the
head, and adds neither `tasks.md` nor `design.md`. Of the others, only an archived note is checked. Exit
codes: 0 clean or not checked, 1 problems, 2 usage or read error (D-1, D-12).

#### Scenario: A note that is not the last commit
- **WHEN** `--pr` names a stage pull request whose head commit changes `skills/x/SKILL.md` after the note
- **THEN** the script names the last-commit problem and exits 1

#### Scenario: The base branch merged in after the note
- **WHEN** the head of an open or merged stage pull request is a merge of the base branch and the commit before it is a valid hand-over
- **THEN** the script prints nothing and exits 0

#### Scenario: A plan pull request is not a stage
- **WHEN** `--pr` names a pull request that adds `tasks.md` and `design.md` of a change
- **THEN** the script prints `not a stage PR: #<n>` and exits 0

#### Scenario: Two changes in one pull request
- **WHEN** `--pr` names a pull request touching two change folders outside `archive/`
- **THEN** the script prints `cannot read PR #<n>: ...` and exits 2

### Requirement: A merged pull request is judged on its base branch
The head of a merged pull request is frozen, so the check SHALL read the note, `tasks.md`, `design.md` and
the decisions log of a merged stage pull request on its base branch. A note that differs there from the
head's SHALL lift the last-commit rule (#1090).

#### Scenario: A note corrected after the merge
- **WHEN** `--pr` names a merged stage pull request whose note is invalid at the head and valid on the base branch
- **THEN** the script prints nothing and exits 0

#### Scenario: A change archived after the merge
- **WHEN** the change folder of the merged stage pull request is no longer open on the base branch
- **THEN** the script prints nothing and exits 0

### Requirement: The coordinator is told its stage's hand-over at its first prompt
The bot's `UserPromptSubmit` hook (`stage-feed.py`) SHALL act only on a prompt holding Orca's
`[Orca event: GitHub · pr merged` marker followed by a `Link:` to a pull request of the configured
repository. For a merged stage pull request it SHALL add the note's Prompt, Next, Open and any Held until sections, at
most 60 lines and 8000 characters with a line that says when it is cut, and, when the check finds problems, a line naming them and saying that no stage may
start (DEC-2 amended by D-2).

#### Scenario: A merged stage pull request
- **WHEN** the first prompt is the merge event of stage pull request #540 whose last commit is a valid `openspec/changes/demo/handover.md`
- **THEN** the session receives `Stage hand-over of openspec/changes/demo from PR #540:` and the note's Prompt, Next and Open sections

#### Scenario: An invalid hand-over
- **WHEN** the merged stage pull request's note cites `D-7`, absent from `design.md`
- **THEN** the session receives the three sections and a line naming `D-7` and saying that no stage may start

### Requirement: The feed adds nothing it cannot name
The feed SHALL add nothing to the session for any other prompt, for a pull request that is not a
merged stage pull request, or when a GitHub read fails; it SHALL always exit 0 (INV-5).

#### Scenario: Another automation's prompt
- **WHEN** the first prompt is a failed-check event
- **THEN** the hook prints nothing on stdout and exits 0

#### Scenario: GitHub cannot be read
- **WHEN** `gh` fails or times out
- **THEN** the hook adds nothing, prints one `stage-feed:` line on stderr and exits 0

### Requirement: The session that merges a stage is held once without a valid hand-over
The bot's `Stop` hook (`stop-gate.py`) SHALL arm only when the session's transcript holds a Bash call of
`merge-ready.sh` naming a pull request. When that pull request is a stage pull request and its check
finds problems, the first Stop of the session SHALL block with a reason naming every problem. An
unreadable transcript, a malformed pull request number or a failed GitHub read SHALL never block (DEC-3
amended by D-3, INV-1, INV-5).

#### Scenario: A code commit after the note
- **WHEN** the session ran `merge-ready.sh local-gates 541 a1b2c3d demo` and PR #541's last commit changes `skills/x/SKILL.md`
- **THEN** the Stop is blocked once with a reason naming the files and the missing last-commit note

#### Scenario: A waiting turn
- **WHEN** the session ends a turn after starting workers and ran no `merge-ready.sh`
- **THEN** the hook prints nothing and the session ends

### Requirement: The gate blocks at most once per session
After a block, every later Stop of that session SHALL NOT block and SHALL show the remaining problems as
a system message. Once per session SHALL hold across turns: a per-session marker records the block,
because `stop_hook_active` resets at each new turn (D-3, INV-4). The marker SHALL be in the user's state
folder, not in the temporary directory, which may be cleaned while the session lives (#1090).

#### Scenario: No second block in the same turn
- **WHEN** the gate blocked and the next Stop arrives with `stop_hook_active` true and the note still invalid
- **THEN** the session ends and a system message names the remaining problems

#### Scenario: No second block
- **WHEN** the gate already blocked this session and, in a later turn with `stop_hook_active` false, the note is still invalid
- **THEN** the session ends and a system message names the remaining problems

### Requirement: The bot's hooks have a stable home and a recorded binding
The bot's `.claude/settings.json` SHALL call the two scripts through a command that resolves the newest
installed `meaningfy-building` version at each run, so that a plugin update needs no settings edit.
`docs/**/orca-bot.adoc` SHALL record the bot's `SOUL.md`, its settings and hooks block, its app
settings and connectors, and the three automations as `orca automations create` commands, with no
secret, and SHALL say how to re-create the settings file (DEC-7, D-5, D-7).

#### Scenario: A plugin update
- **WHEN** a newer `meaningfy-building` version is installed beside the old one
- **THEN** the next hook run executes the newer version's script without a settings change

### Requirement: The coordinator guards against a stale hand-over
Before it starts a stage, the coordinator SHALL check with `gh pr list` that the stage named in Next has
no open or merged pull request, and SHALL start none when it has; the rule lives in the bot's `SOUL.md`
and is recorded on the binding page (DEC-6).

#### Scenario: The next stage already has a pull request
- **WHEN** the hand-over names stage 3 and `gh pr list` shows an open stage-3 pull request
- **THEN** the coordinator starts no worker and says why in one line

### Requirement: Shaping ends with a draft pull request
A shaping session SHALL end with `proposal.md` and `inputs/` committed and pushed on the change's
branch and a draft pull request whose title holds `EPIC`, opened by the session's owner; that pull
request is the event that starts planning where the bot is installed (DEC-8, D-9).

#### Scenario: Shaping is done
- **WHEN** the EPIC is shaped and no decision is open
- **THEN** a draft pull request titled with `EPIC` holds `proposal.md` and `inputs/`, and the shaping session ends

### Requirement: One Roadmap lead automation replaces two
`docs/modules/ROOT/pages/development/orca-bot.adoc` SHALL ship one automation, "Roadmap lead", with two triggers:
`github.pr_merged` on `develop` and an hourly tick. Both SHALL use the same precheck and the same
prompt, and SHALL replace "Next stage after merge" and "Plan shaped EPICs". "Fix failed CI on a stage
PR" SHALL stay (DEC-6, D-7).

#### Scenario: The owner reads the install page
- **WHEN** the owner reads `docs/modules/ROOT/pages/development/orca-bot.adoc`
- **THEN** it lists "Roadmap lead" with the merge and tick triggers and does not list "Next stage after merge" or "Plan shaped EPICs"

#### Scenario: The renderer prints both triggers
- **WHEN** `lead-automation.py` runs
- **THEN** it prints one `orca automations create` per trigger with the same name stem, prompt and precheck, and runs none

#### Scenario: The base filter depends on L-4
- **WHEN** spike check L-4 (`pr_merged` filters on the base branch) is verified, or refuted
- **THEN** the rendered `github.pr_merged` command carries the base filter if verified, and omits it if refuted, leaving the precheck to guard the base

### Requirement: The prompt points to the skill
The prompt SHALL be `Act as the roadmap lead: follow skills/epic-delivery/references/roadmap-lead.md;
unattended run.`, carrying no branch or worktree rule beyond pointers to `meaningfy-git-workflow`; the
owner installs it and no agent edits the bot (DEC-11, D-7).

#### Scenario: The prompt text
- **WHEN** the rendered prompt is read
- **THEN** it names `roadmap-lead.md` and states no prefix, location or deletion rule

### Requirement: Every starter claims first
Every starter, whether the merge event, the tick or a manual Prompt, SHALL take the worktree claim
before its first write (the event and the tick after the precheck) and stop when another session
holds it (DEC-7, INV-2).

#### Scenario: A merge event and a tick together
- **WHEN** both pass the precheck at once
- **THEN** one takes the claim and the other ends naming the holder

### Requirement: The session start shows the census line
At the first prompt of a bot session started by a merge event, the stage feed SHALL print one census
line after the hand-over text: `branches: clean`, or the number of findings and `run make branches`.
A census that cannot run SHALL add one `stage-feed: <reason>` line on stderr and print nothing else
(`branch-discipline` DEC-3, D-7).

#### Scenario: A merge event with strays
- **WHEN** a merge-event prompt arrives and the census finds two strays
- **THEN** the feed prints the hand-over text, if any, and then `branches: 2 findings, run make branches`

#### Scenario: A merge event that is not a stage
- **WHEN** a merge-event prompt arrives for a pull request that is not a stage PR
- **THEN** the feed prints only the census line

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

### Requirement: The hand-over check reads an archived note
Given `--pr` and a pull request that moves one change to `openspec/changes/archive/<date>-<id>/`, or adds it
there with its `tasks.md`, the check SHALL apply the rules of a valid hand-over to the archived note, except
that Prompt need not name the change folder. It SHALL NOT apply the last-commit rule. It SHALL read a merged
pull request on its base branch (#1134, `archived-handover-check` DEC-3 to DEC-6). A pull request that is
also a stage of another change SHALL be checked as that stage only.

#### Scenario: A closing note passes
- **WHEN** `--pr` names a pull request that archives a change whose build boxes are all ticked and whose note is valid but for a Prompt that reads "none"
- **THEN** the script prints nothing and exits 0

#### Scenario: A wrong archived note is named
- **WHEN** the archived note cites `D-7`, absent from the archived `design.md` and decisions log
- **THEN** the script names `D-7` and exits 1

#### Scenario: Another open change is touched too
- **WHEN** the archive pull request with a wrong note also adds the proposal of another change
- **THEN** the script names the problem of the archived note and exits 1

#### Scenario: An archived note corrected after the merge
- **WHEN** the archive pull request is merged, its note is wrong at the head and valid on the base branch
- **THEN** the script prints nothing and exits 0

#### Scenario: A change delivered and archived in one pull request
- **WHEN** every file of the change is new under `openspec/changes/archive/<date>-<id>/` and its note is valid
- **THEN** the script prints nothing and exits 0

### Requirement: An archive pull request is not a stage
A pull request that archives a change SHALL NOT count as a stage for the stop gate and the feed. When the
archived folder has no note or no `tasks.md`, the check SHALL print `not a stage PR: #<n>` and exit 0
(`archived-handover-check` DEC-1, DEC-2).

#### Scenario: An archived change without a note
- **WHEN** `--pr` names a pull request whose archived folder has no `handover.md`
- **THEN** the script prints `not a stage PR: #<n>` and exits 0

#### Scenario: The hooks see no stage
- **WHEN** the stop gate or the feed looks up a pull request that archives a change with a wrong note
- **THEN** it says nothing about that note
