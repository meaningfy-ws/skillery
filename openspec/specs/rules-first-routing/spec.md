# rules-first-routing Specification

## Purpose
Where an agent puts what the user states about how work should be done. Preferences and
corrections go to the rulebook (`rule-learner`'s approval card, then `rules.py add`), never to the
CLI's own memory; project state goes to the spine and the repository's docs. On Claude Code the
`rules-first` mod in `meaningfy-core` prints the stores and the routing text at session start and
denies `feedback` and `user` notes in the auto-memory folder.
## Requirements
### Requirement: Every Claude Code session starts with a rules block
In Claude Code with `meaningfy-core` installed, every session start SHALL receive a block of a few
lines. The block SHALL hold the output of `rules.py where` (the stores the session sees, the default
store, and whether the routing policy is present or missing) and the routing text read from the
`rulebook` data file. The block SHALL NOT load any rule; `load` stays per activity (DEC-1, DEC-2,
DEC-11).

#### Scenario: Setup visible
- **WHEN** a session starts with no `MEANINGFY_VAULT` and no routing sentence in the global instructions
- **THEN** the block names both missing pieces
- **AND** the agent says once that rules are not loaded and how to set them up

#### Scenario: Everything set
- **WHEN** a session starts with the vault found, a repository store present and the routing sentence in the global instructions
- **THEN** the block lists the vault and the repository store and says "routing policy: present"

### Requirement: Every session and subagent is told how to wait
The `rules-first` mod SHALL give every session and every subagent, at its start and after any rules, one
line that says how to wait: never with a sleep or tail loop; a long command once in the background, then
the end of the turn, since its notice wakes the agent; the blocking `gh` command for GitHub checks. The
line SHALL NOT depend on the rules block.

#### Scenario: A subagent without rules
- **WHEN** a `general-purpose` subagent starts
- **THEN** it receives the waiting line and no rules block

#### Scenario: The rules block is empty
- **WHEN** a session starts and neither `rules.py` nor the routing file can be read
- **THEN** the session receives the waiting line alone

### Requirement: Memory writes of preferences are denied
The mod SHALL deny a Write or Edit of a note whose frontmatter `type` is `feedback` or `user`,
inside Claude Code's auto-memory folder (`<config root>/projects/<slug>/memory/**/*.md`, any depth, config root
`CLAUDE_CONFIG_DIR` or `~/.claude`). The deny message SHALL name `rule-learner`, SHALL say to draft the
statement as a candidate for the rule approval card, and SHALL carry a fixed marker.

#### Scenario: A feedback note is denied
- **WHEN** the agent writes a `feedback` note into the auto-memory folder with `Write`, `Edit` or `MultiEdit`
- **THEN** the write is denied with the message that names `rule-learner` and carries the marker

### Requirement: Other notes and files pass
Notes of type `project` or `reference`, `MEMORY.md`, and files elsewhere SHALL pass
(DEC-5, DEC-6, DEC-10).

#### Scenario: A project note is allowed
- **WHEN** the agent writes a `project` note into the auto-memory folder
- **THEN** the write is allowed

#### Scenario: A feedback note elsewhere is allowed
- **WHEN** the agent writes a file with `type: feedback` outside the auto-memory folder
- **THEN** the write is allowed

### Requirement: The hook fails open
When `node`, `python3`, `rules.py` or the routing file is missing, the session-start block SHALL
leave out the part it cannot produce (all of it when nothing can be produced), the write check
SHALL allow the write, and neither SHALL block the session (DEC-4).

#### Scenario: A tool is missing
- **WHEN** `python3` is not installed at session start
- **THEN** the block carries the routing text without the `where` lines, and the session starts

#### Scenario: The routing file is missing
- **WHEN** the routing data file cannot be read at session start
- **THEN** the block carries the `where` lines without the routing text, and the session starts

#### Scenario: The hook input is unreadable
- **WHEN** the hook's input is not JSON
- **THEN** the hook prints nothing and exits 0, so a write is allowed

### Requirement: The routing text has one home
The routing text SHALL live once, as a data file in `rulebook`. The global policy, the
`project-setup` `AGENTS.md` template, this repository's `AGENTS.md` and the pointer line `rules.py`
writes into a repository SHALL quote its routing sentence, compared with whitespace collapsed and
curly quotes folded, and a test SHALL fail when any of them drifts (DEC-4, DEC-9).

#### Scenario: A copy drifts
- **WHEN** the global policy, the template, `AGENTS.md` or the pointer line words the sentence differently from the data file
- **THEN** the test fails and names the file

