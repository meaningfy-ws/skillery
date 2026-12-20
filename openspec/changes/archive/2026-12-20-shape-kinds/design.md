> Derives from: the EPIC `shape-kinds` in proposal.md

## Records touched

`epic-shape` spec (requirement "The EPIC and PLAN templates speak plain language"); `inputs/qa.md`
F-1 to F-7; seed MA 8 and MA 9; `repo_lint` checks `change_budget`, `plan_lint`, `prose_budget`.

## Context

The template source is `skills/project-setup/assets/openspec-schema/meaningfy/` (DEC-2). OpenSpec
1.4.1 cannot require a section (F-2), so `repo_lint` enforces the kind. Headroom: `epic-planning`
2 bytes, `architecture` 10, `conceptual-modelling` 11,704 (F-4); DEC-6 makes each net zero or less.
No description changes, so no trigger probe; the readiness scenarios are `@manual` in
`tests/features/shape-kinds.feature`. No existing test moves or is rewritten.

**Goals:** the four template sections, the kinds table, the two skill paragraphs, the kind check.
**Non-Goals:** the proposal's No-gos; MA 2 to MA 4 and tier facts in any row.

## Decisions

### D-1 The kinds table
`references/plan-shapes.md` gains `## Kinds`, after `## Skeletons`, one row per kind, columns *Kind*
(the name in backticks) · *The PLAN states going in* · *Done when* · *Runs it*:
- `architecture`: both middle cells "`architecture`, *The architecture shape*"; runs it: `system-architect`.
- `modelling`: both middle cells "`conceptual-modelling`, *The modelling shape*"; runs it: `conceptual-modeller`.
- `development`: going in "the use case ids and scenarios, the model version and contracts used, the
  invariants and the error matrix"; done when "the gates pass, each scenario traces to a test, the
  acceptance demo is accepted"; runs it "`epic-planner`, then the delivery team".
- `general`: going in "what it reads, under *Records touched*, or none"; done when "the check the
  author writes under *Demo*, one someone can run or observe"; runs it "the agent whose activity
  fits, or the main session".
Under the table, one line: "One kind per shape: work that needs a decision, a model change and code
is three shapes linked by `Starts after:`." Because: DEC-1, DEC-4. So: the table is the only list of
kind names (INV-1).

### D-2 The two skill paragraphs
`skills/architecture/SKILL.md#rules` gains, after **Presenting a decision**: "**The architecture shape.** A shape
of kind `architecture` (`epic-planning`) answers its drivers with decisions. Its PLAN states going in
the drivers with their numbers, the decisions to take as questions, the use cases in scope and the
constraints. It produces drivers, use cases, contracts, ADRs with their Confirmation, walkthrough
evidence and spike results, never production code. It is done when the walkthrough passes every use
case step and every driver has a decision with its Confirmation; the developer validates it at the
walkthrough; `system-architect` runs it."
`skills/conceptual-modelling/SKILL.md#rules` gains, after **Generation is deterministic**: "**The modelling
shape.** A shape of kind `modelling` (`epic-planning`) changes the model so it answers the domain's
questions. Its PLAN states going in the competency questions and who agreed their answers, the source
texts and vocabularies, the aggregates in scope and the consumers a breaking change would reach. It
produces the model change, the regenerated artefacts, example instances and competency-question
tests, never hand-written code. It is done when `make generate-models` is clean, the competency
questions give the agreed answers and the domain expert's review is in `evidence/`; the domain
expert validates it; `conceptual-modeller` runs it."
Because: DEC-4. So: wording may tighten, content may not grow.

### D-3 The offsets
Each touched skill's `SKILL.md` plus every file under `references/`, in bytes (`cat … | wc -c`),
after the change is at most its size before (DEC-6). Cuts, in this order, until met; each removes a
restatement whose fact stays in the named place:
- `epic-planning`: `references/golden-thread.md` "Note: EPIC vs change" (said by `SKILL.md`'s
  opening); the hand-over row on success measures (now step 5); step 4's "Once saved, ask the owner
  to `/compact`, then derive the PLAN." (said under **One session**); the *Work shape* skeleton
  bullet shortened to what the template does not say; the golden-thread status note cut to its
  first sentence and "We refine it once the architecture documentation standard is fully shaped".
- `architecture`: the parentheses in **Related** that repeat **This skill owns** or **It does not
  own** (`conceptual-modelling`, `linkml-engineering`), and `epic-planning`'s, now said by D-2.
- `conceptual-modelling`: the sentence "Code layering and the consumption…" (said in **Generation
  is deterministic**); **Related** names already in **Reuses** or **Delegates**; the Quick Start's
  *Output* line.
Because: owner rule for all three EPICs. So: a builder short of bytes after the list stops (error
matrix), never adds an `over_budget` entry.

### D-4 The templates
`templates/proposal.md`: `## Kind` after `## Appetite`, comment "One kind, as the first word: see
the kinds table in the epic-planning skill's references/plan-shapes.md. It decides what the plan
holds and how the work is proven done."; `## Success measure` and `## Demo` after `## Solution
outline`, comments "What is measured, from which inputs, against which baseline, and what must not
be used to reach it." and "What the person this work is for will see or do at acceptance, in one or
two sentences.". `templates/design.md`: `## Records touched` first after the derives-from line,
comment "The identifiers this work reads (use cases, ADRs, model classes, contracts, specs), cited,
never restated; or none.". `schema.yaml`: the proposal instruction names Kind after Appetite and
Success measure and Demo after the outline; the design instruction says it opens with Records
touched. No comment lists the kinds (INV-1). Because: DEC-2, DEC-5.

