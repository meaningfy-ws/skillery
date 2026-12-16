## MODIFIED Requirements

### Requirement: The PLAN is derived and gated while shaping
Deriving and gating the PLAN SHALL be part of the shaping session, in one workflow owned by
`epic-planning`: seeds, EPIC, PLAN, gate. A shaping session SHALL end with each EPIC's PLAN gated,
not "shaped, not planned". Shaping and planning SHALL run in one session at every appetite. At the
shape-to-plan boundary, and between the EPICs of an initiative, the planner SHALL ask the owner to
`/compact` with the focus line `Focus: <id>: DEC-1..n, open questions; next: <phase>`, and SHALL NOT
compact or reset the session itself. A hand-over note on `epic-delivery`'s template SHALL be written
only when the owner leaves.
Scenario sign-off SHALL happen at the PLAN gate, now in shaping.
At `TINY` to `MEDIUM` the planner SHALL write the spec deltas, run the attack and run the gate
inline; at `LARGE` and above it SHALL send one subagent for the attack and gate run 1 and one for
all deltas, and gate run 2 SHALL run inline on the listed gaps. A change shaped under
the old split and half-way through SHALL be read by the same phases (lean-delivery DEC-19 and D-17; D-8, DEC-3, DEC-4; lean-shaping-planning DEC-2; D-8).

#### Scenario: A shaping session ends
- **WHEN** a shaping session finishes an EPIC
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

#### Scenario: Scenarios are signed off at the gate
- **WHEN** a PLAN passes its clarity gate in shaping
- **THEN** the developer signs off its scenarios at that gate, and delivery does not ask again unless a scenario changes

#### Scenario: A change half-way through the old split
- **WHEN** a change was shaped under the old split and has an EPIC but no PLAN
- **THEN** the shaping phases derive and gate the PLAN, and delivery does not

#### Scenario: Deltas and gate scale with the appetite
- **WHEN** a `LARGE` EPIC reaches its PLAN
- **THEN** one subagent runs the attack and gate run 1, one writes every delta, and gate run 2 runs inline on the listed gaps
- **AND** a `SMALL` EPIC at the same point does all of it inline, with no subagent

### Requirement: An initiative is shaped and planned on one branch
The EPICs of one initiative SHALL be shaped and planned on one branch, named by
`meaningfy-git-workflow`, that holds spine files only (`openspec/` and the roadmap); the EPICs SHALL
be shaped and planned in one session that the owner compacts between them, or each in a planner
subagent. The branch's pull request SHALL merge, under the repository's merge policy, only when
every PLAN on it is gated and the PLANs have been checked together. A lone EPIC SHALL be shaped,
planned and delivered on its own branch (initiative-flow DEC-1, DEC-6; X-16; lean-shaping-planning
DEC-2, D-8).

#### Scenario: Several EPICs in one initiative
- **WHEN** a lead shapes and plans eight EPICs of one initiative
- **THEN** all eight change folders and the roadmap sit on the initiative's branch, which changes no skill, code or doc other than the roadmap, and one pull request carries them

#### Scenario: An EPIC added after the others were gated
- **WHEN** a ninth EPIC is added to the branch after the others passed their gates
- **THEN** the pull request does not merge until that PLAN is gated and the check is run again

#### Scenario: A lone EPIC
- **WHEN** one EPIC is shaped outside any initiative
- **THEN** its shaping, planning and delivery all sit on its own branch

## ADDED Requirements

