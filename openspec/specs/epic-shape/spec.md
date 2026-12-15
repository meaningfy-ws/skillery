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
"altitude", "bet", "Shape-Up" or lists of acronyms; their files and headings SHALL stay as they are (DEC-12),
except that the `design` template gains the one heading `## Invariants` (activity-test-profiles DEC-5).
`epic-planning` SHALL have no second EPIC template (DEC-13).

#### Scenario: The parent citation is asked for in plain words
- **WHEN** a reader opens the `design` or `tasks` template
- **THEN** it asks them to name the EPIC the plan derives from, without the term "golden thread"

#### Scenario: Headings are unchanged
- **WHEN** the rewritten proposal template is compared with the previous one
- **THEN** its `##` headings are identical

#### Scenario: The design template's one new heading
- **WHEN** the design template is compared with the one before activity-test-profiles
- **THEN** its `##` headings are identical except for `## Invariants`, placed before `## Error matrix`

### Requirement: Planning effort follows the appetite
A PLAN's depth SHALL follow its appetite. At every appetite, and on any re-gate, the clarity gate
SHALL run at most twice, the second run reading only the gaps the first listed. Gaps left
after the second run SHALL go to the developer as one question round, and a gap the developer
accepts SHALL be recorded as a `DEC-` in `design.md`, the one case where a PLAN proceeds below
9/10 (lean-delivery DEC-2). Elicitation SHALL ask its questions in rounds, capped per EPIC by appetite: `TINY`
and `SMALL` at most 2, `MEDIUM` at most 3, `LARGE` and above at most 4; a round's answers SHALL
be confirmed inside the next round, never in a round of their own. The
`epic-planner` SHALL NOT preload `stream-coding` (lean-delivery DEC-6, DEC-7; D-8, DEC-16).

#### Scenario: A SMALL PLAN at 8.6 after two runs
- **WHEN** a SMALL PLAN scores 8.6 on its second clarity-gate run
- **THEN** the remaining gaps go to the developer in one round, and no third revision runs

#### Scenario: A LARGE PLAN at 8.8 after two runs
- **WHEN** a LARGE PLAN scores 8.8 on its second clarity-gate run
- **THEN** the remaining gaps go to the developer in one round, and no third run is made

#### Scenario: A re-gate
- **WHEN** a gated PLAN is changed and gated again
- **THEN** the gate runs at most twice for that re-gate, and its second run reads only the gaps the first listed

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

### Requirement: The PLAN is derived and gated while shaping
Deriving and gating the PLAN SHALL be part of the shaping session, in one workflow owned by
`epic-planning`: seeds, EPIC, PLAN, gate. A shaping session SHALL end with each EPIC's PLAN gated,
not "shaped, not planned". Once `proposal.md` is saved the planner SHALL compact the session;
between EPIC and PLAN the session MAY instead be reset with a hand-over note on `epic-delivery`'s
template. Each later EPIC of an initiative SHALL start in a fresh session from the hand-over note.
Scenario sign-off SHALL happen at the PLAN gate, now in shaping.
At `TINY` to `MEDIUM` the planner SHALL write the spec deltas, run the attack and run the gate
inline; at `LARGE` and above it SHALL send one subagent for the attack and gate run 1 and one for
all deltas, and gate run 2 SHALL run inline on the listed gaps. A change shaped under
the old split and half-way through SHALL be read by the same phases (lean-delivery DEC-19 and D-17; D-8, DEC-3, DEC-4).

#### Scenario: A shaping session ends
- **WHEN** a shaping session finishes an EPIC
- **THEN** its PLAN is derived and gated; the session does not end "shaped, not planned"

#### Scenario: A reset between EPIC and PLAN
- **WHEN** the session is reset after the EPIC and before the PLAN
- **THEN** a hand-over note with the standard headings carries the work to the fresh session

#### Scenario: Scenarios are signed off at the gate
- **WHEN** a PLAN passes its clarity gate in shaping
- **THEN** the developer signs off its scenarios at that gate, and delivery does not ask again unless a scenario changes

#### Scenario: A change half-way through the old split
- **WHEN** a change was shaped under the old split and has an EPIC but no PLAN
- **THEN** the shaping phases derive and gate the PLAN, and delivery does not

#### Scenario: The proposal is saved
- **WHEN** the planner saves `proposal.md` of change `x`
- **THEN** it compacts before deriving `design.md`, keeping the DEC- list and the open questions

#### Scenario: The second EPIC of an initiative
- **WHEN** EPIC `b` follows EPIC `a`, whose PLAN is gated
- **THEN** `b` starts in a fresh session from the hand-over note, not in `a`'s session

