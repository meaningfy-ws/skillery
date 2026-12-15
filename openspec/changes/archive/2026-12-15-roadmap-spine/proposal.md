<!-- STATUS 2026-12-15: SHAPED and PLAN gated (owner present, decisions by recommendation, to validate).
     Q&A: inputs/qa.md. Gate: evidence/clarity-gate.md. -->

# EPIC: roadmap-spine — the roadmap becomes a formal file, its views are generated

**Starts after:** none

`workflow-contract` and `agent-contract` also add `jsonschema` to `requirements-dev.txt` and the CI
install line, and `initiative-flow` also edits `skills/epic-planning/SKILL.md`: all start, the second
to land rebases (`design.md#risks--trade-offs`, RISK-3).

Golden-thread parents: the owner's seed of 2026-12-15, recorded as X-18 and X-19, with X-11 for the
schema form (`../economy-rules/inputs/cross-cutting-decisions.md`); the living spec `epic-shape`,
requirement "EPICs depend on EPICs, never stages on stages".

## Appetite

**MEDIUM.** One new capability: a roadmap file with its schema, one generator that derives each
EPIC's position and writes one page, and a freshness test. Two skills gain a few lines, one page
becomes generated. Dates, projection into projects and per-phase bars are cut (DEC-9).

## Why

`docs/development/roadmap.md` is typed by hand and already drifts from the changes it describes: the
`orca-binding` hand-over had to list "the roadmap row still says LARGE" as an open item, and the page
says itself that a proposal wins when the two disagree. With ten changes in flight and parallel
delivery branches coming (X-16), a hand-kept status page is wrong most of the time. The owner wants
one formal structure from which the status page, the roadmap, a Gantt-style view and the dependency
view are generated (X-18).

## Solution outline

Outcome: one hand-edited file says what the EPICs are, how they are grouped and what each starts
after; everything about where each EPIC stands is read from its change folder; one command writes
the page and a test fails when the page is stale.

1. `openspec/roadmap.yaml`: initiatives (groups) holding EPICs; per EPIC an id, a one-line summary,
   `starts_after`, an optional branch, and an appetite only while it has no proposal. Its schema is
   JSON Schema written in YAML, validated with `jsonschema` (X-11).
2. Position derived, never typed: candidate, sliced, shaped, planned, gated with its score,
   delivering stage n of m, delivered, archived with its date, from the files each change holds.
3. `make roadmap` writes `docs/development/roadmap.md`: per initiative a status table, a Mermaid
   dependency graph and a Mermaid Gantt-style view with relative bars, no dates.
4. A freshness test, like the skill inventory's: the page equals a fresh run, the file meets its
   schema, the graph is acyclic, every open change is listed, and each proposal's `Starts after:`
   line names the same EPICs as the file.
5. X-19: `spec-stewardship` owns the format and the derivation rules; `epic-planning`'s shaping
   session records the EPICs and their order in the file.

## Key decisions

All by recommendation (owner present, prefers it, 2026-12-15), to validate; reasons in `inputs/qa.md`.

- **DEC-1** (by recommendation) The roadmap is a repository file read by a Skillery tool
  (`tools/roadmap.py`), not part of the forked `meaningfy` schema: OpenSpec's schema describes the
  files of one change, and the roadmap spans changes; OpenSpec itself is not patched. Rejected:
  a schema artifact (per change, wrong grain); a patch of the pinned CLI.
- **DEC-2** (by recommendation) `roadmap.yaml` is the order of record; a proposal's `Starts after:`
  line is a checked copy, and a proposal with no such line is not checked. Rejected: generating the
  line into proposals (a generator writing frozen EPICs); proposals as the source (the authority
  would move file when a candidate is shaped).
- **DEC-3** (by recommendation) Edges are EPIC to EPIC only, read as "delivery starts after the
  other is archived" (`epic-shape`); no stage-to-stage edge, against the lead's first proposal,
  because the living spec forbids it. Phase interplay is shown by each EPIC's derived position.
- **DEC-4** (by recommendation) Waves are derived (one plus the deepest `starts_after`), never
  typed; today's hand-written waves 1 to 4 match the rule.
- **DEC-5** (by recommendation) The Gantt view has no dates: bar length is the appetite on a fixed
  display scale, bars start after their dependencies, the axis shows units. Real dates are a later
  EPIC, when the owner supplies them.
- **DEC-6** (by recommendation) Owners: `spec-stewardship` owns the file format, the schema
  (`skills/spec-stewardship/assets/roadmap.schema.yaml`) and the derivation rules; `epic-planning`
  writes entries in the shaping session. Rejected: `epic-planning` alone (status is stewardship).
- **DEC-7** (by recommendation) Boundary with `initiative-flow`: this EPIC owns the file, the
  generator and the views, including the optional `branch` fields; `initiative-flow` owns the method
  (shared shaping branch, delivery branch per EPIC, notes rule) and says what goes in `branch`. The
  recommendation to the lead: `initiative-flow` starts after `roadmap-spine` is archived, so it
  cites a real file (`design.md#open-questions`, OQ-3).
- **DEC-8** (by recommendation) Freshness is a test in `make test` (the `skill_inventory` pattern),
  not a lint check, so `lint-contract`'s frozen legacy set and registry are not touched; its
  messages follow the contract's finding form (file, message, fix).
- **DEC-9** (by recommendation) Cut to later EPICs (R-0022): `roadmap-dates` (real dates),
  `roadmap-projection` (the tool and a template into spine-wired projects), per-phase Gantt bars.
- **DEC-10** (by recommendation) The page changes only when a position changes; delivery shows the
  stage, not a task count, so parallel branches conflict on it only at stage ends; a conflict is
  resolved by `make roadmap`.

## Rabbit-holes

- Parsing every proposal's free prose: read only `## Appetite`'s first bold word, the `## No-gos`
  heading and the `**Starts after:**` paragraph.
- Making Mermaid draw a calendar: units only (DEC-5).
- Re-deciding the method of `initiative-flow` (DEC-7).

## No-gos

- No dates, durations or estimates typed or invented.
- No position, score or state typed in `roadmap.yaml`.
- No edit of OpenSpec, of the forked schema, or of a proposal by the generator.
- No git, clock or network read by the generator.
- No change to a skill description.

---

## What Changes

- New: `openspec/roadmap.yaml`, `skills/spec-stewardship/assets/roadmap.schema.yaml`,
  `tools/roadmap.py`, `tests/test_roadmap.py`; `Makefile` target `roadmap`.
- `docs/development/roadmap.md` becomes generated; its row in `docs/development/README.md` §8 says so.
- `requirements-dev.txt` and `.github/workflows/validate.yml` install `jsonschema` (X-11).
- `skills/spec-stewardship/SKILL.md` and `skills/epic-planning/SKILL.md` gain the method (X-19);
  `CHANGELOG.md` line.

## Capabilities

### New Capabilities

- `roadmap`: the roadmap file, its derived positions and its generated page.

### Modified Capabilities

- `epic-shape`: the `Starts after:` requirement names the roadmap file as the order of record.

## Impact

Skillery tooling, two skills of `meaningfy-building`, one doc. CI gains one Python package.
