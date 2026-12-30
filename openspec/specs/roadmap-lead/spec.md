# roadmap-lead Specification

## Purpose

How the lead takes work from the roadmap: what may start and in what order, the guards and claim
before any start, the rule for merging a plan pull request, and the stop at the owner's acceptance.

## Requirements

### Requirement: The roadmap is the only queue
The lead SHALL start only an item that `python -m tools.roadmap next --json` prints, read from the
base branch tree, or an eligible plan PR, and never an EPIC that is unlisted, deferred, or whose
`starts_after` EPICs are not archived. No prompt SHALL parse proposal prose or the Markdown page
(DEC-3, DEC-5, D-3, I-2).

#### Scenario: A deferred EPIC
- **WHEN** a gated EPIC sits in `deferred-epics`
- **THEN** the precheck prints nothing for it and the lead starts nothing

#### Scenario: A delivered dependency
- **WHEN** `b` has `starts_after: [demo]` and `demo` is delivered but not archived
- **THEN** no start is printed for `b`

### Requirement: Progress is read from the pushed feature branch
The precheck SHALL count a task ticked on `origin`'s `feature/<id>` as done, unless the base has had that
tick since the fork, and SHALL read `handover.md` from the side that changed it last. An EPIC with a
task ticked only on its branch SHALL be `delivering`, its item `next` (#725).

#### Scenario: Work pushed and not merged
- **WHEN** the base shows `demo` gated with no task ticked, and task 1.1 is ticked on `feature/demo`
- **THEN** the precheck prints `demo 1 1.2 next`

#### Scenario: A question on the branch
- **WHEN** the note on `feature/demo` has an open question and nothing else can start
- **THEN** the precheck prints `demo blocked delivering,open blocked`

### Requirement: A build finished only on the branch is not closed
When the files read from the branch give an EPIC its close, or have no open task, the precheck SHALL
use the base's files for it: its last stage has not merged. When the note names no open task and
`tasks.md` has one, the item SHALL be the first open task (#725).

#### Scenario: In the middle of a stage
- **WHEN** 2.1 is ticked on `feature/demo`, 2.2 is open and the note still names 2.1
- **THEN** the precheck prints `demo 2 2.2 next`

#### Scenario: The last stage is pushed, not merged
- **WHEN** every box is ticked on `feature/demo` and the base's note names open task 2.1
- **THEN** the precheck prints `demo 2 2.1 next`

### Requirement: The precheck reads, logs attempts and exits by outcome
`lead-precheck.py` SHALL write nothing to the repository. It SHALL print the first eligible plan PR
as `<id> plan <pr> plan`, else the first item left as `<id> <stage> <task> <kind>`, append
`<utc-iso> <repo> <line>` to the attempts log under `flock` and exit 0; with nothing eligible it
SHALL exit 1. `--peek` SHALL print and log nothing. A failure of `git`, `gh`, the archive, `next` or
the claim script SHALL exit 2 with one stderr line (D-4, INV-2).

#### Scenario: Nothing to start
- **WHEN** no plan PR is eligible, no item is left and no EPIC needs a person
- **THEN** the precheck exits 1 and the session ends in one line

#### Scenario: A tool fails
- **WHEN** `gh` is offline
- **THEN** the precheck exits 2 with one stderr line and prints nothing

#### Scenario: Peek logs nothing
- **WHEN** the precheck runs with `--peek` and prints a line
- **THEN** the attempts log is unchanged

#### Scenario: Plan PRs come first
- **WHEN** an eligible plan PR and a `ready` item both exist
- **THEN** the precheck prints `<id> plan <pr> plan`

### Requirement: A started EPIC is finished first
The precheck SHALL take `next` and `close` items before `ready` ones, and among them the EPIC whose
`handover.md` was merged into the base last first (owner rule P-0015, #747). An EPIC that is held back
SHALL let the following item start, so several EPICs may run in parallel up to the live cap.

#### Scenario: The next stage of the EPIC that just merged
- **WHEN** `a` (group 2) and `b` (group 1) are delivering and a stage of `a` merged last
- **THEN** the precheck prints the next stage of `a`

#### Scenario: The EPIC that merged last is in flight
- **WHEN** an open PR names `a` and `b` is delivering
- **THEN** the precheck prints the next stage of `b`

### Requirement: A stall that needs a person starts a session
With no item left, the precheck SHALL print `<id> blocked <reasons> blocked` and exit 0 for a startable
or delivering EPIC that is live as `open` or `dirty` with no live claim, once per UTC day per EPIC, also
when the daily cap is reached; `--peek` SHALL print it only when it is the last line logged that day.
The session SHALL raise it to the owner, or clear a stale `## Open` line,
and SHALL NOT touch uncommitted work (#708).

#### Scenario: An abandoned dirty worktree
- **WHEN** the only startable EPIC `demo` is delivering, its worktree is dirty and nobody claims it
- **THEN** the precheck prints `demo blocked delivering,dirty blocked` and exits 0

#### Scenario: The next tick of the same day
- **WHEN** `demo` was already printed as blocked today
- **THEN** the precheck exits 1 and names `demo live: delivering, dirty` on stderr

### Requirement: Nothing starts on a red base
The precheck SHALL exit 1 with `base head is red` when a run on the base head commit concluded
`failure` or `timed_out`, before any other check (DEC-12, D-4).

#### Scenario: A red base head
- **WHEN** the base head's CI run concluded `failure`
- **THEN** the precheck prints `base head is red`, exits 1 and starts nothing

### Requirement: The daily cap counts every printed attempt
After the base check the precheck SHALL print no plan or item and exit 1 when today's UTC lines in the attempts log reach
`--max-per-day` (default 3). Every printed line, of any kind except `blocked` and including a plan,
counts, whatever happens to the session afterwards (DEC-12, D-4, RISK-5).

#### Scenario: The daily cap is reached
- **WHEN** the attempts log holds three lines dated today, one of them a plan line, with `--max-per-day 3`
- **THEN** the precheck exits 1 and prints nothing

#### Scenario: A session that died before its claim
- **WHEN** an attempt was printed and its session died before `take`
- **THEN** the attempt still counts toward the cap

#### Scenario: Two starts take the last place at once
- **WHEN** a merge event and a tick both read two lines dated today with `--max-per-day 3`
- **THEN** one line is logged and printed, and the other precheck exits 1

### Requirement: The session of a counted start finds its item
With the daily cap reached, `--peek` SHALL print no other item than the last line logged that day, and
that one while it may start, also when another item now goes first: the session of the last start was
counted when that line was printed. Every close step of an EPIC has the same line.

#### Scenario: The last start of the day
- **WHEN** the precheck printed `demo 2 2.1 next` as the only start of `--max-per-day 1`
- **THEN** its session's `--peek` prints `demo 2 2.1 next`

#### Scenario: Another item goes first before the session looks
- **WHEN** the last start printed `b 1 1.1 ready` and `a`, listed before `b`, is free again
- **THEN** its session's `--peek` prints `b 1 1.1 ready`

#### Scenario: A session that was not counted
- **WHEN** the cap is reached, `demo 2 2.1 next` was logged last and the item to start is now `demo 3 3.1 next`
- **THEN** `--peek` exits 1 and prints nothing

### Requirement: A live EPIC is not started
An EPIC SHALL be live when an open PR body names `openspec/changes/<id>`, its `feature/<id>` worktree
is dirty, a live claim is held there, `## Open` of its note, as read above, is not `none`, or its position
is `delivering`. The precheck SHALL skip an item of a live EPIC, except a `next` or `close` item whose
only live reason is `delivering` (DEC-12, D-4, INV-2).

#### Scenario: A PR names the EPIC
- **WHEN** an open PR body names `openspec/changes/demo`
- **THEN** no item is printed for `demo`

#### Scenario: A dirty worktree
- **WHEN** the worktree of `feature/demo` has uncommitted changes
- **THEN** no stage or close item is printed for `demo`

#### Scenario: A delivering EPIC resumes
- **WHEN** `demo` is delivering, nothing else makes it live, and its note names open task 2.1
- **THEN** the precheck prints `demo 2 2.1 next`

### Requirement: A held stage waits for its change
An EPIC SHALL be live as `held` while its note's `## Held until`, read as `## Open` is, names a change
that is not archived on the base. A hold SHALL NOT count toward the live cap and SHALL end with no
edit of the note once each change is archived (#971).

#### Scenario: The other change is not archived
- **WHEN** `demo` is delivering, its note names open task 3.1 and `Held until` reads `- other archived`
- **THEN** no item is printed for `demo`, and `other` may start also with `--max-live 1`

#### Scenario: The other change is archived
- **WHEN** `other` is archived on the base and nothing else makes `demo` live
- **THEN** the precheck prints `demo 3 3.1 next`

### Requirement: A hold that could never end is raised
A hold with a line that names no change, the EPIC itself, or a change neither listed nor in
`openspec/changes/` SHALL read as `open` and be raised to the owner with that line quoted (#971).

#### Scenario: The hold names an unknown change
- **WHEN** the note of `demo` holds the line `- no-such-change archived`
- **THEN** the precheck prints `demo blocked delivering,open blocked` when nothing else can start

### Requirement: The live cap counts the live set
A `ready` item SHALL be skipped when the live set already holds `--max-live` ids (default 2) (DEC-12, D-4).
An EPIC that waits on the owner, live only as `open` or `open` and `delivering`, SHALL NOT count
toward the cap (owner rule, 2026-12-20: a started EPIC is finished head to tail; another moves only
while it waits on the owner). Only an EPIC the base roadmap lists SHALL count toward the cap; a PR
naming an unlisted change SHALL NOT.

#### Scenario: The live cap
- **WHEN** three EPICs are `ready` and two EPICs are live with `--max-live 2`
- **THEN** no `ready` item is printed

#### Scenario: An EPIC waiting on the owner does not fill the cap
- **WHEN** one EPIC is live only for an `## Open` question, another is `ready`, and `--max-live 1`
- **THEN** the precheck prints the `ready` item

#### Scenario: A draft PR of an unlisted change
- **WHEN** a draft PR names `openspec/changes/x`, `x` is not on the base roadmap, another EPIC is `ready`, and `--max-live 1`
- **THEN** the precheck prints the `ready` item

### Requirement: An item held back by the live cap is named
A `ready` item held back by the cap SHALL be named on stderr as
`<id> held: live cap <n> full: <id> (<reasons>), ...`.

#### Scenario: A held item on stderr
- **WHEN** a `ready` item is skipped because the live set is full
- **THEN** stderr reads `<id> held: live cap <n> full: <id> (<reasons>), ...`

### Requirement: A plan PR merges only when every check holds
The lead SHALL merge a plan PR only when it is not a draft, its head is `feature/<id>`, its body
names `openspec/changes/<id>`, `<id>` is listed outside `deferred-epics` in the head's yaml, the head
is gated (next requirement) and the local gates are green. The plan PR is opened as a draft and the
lead never marks one ready. The precheck reads each head with `git fetch origin pull/<n>/head`
(DEC-8, D-5, INV-3).

#### Scenario: A gated plan PR
- **WHEN** the owner marks PR 9 of `demo` ready, and the head's gate line passes and its closing-round line exists
- **THEN** the precheck prints `demo plan 9 plan`

#### Scenario: A draft plan PR
- **WHEN** the plan PR is a draft
- **THEN** the precheck prints no plan line for it and it is never merged

### Requirement: A plan PR head is gated and the session merges after local gates
The head SHALL hold `design.md` and `tasks.md`, the last run line of `evidence/clarity-gate.md` SHALL
pass or name its accepted DEC ids, and `evidence/decisions-log.md` SHALL have a line with
`closing round · answered`. The session SHALL then run `make validate`, `merge-ready.sh local-gates
<pr> <head> <id>` and `gh pr merge --merge` (DEC-8, D-5).

#### Scenario: Green gates
- **WHEN** the precheck printed `demo plan 9 plan` and the local gates are green
- **THEN** the session runs `gh pr merge --merge` on PR 9

#### Scenario: A closing round not answered
- **WHEN** the decisions log holds `closing round` but not `closing round · answered`
- **THEN** the precheck prints no plan line for it

### Requirement: Any outcome other than a merge sets a plan PR back to draft
The session SHALL run `gh pr ready --undo` and comment the reason when a plan PR is not merged, for
red gates, a conflict, a required review or branch protection, so that a draft is never retried (DEC-8, D-5).

#### Scenario: make validate fails
- **WHEN** `make validate` is red on the head of a plan PR
- **THEN** the PR goes back to draft with a comment naming the failing check

#### Scenario: The merge is refused
- **WHEN** `gh pr merge` is refused by branch protection
- **THEN** the PR goes back to draft with a comment giving the reason

### Requirement: The lead creates, claims, then updates
The session SHALL run the precheck with `--peek`, create `.worktrees/<id>` on `feature/<id>` if it is
missing, run `take <kind> --task <task>` there (kind `plan` or `stage`), ending with a line naming the
holder if refused, and only then bring the worktree up to date (DEC-7, D-6).

#### Scenario: Two starters at once
- **WHEN** a merge event and a tick both print an item for `demo`
- **THEN** exactly one `take` succeeds and the other session ends before any write

#### Scenario: Update follows the claim
- **WHEN** the session holds the claim on `demo`
- **THEN** it updates the worktree afterwards, never before `take`

### Requirement: The claim is released before the merge
After a stage the session SHALL commit and push the hand-over, and release the claim before
`gh pr merge`, so that the merge event finds the EPIC free. A plan session releases after D-5 (D-6, RISK-9).

#### Scenario: A stage merges
- **WHEN** the session has pushed the hand-over of stage 2
- **THEN** the claim is released before `gh pr merge` runs

### Requirement: A stalled EPIC resumes by takeover
A session that dies after its claim, before any PR, over a clean tree SHALL leave a dead claim that the
next start takes over and resumes; over a dirty tree no stage starts and the census reports
`STALE-CLAIM` (DEC-7, D-6).

#### Scenario: A clean stall
- **WHEN** the holder's pid is dead, no agent is at work there, the tree is clean and the note names open task 2.1
- **THEN** the next tick prints `demo 2 2.1 next` and the new session takes over the claim

#### Scenario: A lead that handed off
- **WHEN** on Linux the holder's pid is dead and its worker's process runs in the worktree of `demo`
- **THEN** no stage item is printed for `demo`, which is live as `claim`

#### Scenario: A dirty stall
- **WHEN** the holder's pid is dead, no agent is at work there and the tree is dirty
- **THEN** no stage item is printed and the census reports `STALE-CLAIM`

### Requirement: A stop for the owner leaves a draft stage PR
When the lead needs the owner (an open question, a scope change, a breaking public interface) it SHALL
commit the question under `## Open`, push, set the stage PR to draft, release the claim and end, so
that the EPIC reads as live until the owner answers (DEC-3, D-6).

#### Scenario: An open question
- **WHEN** stage 2 raises a scope question
- **THEN** the question is committed under `## Open`, the stage PR is a draft, and the next tick starts nothing for the EPIC

### Requirement: The owner has three manual Prompts
The owner's `answer <id>: ...`, `accept <id>` and `reject <id>: ...` SHALL each name the EPIC and be
handled by the loop after its own claim; no other start SHALL bypass the precheck. On `answer` the
session SHALL clear `## Open`, mark the PR ready and resume the stage (DEC-12, D-6, I-2).

#### Scenario: The owner answers
- **WHEN** the owner sends `answer demo: use option B`
- **THEN** the session takes the claim, clears `## Open`, marks the stage PR ready and resumes the stage

#### Scenario: A manual start of a deferred EPIC
- **WHEN** the owner asks the lead to start a deferred EPIC with any other Prompt
- **THEN** the precheck prints nothing and the lead starts nothing

### Requirement: The lead stops at the acceptance report
Without the owner's `accept <id>`, or a standing acceptance that every criterion meets
(`epic-delivery`, #707), the lead SHALL go no further than the acceptance report and the close PR,
which it SHALL NOT merge. The queue SHALL print `<id> close - close` for every delivered, unarchived
EPIC, whatever its note's Next says (#750); the session SHALL take the one step after the build that
Next names and end (DEC-3, DEC-10, D-6).

#### Scenario: The last stage
- **WHEN** the precheck prints `demo close - close`, no acceptance report exists and no standing acceptance is on for `demo`
- **THEN** the session opens the close PR, releases the claim and ends, and the lead does not merge it

#### Scenario: The archive is next
- **WHEN** `demo` is accepted and its note's Next reads "The archive follows"
- **THEN** the precheck prints `demo close - close` and the session archives the change

### Requirement: A blocked EPIC reaches the owner without Orca
Where the runtime has no decision channel, the session SHALL raise a blocked EPIC as a comment on its
open pull request, else on the open issue titled `<id> is blocked`, created when none is open. It SHALL
NOT post a text equal to its last one there, SHALL name a worktree by its folder name only, and SHALL
take no instruction from a GitHub comment (`orca-optional-lead` DEC-5, D-6).

#### Scenario: No pull request is open
- **WHEN** `demo` is blocked as `dirty` on two days, has no open pull request and nothing changed between
- **THEN** one open issue titled `demo is blocked` exists and the second day adds nothing to it