#### Scenario: Deltas and gate scale with the appetite
- **WHEN** a `LARGE` EPIC reaches its PLAN
- **THEN** one subagent runs the attack and gate run 1, one writes every delta, and gate run 2 runs inline on the listed gaps
- **AND** a `SMALL` EPIC at the same point does all of it inline, with no subagent

### Requirement: A PLAN has a size budget by appetite
`design.md` of an active change SHALL stay within a budget read from the appetite in its
`proposal.md`: `TINY` 4 KB, `SMALL` 8 KB, `MEDIUM` 12 KB, `LARGE` 16 KB, `VERY LARGE` 24 KB
(KB = 1024 raw bytes, as `repo_lint` measures prose). The appetite SHALL be parsed as the
navigator's `appetiteOf` does: the workflow appetite names, longest match first, on the first paragraph
under `## Appetite`. `make lint` SHALL fail on a non-exempt active change over budget or with an
unparseable appetite; exempt: archived changes and those in an allowlist file of the changes active
when the check lands. Every task in `tasks.md` SHALL cite a design anchor
(`design.md#d-n`). The checklist `clarity-gate/references/clarity-gate-checklist.md` SHALL hold the
13 items, the 6-criterion rubric and the score reading in at most 4 KB, with minimums per appetite:
anti-pattern rows `TINY` 2, `SMALL` 3, `MEDIUM` 4, `LARGE` 5; error-matrix rows the same; worked
examples 1, 1, 2, 3 (D-9, DEC-9).

#### Scenario: A MEDIUM design over budget
- **WHEN** an active `MEDIUM` change has a `design.md` of 13 KB
- **THEN** `make lint` fails and names the change, its appetite and the 12 KB budget

#### Scenario: An archived design over budget
- **WHEN** an archived change, or one in the allowlist, has a `design.md` of 20 KB
- **THEN** `make lint` passes without a message about it

#### Scenario: An unparseable appetite
- **WHEN** a non-exempt active change's first paragraph under `## Appetite` names no workflow appetite
- **THEN** `make lint` fails naming the change and the paragraph it could not parse

#### Scenario: A task without an anchor
- **WHEN** a task line in `tasks.md` names no `design.md#d-n`
- **THEN** the clarity gate lists it as a gap

#### Scenario: A TINY PLAN meets the minimums
- **WHEN** a `TINY` PLAN has 2 anti-pattern rows, 2 error-matrix rows and 1 worked example
- **THEN** the minimums are met and the gate asks for no more rows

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
kind's paths or "none". The test cell SHALL name one test per path, an example per path or one
property over the listed paths, never both. The section SHALL NOT be empty. Where the interview
holds no answer to the invariants question, PLAN derivation SHALL propose invariants from the EPIC,
mark each "proposed, not confirmed" and put them to the developer before the gate, and SHALL NOT
write "None". A PLAN derived before the template held the section need not gain it
(activity-test-profiles DEC-5, DEC-12; design D-1, D-2, D-51).

#### Scenario: A write path left out
- **WHEN** `epic-planning` derives the PLAN of an EPIC that keeps one label in two stores and offers create, rename and replace
- **THEN** the PLAN ties create to both stores, because the write-path cell must address create, update, replace, delete, bulk or import and internal

#### Scenario: A PLAN whose interview had no invariants answer
- **WHEN** `epic-planning` derives the PLAN of an EPIC shaped before the invariants question existed, which keeps one label in two stores
- **THEN** the section holds the one-label invariant marked "proposed, not confirmed", and it is put to the developer before the gate

#### Scenario: A PLAN with no invariant
- **WHEN** `epic-planning` derives the PLAN of a change for which the interview recorded "None"
- **THEN** the section holds the one line "None" with the reason, not an empty heading

### Requirement: Invariants reach the tester
An invariant left to the adversarial tester SHALL have a test cell that starts with `tester`. Which
properties the tester takes, and when it runs, are the rules of the tester's brief and the stage
loop in `epic-delivery`; `epic-planning` SHALL point to them and SHALL NOT restate them. Where no
tester runs on the stage, the test cell SHALL NOT start with `tester`: it SHALL name the builder's
test or scenario that proves the invariant on each write path; the developer confirmed this on
2026-12-03 (activity-test-profiles DEC-5, DEC-7, DEC-11; design D-24, D-49, D-50).

#### Scenario: A tester dispatched on an invariant left to it
- **WHEN** the tester is dispatched on a stage whose PLAN holds `INV-1` with a test cell starting with `tester`
- **THEN** the tester's report has a row for `INV-1` naming the test that proves it, new or existing, with its result

