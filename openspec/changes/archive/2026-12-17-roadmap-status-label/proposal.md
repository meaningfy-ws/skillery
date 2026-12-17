# EPIC: The roadmap labels deferred and waiting EPICs as what they are

**Merged:** 2026-12-17 by owner decision into [`epic-portfolio-review`](../../epic-portfolio-review/proposal.md); archived unbuilt, no spec delta merged.

**Parents:** the `roadmap` capability (`openspec/specs/roadmap/spec.md`, requirement "Each EPIC's position is derived from its change folder"); INV-1 of `openspec/schemas/roadmap-schema.yaml`
**Starts after:** none

## Why

The page says `delivering` for an EPIC the owner deferred and for one that waits on another EPIC, so a
reader takes both for work in progress. The cause is that the position reads only the task boxes.

## Appetite

**SMALL.** One derived label in one function and its two consumers; the spec requirement, its tests
and the regenerated page move with it.

## Solution outline

The position takes two more inputs it already can reach: the roadmap group of the EPIC and the archive
state of its `starts_after` predecessors. When a task box is checked, the label is one of, first match
wins: `archived <date>`, `deferred, stage k of m`, `waiting for <id>, stage k of m`,
`delivering stage k of m`. The stage chips and the Gantt tag treat the first three non-archived forms as
not active. The roadmap spec states the new values; the page and `roadmap.md` are regenerated.

## Key decisions

- **DEC-1** An EPIC is deferred when it is in the `deferred-epics` group. Because: the group is
  already the owner's statement and adds no key. So: the position reads the group. Not: a typed
  `deferred: true`, which INV-1 forbids in spirit and which can disagree with the group.
- **DEC-2** A delivering EPIC with an unarchived `starts_after` predecessor reads `waiting for <id>`.
  Because: blocked EPICs are fixed here, derived, with no typed status. So: the position reads the
  predecessors' archive state. Not: deferred only, which leaves `evaluate-catalogue` wrong.
- **DEC-3** The label keeps the stage count after the reason. Because: the work done stays visible.
  So: `deferred, stage k of m`. Not: a bare `deferred`.
- **DEC-4** Precedence is archived, deferred, waiting, delivering. Because: a string prefix test per
  label repeats RISK-1. So: the two `startswith("delivering")` tests in `derive.py` become a test of
  the position's kind.

## Risks

- **RISK-1** A label without the `delivering` prefix breaks the chip state or the Gantt tag.
  Mitigation: DEC-4 and a test for each consumer.
- **RISK-2** A deferred EPIC leaves its group and reads `delivering` again. Accepted: the move is the
  owner's visible edit of `roadmap.yaml`.

## Rabbit-holes

- Do not add a status or a reason field to the yaml; the group and the archive are the sources.
- Do not rank or colour the new labels beyond what the chips and the Gantt already do.
- Another EPIC may edit `tools/roadmap/derive.py` and `openspec/specs/roadmap/spec.md` too: both
  start, and the second to land rebases.

## No-gos

- No typed status, position or score key in `openspec/roadmap.yaml` (INV-1).
- No change to the other positions (`gated`, `planned`, `shaped`, `sliced`, `candidate`, `delivered`).
- No change to `starts_after` semantics or to the proposal's Starts-after check.
- No edit to a change folder other than this one.

---

## What Changes

- `tools/roadmap/derive.py`: `position()` returns the deferred and waiting labels; chips and the Gantt
  tag read the position's kind.
- `openspec/specs/roadmap/spec.md` (by delta): two new values, a scenario each.
- `docs/development/roadmap.md`, `roadmap.html` regenerated; a CHANGELOG line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `roadmap`: requirement "Each EPIC's position is derived from its change folder" gains two values.

## Impact

`tools/roadmap/derive.py`, `tests/test_roadmap.py`, `tests/test_roadmap_page.py`,
`openspec/specs/roadmap/spec.md` (by delta), the generated roadmap page, CHANGELOG.
