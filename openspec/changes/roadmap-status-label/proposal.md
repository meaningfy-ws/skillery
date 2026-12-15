# EPIC: The roadmap labels deferred and waiting EPICs as what they are

**Starts after:** none

Two EPICs edit `tools/roadmap/derive.py` and `openspec/specs/roadmap/spec.md` (this one and the
roadmap page work on `feature/roadmap-html-page`). Both start; the second to land rebases.

Parents: the `roadmap` capability (`openspec/specs/roadmap/spec.md`, requirement "Each EPIC's position
is derived from its change folder"); INV-1 of `openspec/schemas/roadmap-schema.yaml`.

## Appetite

**SMALL.** One derived label in one function and its two consumers; the spec requirement, its tests
and the regenerated page move with it.

## Why

The page says `delivering` for an EPIC the owner deferred and for one that waits on another EPIC, so a
reader takes both for work in progress. The cause is that the position reads only the task boxes.

## Solution outline

The position takes two more inputs it already can reach: the roadmap group of the EPIC and the archive
state of its `starts_after` predecessors. When a task box is checked, the label is one of, first match
wins: `archived <date>`, `deferred, stage k of m`, `waiting for <id>, stage k of m`,
`delivering stage k of m`. The stage chips and the Gantt tag treat the first three non-archived forms as
not active. The roadmap spec states the new values; the page and `roadmap.md` are regenerated.

## Key decisions

- **DEC-1**: An EPIC is deferred when it is in the `deferred-epics` group — the group is already the
  owner's statement and adds no key; rejected: a typed `deferred: true`, which INV-1 forbids in spirit
  and which can disagree with the group.
- **DEC-2**: Blocked EPICs are fixed here: a delivering EPIC with an unarchived `starts_after`
  predecessor reads `waiting for <id>` — derived, so no typed status; rejected: deferred only, which
  leaves `evaluate-catalogue` wrong.
- **DEC-3**: The label keeps the stage count after the reason — the work done stays visible; rejected:
  a bare `deferred`.
- **DEC-4**: Precedence is archived, deferred, waiting, delivering; the two `startswith("delivering")`
  tests in `derive.py` are replaced by a test of the position's kind, never a string prefix —
  rejected: a new prefix test per label, which repeats RISK-1.

## Risks

- **RISK-1**: a label without the `delivering` prefix breaks the chip state or the Gantt tag. Mitigation:
  DEC-4 and a test for each consumer.
- **RISK-2**: a deferred EPIC leaves its group and reads `delivering` again. Accepted: the move is the
  owner's visible edit of `roadmap.yaml`.

## Rabbit-holes

- Do not add a status or a reason field to the yaml; the group and the archive are the sources.
- Do not rank or colour the new labels beyond what the chips and the Gantt already do.

## No-gos

- No typed status, position or score key in `openspec/roadmap.yaml` (INV-1).
- No change to the other positions (`gated`, `planned`, `shaped`, `sliced`, `candidate`, `delivered`).
- No change to `starts_after` semantics or to the proposal's Starts-after check.
- No edit to a change folder other than this one.

---

## What Changes

- `position()` returns `deferred, stage k of m` and `waiting for <id>, stage k of m` where it now
  returns `delivering ...` for such an EPIC.
- The stage chip state and the Gantt tag read the position's kind, not a string prefix.
- The `roadmap` spec requirement lists the two new values, with a scenario for each.
- `docs/development/roadmap.md` and `roadmap.html` are regenerated; a CHANGELOG line ships.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `roadmap`: requirement "Each EPIC's position is derived from its change folder" gains two values.

## Impact

`tools/roadmap/derive.py`, `tests/test_roadmap.py`, `tests/test_roadmap_page.py`,
`openspec/specs/roadmap/spec.md` (by delta), the generated roadmap page, CHANGELOG.
