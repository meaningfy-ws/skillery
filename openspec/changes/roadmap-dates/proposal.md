# EPIC: roadmap-dates — a Gantt in real time, read from the change folders

**Parked:** 2026-12-17. Resumes when the owner lifts the deferral.

**Parents:** `roadmap-spine` DEC-2, DEC-5, DEC-9 and OQ-1; the living spec `roadmap`; `branch-discipline` DEC-12
**Starts after:** none

## Why

The roadmap's Gantt says of itself "Bars show order and relative appetite, not time". `roadmap-spine`
left real dates for later because nothing recorded them and the page must stay a pure function of the
tree (DEC-5). The owner wants the Gantt to say when things happened and when they will land. Most
dates are already written down, in the gate log and the archive folder's name.

## Appetite

**MEDIUM.** One new capability, dated bars on the roadmap's Gantt, with its tests.
Touched lightly: the roadmap schema, the page's title and branch, one line in `epic-delivery`.

## Kind

development

## Solution outline

- Each EPIC's bar shows real dates where the files hold them: gated, each stage closed, archived.
- An EPIC that has not landed shows the owner's target, when he has typed one.
- Each initiative is a lane and a Gantt section.
- The yaml keeps only what spans EPICs; the page still changes only when the tree changes.

## Success measure

Every EPIC of `openspec/roadmap.yaml` with a passing gate line or an archive folder has a dated bar on
the committed page. Baseline: none has. Not to be reached by typing a date other than `target`.
(Assumed 2026-12-22, from the outline.)

## Demo

The owner opens `docs/development/roadmap.md` on GitHub, sees dated bars per initiative, types one
`target`, runs `make roadmap` and sees that bar end on it. (Assumed 2026-12-22.)

## Key decisions

The owner's, 2026-12-16, unless marked; reasons in `inputs/qa.md`, the marked changes in
`inputs/portfolio-review-2026-12-22.md`.

- **DEC-1** Actual dates come only from dated lines in the change folder: the last passing run line of
  `evidence/clarity-gate.md` not later than the first stage line, so a new gate during delivery hides no
  work; each `stage <n>, <date>, closed` line of a new `evidence/stages.md`; the date of the archive
  folder. The lead adds the stage line in the commit of the stage's last task, before the full gates.
  ("Not later than" and this moment: assumed 2026-12-22, to validate.) Not: git dates (a page cannot
  know its own commit); GitHub merge dates (network); the hand-over note (its parser would change).
- **DEC-2** An optional `target: <YYYY-MM-DD>` per EPIC in `roadmap.yaml`, typed by the owner only; it
  amends `roadmap-spine` INV-1 for this one planned date. Its bar starts at the later of its
  dependencies' latest end and its own last dated line; with neither, at the newest date on the whole
  roadmap, never today's. Not: a target in the frozen proposal.
- **DEC-4** Each initiative is a lane on the page and a section of the Gantt; the shared priority
  groups order the EPICs inside a lane; an EPIC may override its lane's group. Not: groups per
  initiative.
- **DEC-5** The page shows each EPIC's derived branch, `feature/<id>` while it is not archived, with a
  link to GitHub's pull-request search. So: the typed EPIC `branch` key goes. Not: listing the open
  PRs, which the tree cannot know.
- **DEC-6** Once an EPIC is shaped, the page shows its proposal's `# EPIC:` title; the yaml `summary`
  is needed only for a candidate.
- **DEC-7** (by recommendation, to validate) The initiative's typed `branch` key goes too, and no
  initiative branch is shown. Not: deriving one, which means guessing when it exists.

## Rabbit-holes

- **Mermaid's Gantt limits**: a fallback is planned (RISK-4).

## No-gos

- No reading of git, a clock or the network by the generator (INV-1).
- No status, position or actual date typed in `roadmap.yaml`; only `target` (INV-2).
- No move of tickets to GitHub issues; no change to the priority groups' structure.
- No change to the hand-over note, its template or `check-handover.py`.
- No back-fill of past stage dates.
- No forecast (owner, 2026-12-22): it may come back as its own change once there is more rate data.

---

## What Changes

- `tools/roadmap/`: dated lines, targets, dated Gantt, proposal title, derived branch.
- `openspec/schemas/roadmap-schema.yaml`: gains `target`, makes `summary` optional, loses both `branch`
  keys. **BREAKING** for a file that types `branch`; `openspec/roadmap.yaml` types none.
- `skills/epic-delivery/`: the stage line. `skills/spec-stewardship/`: the roadmap section.

## Capabilities

New: `roadmap-dates`. Modified: `roadmap`, `epic-delivery`.

## Impact

As above, with the tests and the generated pages. No new dependency.
