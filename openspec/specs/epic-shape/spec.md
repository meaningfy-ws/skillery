# epic-shape Specification

## Purpose
How big an EPIC may be and how its templates read: the appetite is one of six named sizes
saying how deep and extensive the solution may be, never a duration; the EPIC and PLAN templates
every project receives speak plain, precise language.

## Requirements

### Requirement: An EPIC's appetite is a named size, never a duration
An EPIC's appetite SHALL be one of `TINY`, `SMALL`, `MEDIUM`, `LARGE`, `VERY LARGE` or `HUGE`, each
defined in `epic-planning` by how deep and how extensive the solution may be, and SHALL NOT be stated
in days or weeks (DEC-10). A `HUGE` bet SHALL be split into several EPICs before it is planned. The
vault's `work-shape` SHALL use the same names without a week mapping. Archived EPICs SHALL NOT be
edited.

#### Scenario: A template asks for a named size
- **WHEN** a new project renders the proposal template
- **THEN** its Appetite guidance lists the six sizes and points to their definitions, and mentions no
  duration

#### Scenario: A HUGE bet is split
- **WHEN** an EPIC is shaped as `HUGE`
- **THEN** the shaper splits it into several EPICs before a PLAN is derived

### Requirement: The EPIC and PLAN templates speak plain language
The `meaningfy` schema's instructions and its `proposal`, `design` and `tasks` templates SHALL state
their guidance in common, precise words, without method jargon such as "golden thread", "spine",
"altitude", "bet", "Shape-Up" or lists of acronyms. `epic-planning` SHALL have no second
EPIC template (DEC-13). The templates SHALL be edited in `project-setup`'s copy only; the repository's
`openspec/schemas/meaningfy/` SHALL be the copy `make bundles` writes.

#### Scenario: The parent citation is asked for in plain words
- **WHEN** a reader opens the `design` or `tasks` template
- **THEN** it asks them to name the EPIC the plan derives from, without the term "golden thread"

#### Scenario: The generated copy follows its source
- **WHEN** the template in `project-setup`'s copy changes and `make bundles` runs
- **THEN** `openspec/schemas/meaningfy/` equals it, and a hand edit of that copy fails `make lint`
  as a stale copy

### Requirement: Template files and headings stay
The files and headings of the `meaningfy` schema's instructions and its `proposal`, `design` and `tasks` templates SHALL stay as they are (DEC-12),
except that the `design` template gains the headings `## Invariants` (activity-test-profiles DEC-5)
and `## Records touched` (shape-kinds DEC-5), and the `proposal` template gains `## Kind`,
`## Success measure` and `## Demo` (shape-kinds DEC-1, DEC-3); four sections leave them (below).

#### Scenario: The proposal template's three new headings
- **WHEN** the proposal template is compared with the one before shape-kinds
- **THEN** its `##` headings are identical except for `## Kind` after `## Appetite`,
  `## Success measure` and `## Demo` after `## Solution outline`, and no `## Rabbit-holes`

#### Scenario: The design template's new headings
- **WHEN** the design template is compared with the one before activity-test-profiles
- **THEN** its `##` headings are identical except for `## Invariants`, placed before `## Error matrix`,
  `## Records touched`, placed first, and no `## Goals / Non-Goals`

### Requirement: Planning effort follows the appetite
A PLAN's depth SHALL follow its appetite. At every appetite above `TINY` the clarity gate SHALL score a PLAN once;
below 9/10 the PLAN SHALL be revised and one gap check SHALL say of each listed gap whether it is
closed, without a new score. All closed is a pass. Gaps still open SHALL go to the developer as one
question round, and a gap the developer accepts SHALL be recorded as a `DEC-` in `design.md`
(lean-delivery DEC-2).

#### Scenario: Every listed gap is closed
- **WHEN** a PLAN scored 8.7 with four gaps on gate run 1 and the gap check finds all four closed
- **THEN** the PLAN passes with no new score, and `evidence/clarity-gate.md` gains a line such as `run 1, 2026-12-25, gap check of 8.7/10: 4 of 4 gaps closed, pass`

#### Scenario: A gap is still open after the gap check
- **WHEN** the gap check of a SMALL or a LARGE PLAN finds one of the listed gaps open
- **THEN** that gap goes to the developer in one round, and no further scoring is made
- **AND** a gap they answer with "fix" is checked again after the fix; one they accept is listed under `Accepted gaps:` in the log

### Requirement: A gated PLAN revised later is checked in its changed parts
After a later revision of a gated PLAN only the changed parts SHALL be checked, without a new score.
A revision that adds, drops or changes a `DEC-` of `proposal.md` is large and SHALL instead get a
fresh gate run 1 of the whole PLAN.

#### Scenario: A small revision
- **WHEN** two tasks of a gated PLAN change and no `DEC-` of its `proposal.md` does
- **THEN** the change check reads those two tasks only and logs `change check of <score>/10` with its verdict

#### Scenario: A large revision
- **WHEN** a `DEC-` of the `proposal.md` of a gated LARGE PLAN changes
- **THEN** `gate-runner` scores the whole PLAN afresh, logged as the next run

### Requirement: Elicitation rounds are capped by appetite
Elicitation SHALL ask its questions in rounds, capped per EPIC by appetite: `TINY`
and `SMALL` at most 2, `MEDIUM` at most 3, `LARGE` and above at most 4; a round's answers SHALL
be confirmed inside the next round, never in a round of their own. The
`epic-planner` SHALL NOT preload `stream-coding` (lean-delivery DEC-6, DEC-7; D-8, DEC-16).

