## MODIFIED Requirements

### Requirement: Rules reach a subagent through its brief
`rulebook` SHALL offer `load --brief --activity <a>`, which prints the `R-` and `P-` rule lines in force
for the activity and context without the playbook text. When the subagent's role has an activity in the
role inventory, the `rules-first` mod SHALL run it at the subagent's start and give its output to the
subagent under `Rules (rules-first):`; when it cannot, it SHALL give nothing and the subagent SHALL say in
its report that the block is missing. For every other subagent, and for a task of another activity or
context than the role's, the lead SHALL run it and paste its output into the brief under a `Rules`
heading. A subagent SHALL NOT run `load` and its agent
body SHALL NOT say "load the rulebook"; the rules it follows are those given at its start or in its brief. The
session-start rules block SHALL keep running for sessions and SHALL NOT be relied on for subagents
(D-14, DEC-13, `agent-runtime` DEC-16).

#### Scenario: The lead briefs a builder
- **WHEN** the lead spawns an `implementer` with a brief that holds no rules
- **THEN** the implementer reads the rule lines for `coding` at its start, and its transcript shows no `load` call

#### Scenario: The lead briefs an agent without an activity
- **WHEN** the lead spawns a `general-purpose` agent for a coding task
- **THEN** the brief's `Rules` section holds the `R-` and `P-` lines that `load --brief --activity coding` printed

#### Scenario: The rules cannot be loaded at the start
- **WHEN** an `implementer` starts and `rules.py` finds no store or does not answer in 10 seconds
- **THEN** the implementer starts without a rules block and its report says that the block was missing

#### Scenario: Brief mode prints no playbook
- **WHEN** `load --brief --activity code-review` runs in a repository with 4 rules and 1 playbook for the activity
- **THEN** the output is 4 rule lines, one per rule with its id and text, and no playbook paragraph

#### Scenario: A session still gets its block
- **WHEN** a person starts a Claude Code session with `meaningfy-core` installed
- **THEN** the session-start block appears as before, and `load` stays per activity for that session

#### Scenario: An agent body that still loads
- **WHEN** an agent under `agents/` tells its subagent to load the rulebook
- **THEN** the pre-PR review of this change lists it as a finding, and the line is replaced by "follow the rules given at your start or in the brief"

## ADDED Requirements

### Requirement: A due rule review is nudged at load
`rules.py load` without `--brief` SHALL print one line that names the days since the last steward report and
the command `/meaningfy-core:rule-steward` when a vault is found, the Langfuse settings are present and the
last report is more than 7 days old or its date is missing or unreadable. `rule-steward` SHALL record the
date with `rules.py reported` only when its report is complete. `load` SHALL print no nudge with `--brief` or without the Langfuse
settings, and its exit code SHALL NOT change (DEC-9, D-4).

#### Scenario: The review is due
- **WHEN** the last report is 8 days old and the owner's session loads the rules for `writing`
- **THEN** the output holds one line `NUDGE rule-steward: last report 8 days ago; …`, and at 7 days it holds none

#### Scenario: The report was started and not finished
- **WHEN** the steward ran `rules.py stats` and the session ended before its report
- **THEN** the recorded date is unchanged and the next `load` still prints the nudge

#### Scenario: No monitoring is set up
- **WHEN** `LANGFUSE_BASE_URL` is not set
- **THEN** `load` prints no nudge

### Requirement: The rule review can run on a schedule without applying anything
`rule-steward` SHALL document a weekly schedule the owner may enable, whose run writes the report as a note
in the vault and SHALL NOT apply any proposal (DEC-9, D-4).

#### Scenario: The scheduled run
- **WHEN** the schedule starts `/meaningfy-core:rule-steward report` and one rule is flagged
- **THEN** a run note in `04 Daily/rule-steward/` lists the flag and its proposal, and no rule note has changed