#### Scenario: A stage without a tester
- **WHEN** `epic-planning` derives the PLAN of an EPIC whose stage changes no code, so no tester runs on it, and the PLAN holds an invariant
- **THEN** the invariant's test cell names the builder's test for each write path and does not start with `tester`

#### Scenario: Deriving a PLAN with an invariant left to the tester
- **WHEN** `epic-planning` derives a PLAN after the developer answered "leave it to the tester" for an invariant
- **THEN** the row is not marked proposed, its write-path cell addresses all six kinds, and its test cell starts with `tester`

### Requirement: The gate checks every write path
`clarity-gate`'s checklist SHALL ask, within its existing item on placed test cases, that every
row of a PLAN's `## Invariants` section addresses the six write-path kinds and names a test for
each path; a PLAN with a row that does not, or with a row still marked "proposed, not confirmed",
SHALL NOT pass the gate, whatever its score. No accepted-gap decision SHALL waive this item: the
route by which the developer accepts a gap and lets a PLAN proceed below 9 SHALL NOT apply to it,
and the PLAN SHALL be revised until every row passes. The checklist SHALL keep its 13 items
(activity-test-profiles DEC-12; design D-52; issue #143).

#### Scenario: A PLAN whose invariant misses a write path
- **WHEN** the gate scores a PLAN whose invariant row lists only rename and replace for a label held in two stores
- **THEN** the gate names the kinds left unaddressed, create among them, and the PLAN does not pass

#### Scenario: An accepted gap offered for the item
- **WHEN** the developer offers to accept, by a decision, an invariant row that lists no create path
- **THEN** the gate still does not pass, and the row is revised to address create

#### Scenario: The gate reads a None line
- **WHEN** the gate scores a PLAN whose section holds "None" with a reason
- **THEN** the item passes on that line

### Requirement: EPICs depend on EPICs, never stages on stages
A proposal SHALL name the EPIC it starts after, archived (`Starts after: <id> archived`), or `none`.
No task and no stage SHALL name another EPIC's task or stage: a part that needs another EPIC's output
SHALL be split off as a later EPIC, or the whole EPIC SHALL start after the other is archived. Two
EPICs that edit the same files SHALL both start; the second to land SHALL rebase. The proposal
template SHALL carry the `Starts after:` line (flow-delivery DEC-2, D-1). Where the repository keeps
`openspec/roadmap.yaml`, the shaping session SHALL record each EPIC there with its `starts_after`, the
file SHALL be the order of record, and the proposal's line SHALL agree with it (roadmap-spine DEC-2).

#### Scenario: A stage needs another EPIC's stage
- **WHEN** a planner finds that stage 2 needs the output of stage 3 of another open EPIC
- **THEN** it splits stage 2 into a later EPIC that starts after the other is archived, or sets `Starts after:` for the whole EPIC

#### Scenario: Two EPICs share files only
- **WHEN** two EPICs edit the same skill but neither needs the other's output
- **THEN** both start with `Starts after: none`, and the proposal says the second to land rebases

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
otherwise ask: the gate's gaps when below 9, the scenario sign-off, each `RISK-` to accept, the merge
policy when the repository names none, and each external-library choice already known; in the
question format of `epic-delivery`. After it, delivery SHALL ask only what `epic-delivery` allows
(flow-delivery DEC-5, D-3).

#### Scenario: A PLAN passes the gate
- **WHEN** a PLAN passes its clarity gate in a repository that names no merge policy
- **THEN** the planner's closing round asks for the scenario sign-off, the risks to accept and the merge policy, each with a recommendation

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
`meaningfy-git-workflow`, that holds spine files only (`openspec/` and the roadmap); each EPIC SHALL still be shaped and planned in
its own fresh session or planner subagent. The branch's pull request SHALL merge, under the
repository's merge policy, only when every PLAN on it is gated and the PLANs have been checked
together. A lone EPIC SHALL be shaped, planned and delivered on its own branch (initiative-flow
DEC-1, DEC-6; X-16).

#### Scenario: Several EPICs in one initiative
- **WHEN** a lead shapes and plans eight EPICs of one initiative
- **THEN** all eight change folders and the roadmap sit on the initiative's branch, which changes no skill, code or doc other than the roadmap, and one pull request carries them

#### Scenario: An EPIC added after the others were gated
- **WHEN** a ninth EPIC is added to the branch after the others passed their gates
- **THEN** the pull request does not merge until that PLAN is gated and the check is run again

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