### Requirement: A change has a size budget by appetite
`proposal.md`, `design.md` and `tasks.md` of an active change SHALL together stay within a budget read
from the appetite in its `proposal.md`: `TINY` 6 KB, `SMALL` 14 KB, `MEDIUM` 22 KB, `LARGE` 32 KB,
`VERY LARGE` 44 KB (KB = 1024 raw bytes). `inputs/`, `evidence/` and `specs/` SHALL NOT count. The
budgets SHALL be read from `skills/clarity-gate/assets/change-budgets.json`. The appetite SHALL be
parsed as the navigator's `appetiteOf` does: the workflow appetite names, longest match first, on the
first paragraph under `## Appetite`. `make lint` SHALL fail on an active change over budget or with an
unparseable appetite, and no exempt list SHALL exist. Changes listed in
`openspec/changes/.lean-migration-pending` SHALL be skipped while that file exists; a listed id with no active folder SHALL be ignored. Every task in
`tasks.md` SHALL cite a `D-n` or `DEC-n` id, which the plan lint resolves; a slug anchor
(`design.md#d-n`) SHALL NOT be required. The checklist
`clarity-gate/references/clarity-gate-checklist.md` SHALL hold 14 items, the 6-criterion rubric and the
score reading in at most 4 KB. Its minimums SHALL be rows by appetite (anti-pattern rows `TINY` 2,
`SMALL` 3, `MEDIUM` 4, `LARGE` 5; error-matrix rows the same; worked examples 1, 1, 2, 3), each row
naming this change's risk; fewer rows SHALL pass with a one-line reason (lean-shaping-planning DEC-3,
DEC-5, DEC-8; D-1, D-2, D-4).

#### Scenario: A MEDIUM change over budget
- **WHEN** an active `MEDIUM` change has 23 KB in `proposal.md`, `design.md` and `tasks.md` together
- **THEN** `make lint` fails and names the change, its appetite and the 22 KB budget

#### Scenario: An archived change over budget
- **WHEN** an archived change has a `design.md` of 20 KB
- **THEN** `make lint` passes without a message about it

#### Scenario: A change awaiting migration
- **WHEN** a change is listed in `openspec/changes/.lean-migration-pending` and is over budget
- **THEN** `make lint` skips it

#### Scenario: An unparseable appetite
- **WHEN** an active change's first paragraph under `## Appetite` names no workflow appetite
- **THEN** `make lint` fails naming the change and the paragraph it could not parse

#### Scenario: A task without an id
- **WHEN** a task line in `tasks.md` cites no `D-n` or `DEC-n`
- **THEN** the clarity gate lists it as a gap

#### Scenario: A TINY PLAN with fewer rows and a reason
- **WHEN** a `TINY` PLAN has 1 anti-pattern row and 1 error-matrix row, and a one-line reason under the table
- **THEN** the gate asks for no more rows

## MODIFIED Requirements

