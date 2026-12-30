---
name: spec-stewardship
description: 'Steward the living specs after an EPIC is authored: archive completed changes, merge spec deltas into specs/, groom the durable store. Trigger on "archive this change", "groom the specs". To author the EPIC or PLAN use epic-planning.'
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: practice
  stage: shape
  maturity: stable
---

# Spec Stewardship

## Overview

The spine is only valuable if its specs stay **well maintained, groomed, and preserved**. This
skill owns the **care of the living specs** after `epic-planning` has
authored an EPIC and PLAN: moving a change through its lifecycle, merging its deltas into the
durable truth, grooming that truth, and keeping the cheap orientation index honest.

It does **not** author EPICs/PLANs (that is `epic-planning`) and does **not** define the schema or
conventions (those are OpenSpec's and the `meaningfy` schema's) — it *runs* them.

Where a project keeps `architecture/`, its records, use cases and model are truth this skill cares
for (rule of change: `living-specification`).

## The change lifecycle (maps to the OpenSpec verbs)

```
author in openspec/changes/<id>/     (epic-planning: proposal.md + design.md + tasks.md + specs/ deltas)
  → implement            /openspec-apply-change  (TDD; the implementer agent drives this)
  → verify               tests and review (change satisfies its specs)
  → sync / archive       /openspec-sync-specs | /openspec-archive-change
        archive validates the deltas, merges them into openspec/specs/<cap>/spec.md
        (RENAMED → REMOVED → MODIFIED → ADDED), then moves the change to
        openspec/changes/archive/<date>-<id>/
```

- **Archive is deterministic** — keep it out of the LLM-generation path. Run
  `openspec validate --strict` first.
- **No older wording comes back.** Before any archive or sync, with the main line merged in, run
  `epic-delivery`'s `scripts/check-stale-wording.py <id>` from the folder that holds `openspec/`: OpenSpec
  itself does not see that a requirement changed after the delta was written. On exit 1 do not archive:
  each requirement it names takes the living wording plus the change's own edit into the delta, then run
  it again. One still named waits for the person, who sees both wordings and confirms that the delta is
  right, for example because it replaces the newer wording on purpose. On exit 2 mend what it says first.
  A change that was squashed or rebased from a branch behind the main line can pass unseen.
- **No open plan drift at archive.** A change is archived only when what was built matches its
  EPIC and PLAN: each drift is either reconciled into the PLAN or recorded as a deviation, with its
  reason, in the change's `deviations.md`. The navigator mod's *Archive check* lists what is open, and the person, not the model, types
  the accept line that records a deviation (`docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc`).
  Before the last merge, `proposal.md` is reconciled too: its reconciliation table rows final, each
  with its PR; What Changes, Capabilities and Impact as delivered; the spec deltas true of the code;
  and what the shape promised but did not get, with the reason.
- **Records at archive.** With `architecture/`, run `make records-flip CHANGE=<id>` after
  `openspec archive` of a delivered change; with use cases, at step 5 below. A change of `components.csv`, the flip
  included, may rewrite `.importlinter`: the decision line names both.
- **After archive, repair the links.** The archive copies a delta's relative links into `specs/`
  verbatim, so a delta nested deeper than its merged home leaves over-deep `../` links. Where the
  `Makefile` has `fix-spec-links`, run it; without it, list them with
  `git grep --untracked -nF '](../' -- openspec/specs` and correct by hand each that does not resolve.
  The move also breaks links into the change from other open changes and pages, which no target
  repairs: list the candidates with
  `git grep --untracked -nE '(changes|\.\.)/<id>/' -- . ':!openspec/changes/archive'` and point at
  `archive/<date>-<id>/` only a link that led into `openspec/changes/<id>/`: a capability or skill of
  the same name keeps its link, and a generated page is regenerated.
- **Seed inputs survive.** `changes/<id>/inputs/` (and `evidence/`, when present) is preserved
  with the archived change — never deleted or groomed.
- **Who archives.** In an EPIC's delivery, the lead runs the archive at the end of the epic session
  (`epic-delivery`).
- **Close with the retrospective.** End the archive message with one line asking the person to type
  `/meaningfy-building:session-retrospective` for the archived change; the model never runs it.

## Archiving in a project that keeps use cases

The use cases live in `architecture/use-cases/`, and `openspec/specs/` holds its projection. A spec
that a `use-cases.csv` row names is a use case, and a change that adds a use case adds its planned
row. To archive:

1. `make check-specs` passes, the older-wording check above names nothing the person has not confirmed,
   and all is committed; then `openspec archive <change>`.
2. `make specs-absorb CHANGE=<change>`. If it says the change is not archived, restore
   `openspec/specs/` from git (new folders go), correct the delta and archive again.