#### Scenario: A MEDIUM EPIC reaches its third round
- **WHEN** three rounds of a `MEDIUM` EPIC are answered and gaps remain
- **THEN** each gap is recorded in the EPIC as an assumption for the developer; no fourth round is sent

#### Scenario: Confirmation rides in the next round
- **WHEN** round 1 of a `LARGE` EPIC is answered
- **THEN** round 2 opens with a one-line confirmation of those answers; no separate confirmation round is sent

### Requirement: The lead marks shaping and the PLAN
`epic-planning` SHALL cite the mark line defined in `epic-delivery`. The lead SHALL write it with
`phase=shape` at the start of shaping and with `phase=plan` at the start of the PLAN (proposal
DEC-3). Archive and release SHALL write no mark (proposal DEC-4).

#### Scenario: Shaping starts
- **WHEN** the lead starts shaping change `x`
- **THEN** it writes `mark: change=x phase=shape stage=-`

#### Scenario: The PLAN starts
- **WHEN** the lead starts deriving the PLAN of change `x`
- **THEN** it writes `mark: change=x phase=plan stage=-`

#### Scenario: A change is archived
- **WHEN** a change is archived or released
- **THEN** no mark line is written and the report labels that work `guessed`

### Requirement: The shaping interview asks for invariants
`epic-planning`'s test-scenario interview SHALL ask which invariants must hold, each stated so that
a property test could check it and each with an example; "none" SHALL be a valid answer recorded
with its reason. The answers SHALL be recorded with the interview, in the change's `inputs/qa.md`,
where PLAN derivation reads them (activity-test-profiles DEC-5; design D-4).

#### Scenario: An EPIC that keeps one fact in two places
- **WHEN** the developer says a label is held in two stores
- **THEN** `inputs/qa.md` records the invariant "the label is the same in both stores" with an example that holds and one that would break it

#### Scenario: An EPIC with no invariant
- **WHEN** the developer answers that a wording-only change has no invariant
- **THEN** the answer is recorded as "None" with that reason

### Requirement: The PLAN records invariants
A PLAN's `design.md` SHALL hold an `## Invariants` section directly before `## Error matrix`: a
table with one row per invariant the change introduces or relies on, each with an id `INV-<n>`, the invariant, an example, the write paths that can break it and the
test that proves it on each path, or one line "None" with the reason. The write-path cell SHALL
address each of six kinds (create, update, replace, delete, bulk or import, internal), with that
kind's paths or "none".

#### Scenario: A write path left out
- **WHEN** `epic-planning` derives the PLAN of an EPIC that keeps one label in two stores and offers create, rename and replace
- **THEN** the PLAN ties create to both stores, because the write-path cell must address create, update, replace, delete, bulk or import and internal

### Requirement: Invariant tests and a section that is never empty
The test cell SHALL name one test per path, an example per path or one
property over the listed paths, never both. The section SHALL NOT be empty.

#### Scenario: A test cell for two paths
- **WHEN** an invariant row lists two write paths
- **THEN** its test cell names a test per path or one property over both, never both ways

### Requirement: Missing interview answers are proposed, not None
Where the interview holds no answer to the invariants question, PLAN derivation SHALL propose invariants from the EPIC,
mark each "proposed, not confirmed" and put them to the developer before the gate, and SHALL NOT
write "None". A PLAN derived before the template held the section need not gain it
(activity-test-profiles DEC-5, DEC-12; design D-1, D-2, D-51).

#### Scenario: A PLAN whose interview had no invariants answer
- **WHEN** `epic-planning` derives the PLAN of an EPIC shaped before the invariants question existed, which keeps one label in two stores
- **THEN** the section holds the one-label invariant marked "proposed, not confirmed", and it is put to the developer before the gate

#### Scenario: A PLAN with no invariant
- **WHEN** `epic-planning` derives the PLAN of a change for which the interview recorded "None"
- **THEN** the section holds the one line "None" with the reason, not an empty heading

### Requirement: Invariants reach the tester
An invariant left to the adversarial tester SHALL have a test cell that starts with `tester`. Which
properties the tester takes, and when it runs, are the rules of the tester's brief and the stage
loop in `epic-delivery`; `epic-planning` SHALL point to them and SHALL NOT restate them.

#### Scenario: A tester dispatched on an invariant left to it
- **WHEN** the tester is dispatched on a stage whose PLAN holds `INV-1` with a test cell starting with `tester`
- **THEN** the tester's report has a row for `INV-1` naming the test that proves it, new or existing, with its result

#### Scenario: Deriving a PLAN with an invariant left to the tester
- **WHEN** `epic-planning` derives a PLAN after the developer answered "leave it to the tester" for an invariant
- **THEN** the row is not marked proposed, its write-path cell addresses all six kinds, and its test cell starts with `tester`

### Requirement: Where no tester runs, the builder's test is named
Where no tester runs on the stage, the test cell SHALL NOT start with `tester`: it SHALL name the builder's
test or scenario that proves the invariant on each write path; the developer confirmed this on
2026-12-03 (activity-test-profiles DEC-5, DEC-7, DEC-11; design D-24, D-49, D-50).

#### Scenario: A stage without a tester
- **WHEN** `epic-planning` derives the PLAN of an EPIC whose stage changes no code, so no tester runs on it, and the PLAN holds an invariant
- **THEN** the invariant's test cell names the builder's test for each write path and does not start with `tester`

### Requirement: The gate checks every write path
`clarity-gate`'s checklist SHALL ask, within its existing item on placed test cases, that every
row of a PLAN's `## Invariants` section addresses the six write-path kinds and names a test for
each path; a path that cannot break the invariant SHALL be written `none` without a reason. A PLAN
with a row that does not, or with a row still marked "proposed, not confirmed",
SHALL NOT pass the gate, whatever its score.