### Requirement: The gate checks every write path
`clarity-gate`'s checklist SHALL ask, within its existing item on placed test cases, that every
row of a PLAN's `## Invariants` section addresses the six write-path kinds and names a test for
each path; a path that cannot break the invariant SHALL be written `none` without a reason. A PLAN
with a row that does not, or with a row still marked "proposed, not confirmed",
SHALL NOT pass the gate, whatever its score. No accepted-gap decision SHALL waive this item: the
route by which the developer accepts a gap and lets a PLAN proceed below 9 SHALL NOT apply to it,
and the PLAN SHALL be revised until every row passes. The checklist SHALL hold 14 items, item 14
*Necessary* (activity-test-profiles DEC-12; design D-52; issue #143; lean-shaping-planning DEC-5; D-4).

#### Scenario: A PLAN whose invariant misses a write path
- **WHEN** the gate scores a PLAN whose invariant row lists only rename and replace for a label held in two stores
- **THEN** the gate names the kinds left unaddressed, create among them, and the PLAN does not pass

#### Scenario: A path that cannot break the invariant
- **WHEN** the gate scores a PLAN whose invariant row writes `none` for delete, with no reason
- **THEN** the item passes on that path

#### Scenario: An accepted gap offered for the item
- **WHEN** the developer offers to accept, by a decision, an invariant row that lists no create path
- **THEN** the gate still does not pass, and the row is revised to address create

#### Scenario: The gate reads a None line
- **WHEN** the gate scores a PLAN whose section holds "None" with a reason
- **THEN** the item passes on that line

## ADDED Requirements

### Requirement: The gate asks whether each part is necessary
The clarity-gate checklist SHALL hold item 14 *Necessary*: every section and row of a PLAN SHALL trace
to a seed, a `DEC-`, a scenario or a failure case, and an untraced one SHALL be a gap that names it.
`plan-attacker` SHALL report a *Surplus* list: each part removable with no failure case lost, quoted
(lean-shaping-planning DEC-4; D-4).

#### Scenario: A row traces to nothing
- **WHEN** the gate reads an anti-pattern row that no seed, `DEC-`, scenario or failure case supports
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
in the change. Defined SHALL mean `**DEC-n**` in `proposal.md`, `### D-n` or `**D-n**` in
`design.md`, or the id field of a line of `evidence/decisions-log.md`. An id SHALL be foreign, and
skipped, when it follows the name of an active or archived change with only backticks, spaces or
"design" between, and so SHALL every id joined to a foreign id by `, `, ` and ` or ` to `. The check
SHALL be advisory until the rules it enforces are in `epic-planning` and `epic-delivery`, then
blocking (lean-shaping-planning DEC-5, DEC-8; D-2, D-3).

#### Scenario: A status banner
- **WHEN** a shaped file holds the line `STATUS: re-shaped`
- **THEN** `make lint` fails with the file, the line and the rule banner

#### Scenario: A superseded decision
- **WHEN** `proposal.md` holds `DEC-5 (superseded by DEC-18)`
- **THEN** `make lint` fails naming the file, the line and the rule superseded

#### Scenario: An unresolved design id
- **WHEN** a task cites `D-9` and `design.md` defines no `D-9`
- **THEN** `make lint` fails naming `tasks.md`, the line and the unresolved id

#### Scenario: An over-budget change
- **WHEN** an active `LARGE` change holds 33 KB in `proposal.md`, `design.md` and `tasks.md`
- **THEN** `make lint` fails naming the change and the 32 KB budget

#### Scenario: A foreign id
- **WHEN** a task reads `` `stage-sessions` DEC-10, D-36 `` and `stage-sessions` is a change
- **THEN** the lint skips both ids

#### Scenario: A banner in a comment
- **WHEN** `proposal.md` opens with `<!-- STATUS 2026-12-16: DEFERRED -->`
- **THEN** `make lint` fails with the rule banner

#### Scenario: A superseded decision moved to the log
- **WHEN** `tasks.md` cites `DEC-5` and only `evidence/decisions-log.md` holds a line for `DEC-5`
- **THEN** the id resolves and the lint passes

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
so. A task SHALL give a verb phrase, `D-n` and `DEC-n`, at most 3 files, steps with the test first,
what must not change, done when and size. What Changes and Impact SHALL be pointers
(lean-shaping-planning DEC-7, DEC-11; D-6).

#### Scenario: A proposal's first lines
- **WHEN** a reader opens a shaped `proposal.md`
- **THEN** Why comes before Appetite and the bet is stated within the first 15 lines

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
`tools/migration_facts.py <id> <base>` SHALL exit 1 when a `DEC-`, `D-`, `RISK-` or `INV-` id, a task
id, a checkbox state or a no-go is lost, and SHALL accept an id defined in the log; for a parked
change it SHALL check the proposal and name the commit that holds the dropped PLAN (lean-shaping-planning
DEC-12; D-9; INV-2).

#### Scenario: A change migrates
- **WHEN** a listed change is not held and has open tasks
- **THEN** one PR rewrites it, adds `evidence/fact-checklist.md`, removes its id from the list, and `tools/migration_facts.py` exits 0

#### Scenario: A lost id
- **WHEN** a migrated proposal no longer holds `DEC-4` and the log does not either
- **THEN** `tools/migration_facts.py` exits 1 naming `DEC-4`

#### Scenario: A held change
- **WHEN** a worktree other than the migration's is on a branch naming the change
- **THEN** the change is skipped and stays in the list

#### Scenario: A fully delivered change
- **WHEN** every task of a listed change is checked
- **THEN** it goes to `spec-stewardship` for archive and is not rewritten

## REMOVED Requirements

### Requirement: A PLAN has a size budget by appetite
**Reason**: the budget covers `proposal.md`, `design.md` and `tasks.md` together, and no exempt list
exists; the new requirement "A change has a size budget by appetite" replaces it, and its scenarios
are rewritten there (lean-shaping-planning DEC-3, D-1).
**Migration**: read "A change has a size budget by appetite".