3. Read each `removed` line: an id the delta did not mean to remove is put back by a new change.
4. Edit only under `architecture/use-cases/`, never the copy; step 6 renews it. In a new file, write
   the title `# UC-W<n> <name>` and the Purpose. A Blue use case belongs in its White one's
   capability; found elsewhere, its block moves there, with the `file` of its row.
5. `make records-flip CHANGE=<id>` makes the planned rows present; in `use-cases.csv` a removed use case
   loses its row, deleted by hand.
6. `make specs-project`, then repair the links as above (`make fix-spec-links` or by hand). A link of a
   use case is corrected in its file under `architecture/use-cases/`, then projected again.

To retire a whole use case file, delete its folder and rows and run `make specs-project`: OpenSpec
refuses to remove a last requirement.

## Grooming the durable `specs/`

- The durable truth is the use cases in `architecture/use-cases/`, and `openspec/specs/` for a spec
  no `use-cases.csv` row names. With `architecture/`, its records and model are truth too.
- Grooming happens **at archive review**: fix a freshly-created spec's `Purpose` placeholder (a use
  case's in `architecture/use-cases/`, then `make specs-project`), keep
  capability names coherent, and ensure no requirement lost detail in a MODIFIED delta (a common
  pitfall — MODIFIED must carry the full updated requirement, not a fragment).
- A planned row naming no open change: look for its change under `openspec/changes/archive/` first. If
  it was archived and its `proposal.md` shows it delivered, the row is valid and only its flip was
  forgotten: run `make records-flip CHANGE=<id>`. Never flip the row of a change that was dropped or
  superseded: the flip would replace the present row. Such a row, and one whose change was never
  archived, is removed, or claimed by an open change.
- Brownfield changes are **delta-only**: `propose` the delta → `apply` → `archive`. Do not rewrite
  the whole spec; express the change as ADDED/MODIFIED/REMOVED/RENAMED.

## The orientation index (memory) — keep it honest, don't let it pretend to be truth

Per the spine decision (one EPIC is one OpenSpec change):

- **Truth = the use cases in `architecture/use-cases/`, and `openspec/specs/` for a spec no
  `use-cases.csv` row names.** With `architecture/`, its records and model are truth too. There is no
  bespoke `MEMORY.md`-as-truth.
- **Orientation = `openspec/config.yaml`'s `context:` field** (OpenSpec's native sink, injected into
  every artifact's instructions). Keep it short and current.
- If a generated digest is ever wanted, **regenerate it deterministically** from `specs/` + open
  changes **into `context:`** — never hand-curate a parallel
  index. Building that generator is deferred until it is needed.

## The Rule of Divergence (stewardship view)

When reality and spec disagree, fix the **spec**, not by quietly editing code:

- PLAN-level wrongness → revise the PLAN (back to `epic-planning`).
- EPIC-level wrongness (the bet is invalid) → a deliberate, logged **re-shape** or a superseding new
  change — never a silent rewrite of a frozen, shaped EPIC.

## The roadmap

Where a repository keeps `openspec/roadmap.yaml`, that file is the order of record: initiatives, and
per EPIC an id, `starts_after`, an optional appetite and an optional summary. It meets
`openspec/schemas/roadmap-schema.yaml`, which allows no position, score or date key.

- **The text has one source:** the proposal's `# EPIC:` title, else the yaml summary, which an EPIC
  without a title needs. A shaped EPIC's summary is not shown, so put what only it says in the
  initiative's `notes`.

- **Positions are derived**, first match wins: `archived <date>`, `delivered`, `delivering stage <k>
  of <m>`, `gated <score>`, `planned`, `shaped`, `sliced`, `candidate`. Never type one.
- **Every open change has one entry**; a proposal's `Starts after:` line must equal `starts_after`.
- **The appetite has one source:** the proposal's `## Appetite`, else the yaml.
- **After a position or an entry changes, run `make roadmap`**: it rewrites the page; a stale page
  fails `make test`. A merge conflict in the page is resolved by regenerating it, never by hand.

## Boundary & Related Skills

**Owns:** the post-authoring **lifecycle and care** of the living specs — change archive, delta→`specs/`
merge, grooming the durable store, brownfield delta conventions, and the orientation-index policy.
**Delegates:** authoring the EPIC/PLAN → `epic-planning`; the schema +
conventions → OpenSpec and the `meaningfy` schema; implementation → external `implementer`/TDD;
scoring the PLAN → `clarity-gate`.
**Not stewardship:** reviewing all open EPICs together for overlaps and stale status → `epic-portfolio-review`.
**Related:** `epic-planning`, `epic-delivery`, `clarity-gate`, `bdd-gherkin`,
`living-specification` (the rule of change).

Answers `VER` in `test-strategy`'s matrix (`references/shaping.md`, `references/cross-cutting.md`).