#### Scenario: A PLAN whose invariant misses a write path
- **WHEN** the gate scores a PLAN whose invariant row lists only rename and replace for a label held in two stores
- **THEN** the gate names the kinds left unaddressed, create among them, and the PLAN does not pass

#### Scenario: A path that cannot break the invariant
- **WHEN** the gate scores a PLAN whose invariant row writes `none` for delete, with no reason
- **THEN** the item passes on that path

#### Scenario: The gate reads a None line
- **WHEN** the gate scores a PLAN whose section holds "None" with a reason
- **THEN** the item passes on that line

### Requirement: No accepted gap waives the write-path item
No accepted-gap decision SHALL waive this item: the
route by which the developer accepts a gap and lets a PLAN proceed below 9 SHALL NOT apply to it,
and the PLAN SHALL be revised until every row passes. The checklist SHALL hold 14 items, item 14
*Necessary* (activity-test-profiles DEC-12; design D-52; issue #143; lean-shaping-planning DEC-5; D-4).

#### Scenario: An accepted gap offered for the item
- **WHEN** the developer offers to accept, by a decision, an invariant row that lists no create path
- **THEN** the gate still does not pass, and the row is revised to address create

### Requirement: EPICs depend on EPICs, never stages on stages
A proposal SHALL name the EPIC it starts after, archived (`Starts after: <id> archived`), or `none`.
No task and no stage SHALL name another EPIC's task or stage: a part that needs another EPIC's output
SHALL be split off as a later EPIC, or the whole EPIC SHALL start after the other is archived. Two
EPICs that edit the same files SHALL both start; the second to land SHALL rebase. The proposal
template SHALL carry the `Starts after:` line (flow-delivery DEC-2, D-1).

#### Scenario: A stage needs another EPIC's stage
- **WHEN** a planner finds that stage 2 needs the output of stage 3 of another open EPIC
- **THEN** it splits stage 2 into a later EPIC that starts after the other is archived, or sets `Starts after:` for the whole EPIC

#### Scenario: Two EPICs share files only
- **WHEN** two EPICs edit the same skill but neither needs the other's output
- **THEN** both start with `Starts after: none`, and the proposal says the second to land rebases

### Requirement: The roadmap records the EPIC order
Where the repository keeps `openspec/roadmap.yaml`, the shaping session SHALL record each EPIC there with its `starts_after`, the
file SHALL be the order of record, and the proposal's line SHALL agree with it (roadmap-spine DEC-2).

#### Scenario: The roadmap records the order
- **WHEN** a shaping session slices an initiative into EPICs in a repository with `openspec/roadmap.yaml`
- **THEN** each EPIC gets an entry with its `starts_after`, and each proposal's `Starts after:` line names the same EPICs

### Requirement: An oversized task is split at planning time
Each task of a PLAN SHALL change at most `task_max_files` files of
`guardrails/assets/session-thresholds.json` (generated files aside), carry one behaviour (one scenario
or one outcome of the EPIC, checked by one acceptance line), and have no HIGH or CRITICAL impact where
the project has a code index. The planner SHALL split a task over any limit before the gate (flow-delivery
DEC-6, D-2).

#### Scenario: A five-file task
- **WHEN** a draft task changes five files
- **THEN** the planner splits it before the gate

#### Scenario: A two-file task with one behaviour
- **WHEN** a draft task changes two files and carries one acceptance line
- **THEN** it stays one task

### Requirement: Planning closes with one decision round
Planning SHALL close with one decision round to the developer holding everything delivery would
otherwise ask: the gate's gaps when below 9, each `RISK-` to accept, the merge policy when the
repository names none, and each external-library choice already known; in the question format of
`epic-delivery`. After it, delivery SHALL ask only what `epic-delivery` allows (flow-delivery DEC-5,
D-3; integrity-guard DEC-1).

#### Scenario: A PLAN passes the gate
- **WHEN** a PLAN passes its clarity gate in a repository that names no merge policy
- **THEN** the planner's closing round asks for the risks to accept and the merge policy, each with a recommendation, and no scenario sign-off

### Requirement: A task carries its impact lines (stage 2)
Where the project has a code index, `epic-planning` SHALL paste each task's impact lines, at most
ten per task, into `tasks.md` at planning; delivery SHALL run no impact (DEC-6, D-6).

#### Scenario: A task that edits a symbol
- **WHEN** a draft task edits the function `offer` and the index reports LOW with one direct caller
- **THEN** the task line carries that result in at most ten lines

#### Scenario: A task that edits only text
- **WHEN** a draft task edits only Markdown and data files
- **THEN** its impact line says no code symbol is edited

### Requirement: A small task is marked (stage 2)
The planner SHALL mark a task that is small enough to share a builder with its neighbours with the
trailing suffix `· small <n>` on its line in `tasks.md`, `n` being its estimated added lines outside
tests and docs, and SHALL leave the riskiest task of a stage unmarked (DEC-5, D-9).

#### Scenario: A one-file wording task
- **WHEN** a draft task changes one section of one skill and adds about 20 lines
- **THEN** its line ends with `· small 20`

#### Scenario: The riskiest task
- **WHEN** a task adds an invariant with a two-step write order
- **THEN** its line carries no `· small <n>` mark

### Requirement: A stage under the small-stage limit merges into a neighbour unless it holds the riskiest task (stage 2)
At planning, two adjacent stages SHALL merge only when their combined added lines outside the
folders of `small_stage.exclude` stay within the workflow file's `small_stage.max_added_lines` and
neither holds the EPIC's riskiest task, so that a merged stage is itself a small stage and never
grows a session. The planner SHALL read the number from the workflow file and add no new key
(DEC-13, D-10).

#### Scenario: Two tiny stages that fit
- **WHEN** two adjacent draft stages add 60 and 70 lines outside tests and docs and neither holds the riskiest task
- **THEN** the planner merges them into one stage of 130 lines

#### Scenario: Two stages that do not fit
- **WHEN** two adjacent draft stages add 90 and 80 lines, 170 in all
- **THEN** they stay two stages

#### Scenario: A tiny stage holding the riskiest task
- **WHEN** a draft stage adds 90 lines and holds the EPIC's riskiest task
- **THEN** it stays a stage of its own

### Requirement: An initiative is shaped and planned on one branch
The EPICs of one initiative SHALL be shaped and planned on one branch, named by
`meaningfy-git-workflow`, that holds spine files only (`openspec/` and the roadmap); the EPICs SHALL
be shaped and planned in one session that the owner compacts between them, or each in a planner
subagent. The branch's pull request SHALL merge, under the repository's merge policy, only when
every EPIC on it that can start has a gated PLAN and the PLANs have been checked together.

#### Scenario: Several EPICs in one initiative
- **WHEN** a lead shapes and plans eight EPICs of one initiative
- **THEN** all eight change folders and the roadmap sit on the initiative's branch, which changes no skill, code or doc other than the roadmap, and one pull request carries them

#### Scenario: An EPIC added after the others were gated
- **WHEN** a ninth EPIC that starts after `none` is added to the branch after the others passed their gates
- **THEN** the pull request does not merge until that PLAN is gated and the check is run again

#### Scenario: An EPIC that starts after another of the initiative
- **WHEN** EPIC `b` of the initiative starts after EPIC `a`, which is not archived
- **THEN** the pull request merges with the gated PLAN of `a` and the proposal of `b` alone

### Requirement: A lone EPIC stays on its own branch
A lone EPIC SHALL be shaped,
planned and delivered on its own branch (initiative-flow DEC-1, DEC-6; X-16; lean-shaping-planning
DEC-2, D-8).

#### Scenario: A lone EPIC
- **WHEN** one EPIC is shaped outside any initiative
- **THEN** its shaping, planning and delivery all sit on its own branch

### Requirement: The main session dispatches what a planner subagent cannot
When planners run as subagents, the main session SHALL dispatch the `plan-attacker` and the
`gate-runner` of each LARGE or larger PLAN, because a subagent cannot start another; the planner
subagent SHALL stop after deriving the PLAN and report that the attack and gate run 1 are pending
(initiative-flow DEC-7).

#### Scenario: A LARGE PLAN from a planner subagent
- **WHEN** a planner subagent finishes a LARGE PLAN
- **THEN** it returns without an attack or a gate run, and the main session dispatches both

### Requirement: The PLANs of an initiative are checked together
Before the initiative's pull request merges, the lead SHALL check every PLAN on the branch for a file
two EPICs edit, a definition two EPICs both create and a skill whose summed edits pass its prose
budget; each clash SHALL be fixed in the PLANs and the check SHALL be logged as one line in the
initiative's record (initiative-flow DEC-8, DEC-9).

#### Scenario: Two EPICs create one schema
- **WHEN** the check finds two PLANs that each create the same schema file
- **THEN** one EPIC owns it, the other cites that EPIC's design, and the record gains the line naming both

#### Scenario: Two EPICs edit one file
- **WHEN** two PLANs edit the same skill and neither needs the other
- **THEN** both proposals say the second to land rebases

### Requirement: A change is validated with the pinned OpenSpec
A planner SHALL validate each change with the repository's pinned OpenSpec version and SHALL NOT
rely on a globally installed `openspec` (initiative-flow DEC-12).

#### Scenario: A delta the global CLI accepts
- **WHEN** a requirement carries SHALL only in its second sentence and a newer global CLI accepts it
- **THEN** the pinned CLI rejects it and the planner moves SHALL into the first sentence before the gate

### Requirement: A change has a size budget by appetite
`proposal.md`, `design.md` and `tasks.md` of an active change SHOULD together stay within a budget read
from the appetite in its `proposal.md`: `TINY` 6 KB, `SMALL` 14 KB, `MEDIUM` 22 KB, `LARGE` 32 KB,
`VERY LARGE` 44 KB (KB = 1024 raw bytes). `inputs/`, `evidence/` and `specs/` SHALL NOT count. The
budgets SHALL be read from `skills/clarity-gate/assets/change-budgets.json`. The budget is a strong
recommendation (rule P-0018): a change over it SHALL say why in its `evidence/decisions-log.md`.

#### Scenario: Files that do not count
- **WHEN** a change holds large files under `inputs/`, `evidence/` and `specs/`
- **THEN** they do not count against its budget

### Requirement: The budget check reads the appetite and notes an overrun
The appetite SHALL be
parsed as the navigator's `appetiteOf` does: the workflow appetite names, longest match first, on the
first paragraph under `## Appetite`. `make lint` SHALL print a note for an active change over its
budget, at every appetite, and SHALL NOT fail on it. It SHALL fail on an
unparseable appetite, and no exempt list SHALL exist.

#### Scenario: A MEDIUM change over budget
- **WHEN** an active `MEDIUM` change has 27 KB in `proposal.md`, `design.md` and `tasks.md` together
- **THEN** `make lint` passes, with a note that names the change, its appetite and the 22 KB budget

#### Scenario: A MEDIUM change within its budget
- **WHEN** an active `MEDIUM` change has 21 KB in `proposal.md`, `design.md` and `tasks.md` together
- **THEN** `make lint` prints no note about its size

#### Scenario: An archived change over budget
- **WHEN** an archived change has a `design.md` of 20 KB
- **THEN** `make lint` passes without a message about it

#### Scenario: An unparseable appetite
- **WHEN** an active change's first paragraph under `## Appetite` names no workflow appetite
- **THEN** `make lint` fails naming the change and the paragraph it could not parse

### Requirement: Pending changes are skipped and tasks cite ids
Changes listed in `openspec/changes/.lean-migration-pending` SHALL be skipped while that file exists; a listed id with no active folder SHALL be ignored. Every task in
`tasks.md` SHALL cite a `D-n` or `DEC-n` id, which the plan lint resolves; a slug anchor
(`design.md#d-n`) SHALL NOT be required.

#### Scenario: A change awaiting migration
- **WHEN** a change is listed in `openspec/changes/.lean-migration-pending` and is over budget
- **THEN** `make lint` skips it

#### Scenario: A task without an id
- **WHEN** a task line in `tasks.md` cites no `D-n` or `DEC-n`
- **THEN** the clarity gate lists it as a gap

### Requirement: The shaped files hold no roadmap, goals, anti-pattern or rabbit-hole section
The `meaningfy` templates SHALL hold no `## Roadmap` in `tasks.md`, no `## Goals / Non-Goals` and no
anti-patterns table in `design.md`, and no `## Rabbit-holes` in `proposal.md`. A trap SHALL sit in its
decision or in the *Keep* line of its task, and a scope trap SHALL be a `RISK-n` under the PLAN's
Risks. The no-gos of the proposal SHALL stay. Archived and open changes SHALL keep their sections.

#### Scenario: A new change from the templates
- **WHEN** a planner creates a change from the `meaningfy` templates
- **THEN** its files hold none of the four sections, and `## No-gos` and `## Risks / Trade-offs` are there

### Requirement: An entry states its problem first
A work shape, a design and a decision SHALL each state first the problem (what is solved and why it
matters), then the choice, alone, then its reasons; the proposal template SHALL ask for the
significance of the problem (the owner, 2026-12-25).

#### Scenario: A decision in the template
- **WHEN** a planner fills a `DEC-n` of the proposal template
- **THEN** the entry reads problem, decision, `Because:`, `So:` in that order

### Requirement: The clarity-gate checklist is small
The checklist `clarity-gate/references/clarity-gate-checklist.md` SHALL hold 14 items, the 6-criterion rubric and the
score reading in at most 4 KB. It SHALL require no number of rows: each error-matrix
row and worked example SHALL name this change's risk, and an empty table SHALL pass with a one-line
reason (lean-shaping-planning DEC-3, DEC-5, DEC-8; D-1, D-2, D-4).

#### Scenario: A TINY PLAN with one row
- **WHEN** a `TINY` PLAN has 1 error-matrix row naming its risk
- **THEN** the gate asks for no more rows

### Requirement: The gate asks whether each part is necessary
The clarity-gate checklist SHALL hold item 14 *Necessary*: every section and row of a PLAN SHALL trace
to a seed, a `DEC-`, a scenario or a failure case, and an untraced one SHALL be a gap that names it.
`plan-attacker` SHALL report a *Surplus* list: each part removable with no failure case lost, quoted
(lean-shaping-planning DEC-4; D-4).

#### Scenario: A row traces to nothing
- **WHEN** the gate reads an error-matrix row that no seed, `DEC-`, scenario or failure case supports
- **THEN** item 14 lists the row as a gap naming it

#### Scenario: A removable row
- **WHEN** `plan-attacker` finds a design section whose removal loses no failure case
- **THEN** its report lists the section, quoted, under *Surplus*

### Requirement: A plan lint runs before gate run 1
`make lint` SHALL run `plan_lint` on each active change not listed as pending, with fenced code
blocks and code spans blanked so lines keep their numbers and HTML comments read, and planning SHALL
run `make lint` before gate run 1. It SHALL fail on five rules, each error naming file, line and
rule: a line matching `^\W*STATUS\b` (banner); `superseded by` in any case; `Amended` or
`As delivered`; a `## Delivery decisions` heading in `design.md`; a `D-n` or `DEC-n` defined nowhere
in the change.

#### Scenario: A status banner
- **WHEN** a shaped file holds the line `STATUS: re-shaped`
- **THEN** `make lint` fails with the file, the line and the rule banner

#### Scenario: A superseded decision
- **WHEN** `proposal.md` holds `DEC-5 (superseded by DEC-18)`
- **THEN** `make lint` fails naming the file, the line and the rule superseded

#### Scenario: An over-budget change
- **WHEN** an active `LARGE` change holds 39 KB in `proposal.md`, `design.md` and `tasks.md`
- **THEN** `make lint` passes, with a note naming the change and the 32 KB budget

#### Scenario: A banner in a comment
- **WHEN** `proposal.md` opens with `<!-- STATUS 2026-12-16: DEFERRED -->`
- **THEN** `make lint` fails with the rule banner

### Requirement: What the plan lint counts as a defined or foreign id
Defined SHALL mean `**DEC-n**` in `proposal.md`, `### D-n` or `**D-n**` in
`design.md`, or the id field of a line of `evidence/decisions-log.md`. An id SHALL be foreign, and
skipped, when it follows the name of an active or archived change with only backticks, spaces or
"design" between, and so SHALL every id joined to a foreign id by `, `, ` and ` or ` to `.

#### Scenario: An unresolved design id
- **WHEN** a task cites `D-9` and `design.md` defines no `D-9`
- **THEN** `make lint` fails naming `tasks.md`, the line and the unresolved id

#### Scenario: A foreign id
- **WHEN** a task reads `` `stage-sessions` DEC-10, D-36 `` and `stage-sessions` is a change
- **THEN** the lint skips both ids

#### Scenario: A superseded decision moved to the log
- **WHEN** `tasks.md` cites `DEC-5` and only `evidence/decisions-log.md` holds a line for `DEC-5`
- **THEN** the id resolves and the lint passes

### Requirement: The plan lint is advisory before it blocks
The check SHALL be advisory until the rules it enforces are in `epic-planning` and `epic-delivery`, then
blocking (lean-shaping-planning DEC-5, DEC-8; D-2, D-3).

#### Scenario: Rules not yet in the skills
- **WHEN** the rules the check enforces are not yet in `epic-planning` and `epic-delivery`
- **THEN** the check is advisory

### Requirement: Shaped files hold the current state only
`proposal.md`, `design.md` and `tasks.md` SHALL hold what is true now. History and delivery decisions
SHALL go to `evidence/decisions-log.md`, which has the headings `## Shaping and planning` and
`## Delivery decisions`; a line is `<date> · <id> · <what changed> · <why>`, and a delivery `D-n` keeps
its undo. A re-shape SHALL rewrite the DEC in place and add a log line (lean-shaping-planning DEC-6;
INV-3; D-5).

#### Scenario: A re-shape
- **WHEN** the owner changes `DEC-5` after the PLAN is gated
- **THEN** `proposal.md` holds the new `DEC-5` and the log gains one line with the date, `DEC-5`, what changed and why

#### Scenario: A delivery decision
- **WHEN** the lead records a `D-n` during building
- **THEN** it is written under `## Delivery decisions` in `evidence/decisions-log.md` with its undo, not in `design.md`

### Requirement: EPIC and PLAN entries follow fixed skeletons
`skills/epic-planning/references/plan-shapes.md` SHALL hold the skeletons, and the templates SHALL
point to it. A work shape SHALL open with Why, then Appetite, so that the bet can be judged from its
first 15 lines, with parents on one line. A DEC SHALL read decision, because, so, with "Not:" only for
an alternative a reviewer would propose. A `D-n` SHALL read `### D-n <title>`, then decision, because,
so.

#### Scenario: A proposal's first lines
- **WHEN** a reader opens a shaped `proposal.md`
- **THEN** Why comes before Appetite and the bet is stated within the first 15 lines

### Requirement: A task entry and the pointer sections
A task SHALL give a verb phrase, `D-n` and `DEC-n`, at most 3 files, steps with the test first,
what must not change, done when and size. What Changes and Impact SHALL be pointers
(lean-shaping-planning DEC-7, DEC-11; D-6).

#### Scenario: A task in the skeleton
- **WHEN** a task is written
- **THEN** it holds a verb phrase, its `D-n` and `DEC-n`, at most 3 files, steps with the test first, what must not change, done when and size

### Requirement: A parked EPIC keeps no PLAN
A parked or deferred change SHALL keep `proposal.md`, `inputs/`, `evidence/` and `specs/`, and SHALL
delete `design.md` and `tasks.md`. It SHALL state under its first line
`**Parked:** <date>. Resumes when <condition>.`; the rest of a deferral note SHALL go to the log. The
PLAN SHALL be re-derived on resume (lean-shaping-planning DEC-9; D-7).

#### Scenario: An EPIC is parked
- **WHEN** the owner defers a change that has a gated PLAN
- **THEN** `design.md` and `tasks.md` are deleted and `proposal.md` holds the `**Parked:**` line

#### Scenario: A parked EPIC resumes
- **WHEN** the condition of the `**Parked:**` line is met
- **THEN** the planner re-derives `design.md` and `tasks.md` from the proposal

### Requirement: Active changes migrate with a fact check
Each change listed in `openspec/changes/.lean-migration-pending` SHALL be rewritten in place to the
current skeletons in one PR per change, with `evidence/fact-checklist.md` and its history in the log;
`specs/` SHALL stay untouched. A held change (another worktree on a branch naming it, uncommitted edits
under its folder, or an open PR touching it) SHALL be skipped and stay listed. A change with every task
checked SHALL be archived through `spec-stewardship` instead.

#### Scenario: A change migrates
- **WHEN** a listed change is not held and has open tasks
- **THEN** one PR rewrites it, adds `evidence/fact-checklist.md`, removes its id from the list, and `tools/migration_facts.py` exits 0

#### Scenario: A held change
- **WHEN** a worktree other than the migration's is on a branch naming the change
- **THEN** the change is skipped and stays in the list

#### Scenario: A fully delivered change
- **WHEN** every task of a listed change is checked
- **THEN** it goes to `spec-stewardship` for archive and is not rewritten

### Requirement: The migration fact check loses no id
`tools/migration_facts.py <id> <base>` SHALL exit 1 when a `DEC-`, `D-`, `RISK-` or `INV-` id, a task
id, a checkbox state or a no-go is lost, and SHALL accept an id defined in the log; for a parked
change it SHALL check the proposal and name the commit that holds the dropped PLAN (lean-shaping-planning
DEC-12; D-9; INV-2).

#### Scenario: A lost id
- **WHEN** a migrated proposal no longer holds `DEC-4` and the log does not either
- **THEN** `tools/migration_facts.py` exits 1 naming `DEC-4`

### Requirement: A success measure names its limits
Before hand-over, `epic-planning` SHALL ask whether each success measure of an EPIC names its inputs, its
baseline and what must not be used to reach it. Only the developer SHALL amend a measure after shaping.
An EPIC without a numeric measure needs no such entry.

#### Scenario: A measure without a baseline
- **WHEN** an EPIC says "the importer handles 95% of files" and names neither the files nor today's share
- **THEN** the planner asks the developer for both before it hands over

### Requirement: The planner runs a portfolio review apart from shaping and planning
The `epic-planner` SHALL run a portfolio review as its own session kind, loading
`epic-portfolio-review` on demand, and SHALL NOT shape, plan or re-shape an EPIC in that session;
when the person asks for subagents, it SHALL hand each cluster's re-shape to one `general-purpose`
subagent and, after it reported, the planning to a fresh one, both briefed from the skill's cluster
brief (epic-portfolio-review DEC-3, DEC-4, DEC-16).

#### Scenario: A review that finds a cluster to merge
- **WHEN** the person opens a session to review the open EPICs and decides to merge a cluster
- **THEN** the planner applies the decision, writes the cluster's hand-over note, and advises a fresh
  shaping session for the main EPIC instead of re-shaping it

#### Scenario: Asked to re-shape in the review session
- **WHEN** the person asks, in a review session not run with subagents, to re-shape the main EPIC now
- **THEN** the planner refuses and names the hand-over note that starts the shaping session

#### Scenario: Asked for subagents
- **WHEN** the person asks for subagents and decides to merge two clusters
- **THEN** the planner dispatches per cluster a shaping then a planning subagent from the cluster
  brief, never one subagent for both, re-shapes nothing
  itself, and keeps `openspec/roadmap.yaml`, `CHANGELOG.md` and the cross-folder renames

### Requirement: A shape names one kind
Every EPIC SHALL name one kind as the first word under `## Kind`: `architecture`, `modelling`,
`development` or `general`. The kinds SHALL be listed once, in the kinds table of `epic-planning`'s
`references/plan-shapes.md`, and the lint SHALL read them from there. A lint check SHALL fail each
active change whose `proposal.md` has no `## Kind`, an empty one, or a first word that is not a
kind; no list SHALL exempt a change; archived changes SHALL be skipped.

#### Scenario: A proposal with no kind fails the lint
- **WHEN** an active change's `proposal.md` has no `## Kind` section, or one with no text
- **THEN** `make lint` reports the change and fails

#### Scenario: An unknown kind fails the lint
- **WHEN** the first word under `## Kind` is `research`
- **THEN** `make lint` reports the unknown kind, lists the known kinds and fails

#### Scenario: Each known kind passes
- **WHEN** the first word under `## Kind` is `architecture`, `modelling`, `development` or `general`,
  bare or in backticks, followed by text or not
- **THEN** the check reports nothing for that change

### Requirement: The readiness check fails a shape with no kind
The EPIC readiness check SHALL
fail a shape with no kind.

#### Scenario: The readiness check refuses a shape with no kind
- **WHEN** the planner runs the EPIC readiness check on a proposal with no kind
- **THEN** the check fails and the planner asks the developer for the kind

### Requirement: A TINY PLAN gets one unscored pass
A `TINY` PLAN SHALL get one unscored pass over the clarity-gate checklist in place of the EPIC
readiness check, the scored run and the gap check, judging what that check judges. Its log line
SHALL be `run 1, <date>, unscored: <held> of 14 items hold, pass|fail`, read by the roadmap as gated
on `pass`; a later change check SHALL write `change check of unscored`. A passed pass SHALL meet any
text that asks for 9/10.

#### Scenario: A TINY PLAN whose items all hold
- **WHEN** the planner finds all 14 items holding on a `TINY` PLAN and logs the line with `pass`
- **THEN** the roadmap shows the EPIC as `gated unscored`, with no readiness check and no score

#### Scenario: A TINY shape with no kind
- **WHEN** the pass reads a `TINY` proposal with no kind
- **THEN** the pass fails and the planner asks the developer for the kind

### Requirement: Each kind says how its work is proven done
The kinds table SHALL give, for each kind, what the PLAN states going in, when the work is done and
who runs it. The `architecture` and `modelling` rows SHALL cite the paragraph of `architecture` and
`conceptual-modelling` that states it; the `development` and `general` rows SHALL state it. A
`general` shape's done-when SHALL be the check its author writes under `## Demo`.

#### Scenario: A modelling shape's proof is found from its kind
- **WHEN** a reader looks up `modelling` in the kinds table
- **THEN** it leads to `conceptual-modelling`'s paragraph naming the competency questions, the domain
  expert's review and `conceptual-modeller`

### Requirement: The shape states its success measure and its demo
Every EPIC SHALL state under `## Success measure` what is measured, from which inputs, against which
baseline, and what must not be used to reach it, and under `## Demo` what the person the work is for
will see or do at acceptance. The EPIC readiness check SHALL judge both; the lint SHALL NOT.

#### Scenario: A measure without a baseline is caught at readiness
- **WHEN** a proposal's success measure names no baseline
- **THEN** the readiness check fails it and the planner asks the developer

### Requirement: A PLAN cites a model invariant instead of restating it
When the project's model states an invariant with an id, a PLAN's `## Invariants` row SHALL cite it
as `<schema name> INV-n`, the schema name being the `name` of the schema file that holds it, and
SHALL NOT restate the rule's text (`model-behaviour` DEC-4).

#### Scenario: A PLAN touches a modelled invariant
- **WHEN** a PLAN's change can break the invariant the `library` schema states as `INV-2`
- **THEN** its invariant row reads `library INV-2` with the paths that can break it, and does not copy the rule

### Requirement: The PLAN is derived and gated while shaping, without scenario sign-off
Deriving and gating the PLAN SHALL be part of the shaping session, in one workflow owned by
`epic-planning`: seeds, EPIC, PLAN, gate. A shaping session SHALL end with the PLAN of each EPIC that
can start gated, in one session at every appetite. At the shape-to-plan boundary and
between EPICs the planner SHALL ask the owner to `/compact`, never compacting itself. The developer
SHALL NOT be asked to sign off the scenarios (R-0033; integrity-guard DEC-1).

#### Scenario: A shaping session ends
- **WHEN** a shaping session finishes an EPIC that starts after `none`
- **THEN** its PLAN is derived and gated; the session does not end "shaped, not planned"

#### Scenario: The proposal is saved
- **WHEN** the planner saves `proposal.md` of change `x`
- **THEN** it asks the owner to `/compact` with the focus line naming `x`, its DEC list and its open questions, and does not compact or reset the session itself

#### Scenario: The second EPIC of an initiative
- **WHEN** EPIC `b` follows EPIC `a`, whose PLAN is gated
- **THEN** the planner asks the owner to `/compact` with a focus line for `b` and continues in the same session

#### Scenario: A reset between EPIC and PLAN
- **WHEN** the owner ends the session before the PLAN is gated
- **THEN** a hand-over note with the standard headings carries the work to the next session

#### Scenario: No scenario sign-off at the gate
- **WHEN** a PLAN passes its clarity gate in shaping
- **THEN** the developer is not asked to sign off its scenarios

#### Scenario: A change half-way through the old split
- **WHEN** a change was shaped under the old split and has an EPIC but no PLAN
- **THEN** the shaping phases derive and gate the PLAN, and delivery does not

#### Scenario: Deltas and gate scale with the appetite
- **WHEN** a `LARGE` EPIC reaches its PLAN
- **THEN** one subagent runs the attack and gate run 1, one writes every delta, and the gap check runs inline on the listed gaps
- **AND** a `SMALL` EPIC at the same point does all of it inline, with no subagent

### Requirement: No PLAN before the EPIC it starts after is archived
The PLAN of an EPIC (`design.md`, `tasks.md` and spec deltas) SHALL be written only once the EPIC its
`Starts after:` line names is archived (P-0017). Until then the change SHALL hold the shaped proposal
and `skip_specs: true` in its `.openspec.yaml`, and the owner, not the roadmap lead, SHALL merge it.

#### Scenario: The predecessor is still open
- **WHEN** a planner has shaped EPIC `b` with `Starts after: a archived` and `a` is not archived
- **THEN** it stops after shaping, and `b` holds no `design.md`, `tasks.md` or spec delta

#### Scenario: The predecessor is archived
- **WHEN** `a` is archived and a planner opens `b`
- **THEN** it removes `skip_specs`, derives the PLAN and gates it

### Requirement: Seed intake runs the fit test
`epic-planning`'s seed intake SHALL run the fit test of `living-specification` on each new
requirement before elicitation and SHALL record its `fit:` line in `inputs/qa.md`; the test's
questions SHALL be cited, not restated (living-specification DEC-4).

#### Scenario: A seed with a new requirement
- **WHEN** a planner takes in a seed that adds an optional field
- **THEN** its `inputs/qa.md` holds a `fit:` line naming question 3 and the identifiers it consulted before the first question round

### Requirement: The need test is answered before an EPIC is written
Seed intake SHALL run the need test of `living-specification` from the repository itself and SHALL
record its `need:` line in `inputs/qa.md`. "Already implemented" or "not needed" SHALL end or cut
the EPIC. The proposal SHALL name what it extends, with its path, and each task SHALL carry a
`Reuses:` line or `new, because`. The plan attack and the gate SHALL treat a missing line as a gap.

#### Scenario: The seed asks for what exists
- **WHEN** a planner finds the seed's behaviour already implemented in the repository
- **THEN** `inputs/qa.md` holds a `need:` line with the path, and no EPIC is written for that part

#### Scenario: A task adds new code
- **WHEN** a task of the PLAN reuses nothing
- **THEN** its `Reuses:` line reads `new, because` with a reason, and the builder's report names the new code

### Requirement: Each invariant names its kind and its home
Each row of a PLAN's `## Invariants` section SHALL carry a *Kind* cell, `state` or `history`, and a
*Home* cell: the aggregate the invariant belongs to, and the model validator, contract or test that
carries it. How a home is chosen SHALL be `design-by-contract`'s rule, which `epic-planning` cites
and does not restate. Both `design.md` template copies, the `project-setup` one and the repository's
own spine schema, SHALL hold the two cells and stay identical.

#### Scenario: An invariant that spans two aggregates
- **WHEN** `epic-planning` derives a PLAN whose invariant keeps one label the same in two stores
- **THEN** its Home cell names a service postcondition or an event, not a model validator, and its Kind cell reads `state`

#### Scenario: A status that only moves forward
- **WHEN** a PLAN holds an invariant that an order's status never moves back
- **THEN** its Kind cell reads `history`, and its Home cell names a postcondition over the old value and a stateful property

### Requirement: The gate fails a row without kind and home
`clarity-gate`'s item on placed test cases SHALL fail a row without both cells. The edit to `epic-planning` SHALL NOT make its prose
larger (contracts-in-code DEC-8; owner decision 10).

#### Scenario: A row without a home
- **WHEN** the gate scores a PLAN whose invariant row has no Home cell
- **THEN** the item on placed test cases fails and the PLAN does not pass
