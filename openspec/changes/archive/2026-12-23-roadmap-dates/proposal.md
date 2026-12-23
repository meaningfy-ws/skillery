# EPIC: One HTML roadmap page, with a Gantt sized by appetite and stages

**Parents:** `roadmap-spine` DEC-2, DEC-5, DEC-9 (`openspec/changes/archive/2026-12-15-roadmap-spine/proposal.md`); `branch-discipline` DEC-12 (`openspec/changes/archive/2026-12-17-branch-discipline/proposal.md`); `openspec/specs/roadmap/spec.md`, `openspec/specs/branch-lifecycle/spec.md`
**Starts after:** none

## Why

The roadmap is two generated pages that were never meant to be split (owner, 2026-12-22). The dependency graph
and the Gantt exist only in `roadmap.md`; the progress, the stages and the archive log only in `roadmap.html`.
So no page shows the whole roadmap. The Gantt measures an EPIC by its appetite alone, so two MEDIUM EPICs of
two and six stages look the same. The owner needs no dates: appetite and number of stages set the length.

## Appetite

**MEDIUM.** One page out of two, one new scale, with tests and docs. Touched lightly: the merge scripts, the
roadmap schema, the command line.

## Kind

development

## Solution outline

- `docs/development/roadmap.html` holds every feature either page has today, the Mermaid views included;
  `docs/development/roadmap.md` is gone, and nothing generates, merges or checks it.
- The Gantt draws one bar per EPIC, longer for a larger appetite and for more stages, after the EPICs it
  waits for.

## Success measure

Every row of the table in `design.md#d-4-where-each-feature-lives-dec-9` is on the committed HTML page, and
one roadmap page is left in the repository. Baseline: 4 of the 8 rows are missing from the HTML page or only
a tooltip there; two pages.
Not to be reached by dropping a feature from the table. (Assumed 2026-12-22, from the owner's words.)

## Demo

The owner opens `docs/development/roadmap.html` from his checkout in a browser and sees the dependency graph
and the Gantt drawn, without dates. He ticks the last open task of a stage, runs `make roadmap`, reloads, and
sees the stage done and the bar as long as before. (Assumed 2026-12-22.)

## Key decisions

DEC-4 to DEC-6 are the owner's of 2026-12-16 (`inputs/qa.md#round-1`), DEC-8 to DEC-10 his of 2026-12-22
(`inputs/reshape-2026-12-22.md#what-moved`), unless marked.

- **DEC-4** Each initiative is a lane on the page and a section of the Gantt. The EPICs of a lane stand in
  the order the page lists them: the shared priority groups, then the implemented ones. An EPIC may
  override its lane's group.
- **DEC-5** The page shows each EPIC's derived branch, `feature/<id>` while it is not archived, with a link
  to GitHub's pull-request search. So: the typed EPIC `branch` key goes. Not: listing the open PRs, which
  the tree cannot know.
- **DEC-6** Once an EPIC is shaped, the page shows its proposal's `# EPIC:` title; the yaml `summary` is
  needed only for a candidate.
- **DEC-8** The Gantt has one bar per EPIC, and both its appetite and its number of stages set the bar's
  length, never a date. The formula is assumed, to validate: length = appetite units + number of stages,
  with today's units (TINY 1, SMALL 2, MEDIUM 3, LARGE 5, VERY LARGE 8, HUGE 13; none 1). So: an EPIC
  without stages is as long as its appetite and grows when it is planned. Not:
  appetite times stages, which triples a MEDIUM bar the day it gets three stages.
- **DEC-9** One HTML page holds what both have; the owner opens it from his checkout. The Markdown page, its generator and `--format` go, a breaking change. Not: a Markdown stub or a
  published site.
- **DEC-10** The browser loads Mermaid from a public CDN at a pinned version, checked by its integrity hash;
  without a network the page shows the diagram text. Because: the library is 3.6 MB and the page 47 KB. Not:
  the library inside the page, which puts 3.6 MB in a file that changes in every stage PR.

## Rabbit-holes

- **A Gantt that shows progress**: the chips and the position already do.
- **Restyling the page**: what is there stays as it is.

## No-gos

- No date, target or forecast on the Gantt, and no date typed in `roadmap.yaml`. The archive date in a
  position label stays: it is the folder's name.
- No reading of git, a clock or the network by the generator (INV-1).
- No change to the hand-over note, the waves, the priority groups or the `next` command.

---

## What Changes

- `tools/roadmap/`: the key decisions; an appetite is read without bold. **BREAKING** for a caller of
  `--format` or a reader of `roadmap.md`, also where `skillery-roadmap` is installed.
- `openspec/schemas/roadmap-schema.yaml`: `summary` optional; **BREAKING**: no `branch` on an EPIC.
- `skills/meaningfy-git-workflow/`, `skills/epic-delivery/`: three scripts name one page.

## Capabilities

New: none. Modified: `roadmap`, `branch-lifecycle`.

## Impact

One new dependency, in the reader's browser: Mermaid.