### D-5 The kind check
`shape_kind(repo)` in `tools/repo_lint/checks/plan_shape.py`, registered in `registry.yaml` as
`shape_kind`, requirement C4, level blocking. It reads the kinds from the first cell of each body row
(header and `|---|` rows skipped) of the table under `## Kinds` in
`skills/epic-planning/references/plan-shapes.md`, backticks stripped. For each active change with a
`proposal.md` (archive skipped): find the line `## Kind` (trailing spaces allowed); in the text up to
the next `## `, remove `<!-- … -->` comments, even over several lines; the first word of the first
non-blank line, with `` ` ``, `*` and a trailing `.`, `:` or `,` stripped and lowercased, must be a kind. One
finding per change, at `openspec/changes/<id>/proposal.md` with the heading's line or none. Because:
DEC-3. So: standard library only, the `CheckResult` and `Finding` of `plan_shape`.

### D-6 The open changes' kinds
At landing each active proposal without `## Kind` gets one after `## Appetite`, the bare word
only: `commercial-portfolio` general (skills for selling), `roadmap-dates` development (tool code),
`live-conversation` and `model-behaviour` already carry general. Any other active change without a
kind at stage 2's start gets one by the same rule (general for skills, docs or the method;
development for tool code), logged as a delivery D-n. `roadmap-dates` has 7 bytes of change budget
left: its history clause "`branch-discipline` was merged into `roadmap-lead`." is cut to make room
(owner, closing round). Because: DEC-3. So: no change folder fails `change_budget` or `shape_kind`.

## Algorithm / approach

Worked example, the check: `## Kind` then `` `modelling`: a model change `` passes;
`## Kind` then `<!-- One kind… -->` only gives "`## Kind` is empty"; `research.` gives "unknown kind
'research'; known: architecture, modelling, development, general"; no heading gives "no `## Kind`
section". The check reads files only; it is safe to rerun.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| A kind list in the lint or a template comment | Read the plan-shapes table | INV-1 |
| Edit `openspec/schemas/meaningfy/` | Edit `project-setup`'s copy, run `make bundles` | DEC-2 |
| Stub MA 2 to MA 4 done-whens in a row | Leave them out | Rabbit-holes |

Three rows: one small script and text edits.

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | The kind names are stated once, in the plan-shapes kinds table; the lint reads them from it | holds: a row renamed `modelling` to `model` makes the lint accept `model`; breaks: the lint keeps its own list and rejects it | create: a kind list added to the proposal template; update: a row renamed; replace: none; delete: a row removed; bulk or import: `make bundles` copies a template; internal: none | create: `test_templates_list_no_kind`; update: `test_kinds_come_from_table`; delete: `test_removed_kind_fails`; bulk: `test_templates_list_no_kind` |
| INV-2 | Every active proposal names a known kind as the first word under `## Kind` | holds: `general.`; breaks: a template copied unchanged | create: a new change; update: the kind edited; replace: none; delete: the section removed; bulk or import: a rebase brings changes in; internal: a kind removed from the table | create: `test_empty_kind_fails`; update: `test_unknown_kind_fails`; delete: `test_missing_kind_fails`; bulk: `test_each_change_reported`; internal: `test_removed_kind_fails` |

The generated schema copy equals its source: already enforced by `gen.gate_errors` ("stale copy")
and `tests/test_bundle_gen.py::test_schema_copy_is_written_and_gated`.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Kinds table missing or empty | `shape_kind` finds no kind | One finding at `plan-shapes.md`; no change is checked |
| Proposal missing in a change folder | no `proposal.md` | Skipped; `change_budget` reports it |
| Offsets fall short of the bytes added | `prose_budget` or the before/after count | Builder stops; the lead re-scopes the wording (D-2 may tighten) |
| A sibling change lands first and breaks the budget | `prose_budget` red on rebase | The later EPIC offsets its own bytes (RISK-1) |
| Another active change has no kind at stage 2 | `shape_kind` red | The lead gives it one per D-6, logged; never an exemption |
| Header row read as a kind | `test_kinds_come_from_table` | Header and `\|---\|` rows skipped (D-5) |

## Risks / Trade-offs

- **RISK-1** Five EPICs on two branches edit `epic-planning`, `conceptual-modelling` and the design
  template; a later one re-breaks the budget or conflicts. Likely, low impact (a red gate, not a
  silent defect). Mitigation: this EPIC lands first; the others rebase and offset (owner default).
- **RISK-2** The nine changes in `.worktrees/coding-contracts` have no `## Kind` and will fail the
  lint when that branch rebases. Certain, low impact. Accepted: their owner adds the kind on rebase;
  this EPIC does not edit that worktree.
- **RISK-3** An OpenSpec upgrade changes which sections it hard-codes. Unlikely, low. Accepted.

## Open Questions

None.