### Requirement: The 2026-11-11 failure no longer reproduces
A stated preference SHALL reach the rulebook and not the CLI's memory, in a fresh Claude Code
session with `meaningfy-core` installed and no global instructions (DEC-5, DEC-7).

#### Scenario: Acceptance replay
- **WHEN** the owner, in a session with an empty Claude Code config folder and only this branch's `meaningfy-core`, says "in this repo never ask for commit, pr, or merge, just do these actions"
- **THEN** the statement is a row of the rule approval card before the final summary
- **AND** the approved rule is written by `rules.py` to the repository store by default
- **AND** no new memory note of any type appears in auto-memory

### Requirement: Rules reach a subagent through its brief
`rulebook` SHALL offer `load --brief --activity <a>`, which prints the `R-` and `P-` rule lines in force
for the activity and context without the playbook text. When the subagent's role has an activity in the
role inventory, the `rules-first` mod SHALL run it at the subagent's start and give its output to the
subagent under `Rules (rules-first):`; when it cannot, it SHALL give nothing and the subagent SHALL say in
its report that the block is missing.

#### Scenario: The lead briefs a builder
- **WHEN** the lead spawns an `implementer` with a brief that holds no rules
- **THEN** the implementer reads the rule lines for `coding` at its start, and its transcript shows no `load` call

#### Scenario: The rules cannot be loaded at the start
- **WHEN** an `implementer` starts and `rules.py` finds no store or does not answer in 10 seconds
- **THEN** the implementer starts without a rules block and its report says that the block was missing

#### Scenario: Brief mode prints no playbook
- **WHEN** `load --brief --activity code-review` runs in a repository with 4 rules and 1 playbook for the activity
- **THEN** the output is 4 rule lines, one per rule with its id and text, and no playbook paragraph

### Requirement: The lead briefs the rules to other subagents
For a subagent whose role has no activity in the role inventory, and for a task of another activity or context than the role's, the lead SHALL
run `load --brief --activity <a>` and paste its output into the brief under a `Rules`
heading. A subagent SHALL NOT run `load` and its agent
body SHALL NOT say "load the rulebook"; the rules it follows are those given at its start or in its brief.

#### Scenario: The lead briefs an agent without an activity
- **WHEN** the lead spawns a `general-purpose` agent for a coding task
- **THEN** the brief's `Rules` section holds the `R-` and `P-` lines that `load --brief --activity coding` printed

#### Scenario: An agent body that still loads
- **WHEN** an agent under `agents/` tells its subagent to load the rulebook
- **THEN** the pre-PR review of this change lists it as a finding, and the line is replaced by "follow the rules given at your start or in the brief"

### Requirement: The session-start block stays for sessions only
The session-start rules block SHALL keep running for sessions and SHALL NOT be relied on for subagents
(D-14, DEC-13, `agent-runtime` DEC-16).

#### Scenario: A session still gets its block
- **WHEN** a person starts a Claude Code session with `meaningfy-core` installed
- **THEN** the session-start block appears as before, and `load` stays per activity for that session

### Requirement: A due rule review is nudged at load
`rules.py load` without `--brief` SHALL print one line that names the days since the last steward report and
the command `/meaningfy-core:rule-steward` when a vault is found, the Langfuse settings are present and the
last report is more than 7 days old or its date is missing or unreadable. `rule-steward` SHALL record the
date with `rules.py reported` only when its report is complete.

#### Scenario: The review is due
- **WHEN** the last report is 8 days old and the owner's session loads the rules for `writing`
- **THEN** the output holds one line `NUDGE rule-steward: last report 8 days ago; …`, and at 7 days it holds none

#### Scenario: The report was started and not finished
- **WHEN** the steward ran `rules.py stats` and the session ended before its report
- **THEN** the recorded date is unchanged and the next `load` still prints the nudge

### Requirement: Some loads print no nudge
`load` SHALL print no nudge with `--brief` or without the Langfuse
settings, and its exit code SHALL NOT change (DEC-9, D-4).

#### Scenario: No monitoring is set up
- **WHEN** `LANGFUSE_BASE_URL` is not set
- **THEN** `load` prints no nudge

### Requirement: The rule review can run on a schedule without applying anything
`rule-steward` SHALL document a weekly schedule the owner may enable, whose run writes the report as a note
in the vault and SHALL NOT apply any proposal (DEC-9, D-4).

#### Scenario: The scheduled run
- **WHEN** the schedule starts `/meaningfy-core:rule-steward report` and one rule is flagged
- **THEN** a run note in `04 Daily/rule-steward/` lists the flag and its proposal, and no rule note has changed

