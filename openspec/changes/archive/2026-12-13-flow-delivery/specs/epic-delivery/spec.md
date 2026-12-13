## ADDED Requirements

### Requirement: One session runs an EPIC from its first stage to its archive
The lead SHALL write `openspec/changes/<id>/handover.md` as the last commit of each stage's pull
request, after the check and before the merge command, with five headings and nothing else: Done,
Decided since the PLAN (the `D-n` ids only), Open, Next and Prompt, last. It SHALL point to
`design.md` and SHALL NOT copy decisions from it. The template SHALL live once, as
`skills/epic-delivery/assets/templates/handover.md`. After the merge the lead SHALL offer the
compaction in one line, `/compact` with the note's path, the next stage and the open `D-n` as the
focus, SHALL NOT wait for it, and SHALL start the next stage's Prepare in the same session; the
compaction is the developer's command, and when nobody types it the automatic compaction is the
fallback, safe because the state is in the note and the commits; after the last build stage it SHALL run accept, docs and archive in the
same session. The note SHALL be the resume point: when the session ends or idles past
`idle_reset_minutes`, a fresh session SHALL start from its Prompt. A new EPIC SHALL start in a fresh
session (flow-delivery DEC-3, D-4).

#### Scenario: A stage merges and the next one starts
- **WHEN** stage 1's pull request is merged by the merge command
- **THEN** the lead offers `/compact` with the note as the focus in one line and, without waiting, starts stage 2's Prepare in the same session; nobody is asked

#### Scenario: The session ended between stages
- **WHEN** the session ended after stage 1's merge and a new session is given only the note's prompt and the change folder
- **THEN** it reaches stage 2's first brief without asking what was decided and without reading `inputs/` or archived changes

#### Scenario: The last stage merges
- **WHEN** the last build stage merges
- **THEN** the same session runs the acceptance demo, the docs decision and the archive

#### Scenario: A note that copies the design
- **WHEN** a note restates decisions of `design.md`
- **THEN** the template is cut back to `D-n` ids and pointers

### Requirement: The lead holds the grant by default and building asks nothing
In building the lead SHALL hold, by default, the developer's grant to commit, push, open the pull
request and merge for the EPIC, within the repository's merge policy (`merge-on: ci` when the
repository names none) and the grant's existing limits. The developer MAY withdraw it for one named
EPIC. The lead SHALL ask the developer only for a scope change or a breaking change to a public
interface. Every other choice SHALL take the PLAN's recommendation, or the lead's where the PLAN has
none, recorded as a `D-n` with its undo under `## Delivery decisions`. A stage that cannot finish
inside the PLAN SHALL stop, not ask: a Critical finding still open after the second fixer, a merge
refused three times, or a stage blocked as a whole by our library; the lead writes it under Open in
`handover.md`, commits, pushes and ends the session (flow-delivery DEC-4, DEC-5, D-5).

#### Scenario: A choice in building
- **WHEN** a stage meets a choice the PLAN did not settle that changes no scope and no public interface
- **THEN** the lead takes its recommendation as a `D-n` with its undo, and asks nobody

#### Scenario: A scope change in building
- **WHEN** a fix would add a capability the EPIC's no-gos exclude
- **THEN** the lead asks the developer before going on

#### Scenario: A stage that cannot finish
- **WHEN** a Critical finding is still open after the second fixer
- **THEN** nothing is merged; the lead writes the finding under Open in `handover.md`, commits, pushes and ends the session

#### Scenario: The grant withdrawn
- **WHEN** the developer has withdrawn the grant for the EPIC
- **THEN** the lead asks before each commit and merge, as the merge requirement says without a grant

#### Scenario: A HIGH impact at stage start
- **WHEN** the impact run at Prepare reports HIGH for a task
- **THEN** the lead splits the task, records the split as a `D-n` and briefs the parts, without asking

### Requirement: One task per brief
A builder brief SHALL carry exactly one task of `tasks.md`; the lead SHALL NOT merge two tasks into
one brief. A brief that runs past `task_target_minutes` or `task_target_tool_calls` of
`guardrails/assets/session-thresholds.json` SHALL be noted under Open in the hand-over note; nothing
SHALL stop the builder mid-run (flow-delivery DEC-6, D-6).

#### Scenario: Three small tasks
- **WHEN** a stage has three tasks of one file each
- **THEN** the lead sends three briefs, one task each

#### Scenario: A long brief
- **WHEN** a builder's run took three times `task_target_minutes`
- **THEN** the hand-over note lists it under Open, and the run was not interrupted

### Requirement: The assessment session assesses and routes no work
The Sessions table SHALL list an **Assessment** session in place of the validation review: started by
the developer, occasionally, for the order of EPICs and the roadmap, clean-up of merged branches and
worktrees, the retrospective and the validation review (CHK-69). It SHALL write its findings as seeds
or shaping inputs. It SHALL NOT route work between sessions, relay a prompt to another session or
start an EPIC session (flow-delivery DEC-7, D-7).

#### Scenario: Asked to route a stage
- **WHEN** an assessment session is asked to send stage 2 of an EPIC to another session
- **THEN** it declines, and writes what it found as a seed or as a note in that EPIC's change

#### Scenario: After an archive
- **WHEN** the developer starts an assessment session after an EPIC is archived
- **THEN** it runs the retrospective and updates the order of the open EPICs

## MODIFIED Requirements

### Requirement: Dependencies are handled by ownership
A shortcoming in one of our libraries SHALL stop the affected task, be reported upstream as an
issue and SHALL NOT be worked around. A shortcoming in an external library SHALL be resolved by a
decision recorded in `design.md` among contributing upstream, forking and releasing from the
Meaningfy GitHub, or a local workaround isolated in one adapter with a removal issue. A choice known
at planning SHALL be the developer's, in planning's closing round; one met in building SHALL take the
lead's recommendation as a `D-n` with its undo, except that a new dependency, a fork or a
contribution to the foreign project is a scope change and SHALL be asked (DEC-8; flow-delivery DEC-5, D-5).

#### Scenario: Our library lacks a capability
- **WHEN** a builder finds that a Meaningfy library lacks a needed capability
- **THEN** the task is marked blocked by the upstream issue and no workaround is written

#### Scenario: An external library lacks a capability
- **WHEN** an external library lacks a needed capability and the planner knows it
- **THEN** the three options with a recommendation go into planning's closing round, and the developer chooses

#### Scenario: An external library gap met in building
- **WHEN** a builder meets an external library gap that a workaround in one adapter solves
- **THEN** the lead records the options and its recommendation in `design.md` as a `D-n` with its undo and the removal issue, before any code, and asks nobody

#### Scenario: A gap that needs a fork
- **WHEN** the only fix for an external library gap is a fork in the Meaningfy GitHub
- **THEN** the lead asks the developer, as for a scope change

## REMOVED Requirements

### Requirement: A stage ends with a hand-over note and a fresh session
**Reason**: the stage boundary inside an EPIC is now a compaction, not a new session (flow-delivery DEC-3); its scenarios state the old rule.
**Migration**: replaced by *One session runs an EPIC from its first stage to its archive* (ADDED above), which keeps the note, its five headings and its single template.
