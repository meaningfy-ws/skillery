# EPIC: One skill says where a fact lives and how it becomes true

**Parents:** `requirements-analysis-and-change-derivation` (`derivations.md`, row LS 1, LS 11, LS 6, MA 8 ride-along); seeds `inputs/seeds/handover-living-specification.md` (LS 1, LS 6, LS 11), `inputs/seeds/handover-modelling-architecture.md` (MA 8 rule 2), `inputs/seeds/session-brief.md`; failure cases in `inputs/qa.md` (F-4, the handover's "Closes" cells of LS 1, LS 6 and LS 11)
**Starts after:** none. `architecture-records` and `use-case-requirements` start after it and cite its vocabulary. Files shared with open changes: `skills/architecture/SKILL.md` (`architecture-records`, `use-case-requirements`), `bundles.yaml` and `tests/trigger_probes.yaml` (`contracts-in-code`); the second to land rebases and offsets its own bytes.

## Why

The rules for where a fact lives are spread over five skills, and none owns the whole. Two of them
disagree: `technical-writing` tells a writer to read `MEMORY.md` for a project's terms, while
`project-setup` and `spec-stewardship` say a memory file is a pointer index that is never the truth
(F-4). Nothing stops an artefact an agent derived from the owner's story from being built on before
the owner has read it. Nothing decides, at seed intake, whether a new requirement needs an
architecture or modelling shape first. The four EPICs that follow in this initiative need one
vocabulary to cite, so this EPIC goes first.

## Appetite

`MEDIUM`: one new small skill with probes, a cold read and docs; three neighbours touched by one
sentence each, every byte offset; no script, template or agent.

## Kind

general: a change to the method, none of the three defined kinds.

## Solution outline

- **One skill owns the rules** (DEC-1 to DEC-3).
- **Derived means draft until read back** (DEC-6).
- **Every new requirement is tested for fit at intake**; a small additive change may ride along
  (DEC-4, DEC-5).
- **Neighbours cite, they do not restate** (DEC-7, DEC-8).

## Success measure

- Measured: how many of six fixed questions on where a fact lives and how it changes (`design.md`,
  D-4) a cold reader answers right.
- Inputs: one `adversarial-reader` run given only the current skills (before) and one given only
  `living-specification` (after), recorded in `evidence/cold-read.md`.
- Baseline: the before run's score, measured in task 1.1 (assumed below 6; at 6 the stage stops and the lead decides).
- Target: 6 of 6 after, and `technical-writing` no longer names `MEMORY.md`.
- Not reached by: wording a question so that it holds its answer, or giving the after reader any file
  besides the skill.

## Demo

The owner reads the skill's Quick Start and finds, for an optional field, the shape it needs; at the
next shaping session the planner's `inputs/qa.md` holds a `fit:` line and a `read-back:` line.

## Key decisions

F-n are the facts in `inputs/qa.md`.

- **DEC-1** One new skill, `living-specification`, owns the rules above; it cites `test-strategy`
  (verify and validate), `clarity-gate` (planned versus present marked) and `conceptual-modelling`
  (terms cited, the domain-expert review) for what they already own. Because: a fact lives in one
  skill (F-3). So: no rule of those three is restated in it.
- **DEC-2** The skill sits in `meaningfy-architecture`, not in `meaningfy-building` as the handover
  and the session brief proposed. Because: `meaningfy-building` requires `meaningfy-architecture`,
  so only this placement lets the building and the architecture skills both delegate to it and gives
  it to every installer of either (F-2). So: `bundles.yaml` and the architecture routing file.
- **DEC-3** The table of homes states today's homes only, each row citing its owning skill;
  `spec-stewardship` is not edited. Because: the target homes rest on EPICs not yet shaped, and the
  skill's own present-tense rule binds it. So: a later EPIC edits its row when it lands.
- **DEC-4** The fit test asks four questions in the present tense: a driver, an accepted ADR or a new
  container or external system in the C4 views (architecture first); a new or changed concept, a
  broken invariant or contract (modelling, or architecture for a contract); only an optional field
  or slot (ride-along); otherwise development. The answer and the identifiers consulted go to
  `inputs/qa.md`; an architecture or modelling answer becomes its own EPIC in `Starts after:`.
  Because: trust boundaries, component records and a breaking-change script do not exist yet (F-6).
  So: `seed-intake.md` cites it; no script.
- **DEC-5** A ride-along is declared in `proposal.md` under What Changes, marked ride-along, with no
  **BREAKING** mark; it is allowed in a `TINY` or `SMALL` development shape when nothing is removed,
  no range is narrowed and no slot becomes required. Because: `Protected changes` is not a section
  (DEC-5 of `openspec/changes/archive/2026-12-20-shape-kinds/proposal.md`). So: no template change.
- **DEC-6** A read-back is one line, `read-back: <artefact or ids> · <reader> · <date>`, in the
  deriving change's `inputs/qa.md`; until then the artefact is draft and no PLAN builds on it.
  Because: the read-by field of a record is `architecture-records`'. So: no field in any artefact.
- **DEC-7** `architecture` gains one pointer sentence at its workflow's start, offset by a cut in the
  same skill. Because: without it the architect never loads the read-back. So: its size after is at
  most its size before.
- **DEC-8** `technical-writing` reads "read the project's glossary and existing docs first".
  Because: it serves projects with no spine (F-4). So: one line, offset in the same paragraph.
- **DEC-9** Proof is probes, a cold read before and after, and a trial run at the next shaping
  session; no paid scenario run. Because: a spend needs the owner's dated acceptance (F-9). So:
  `evidence/cold-read.md` and `evidence/acceptance.md`.
- **DEC-10** Each existing skill whose prose this EPIC edits (`epic-planning`, `architecture`,
  `technical-writing`) is no larger after; no `over_budget` entry. The routing row that
  `orchestration_coverage` requires in `skill-orchestration` is the one addition. Because:
  `architecture` has 41 bytes and `epic-planning` 152 bytes of headroom (F-5), and a new skill must
  be routed. So: each edit names its cut.

## Rabbit-holes

- Stating the target framework in the skill as true: DEC-3 keeps it out.
- Deciding "breaking" by a script: the planner judges by DEC-5's three cases until a model-version
  check exists.

## No-gos

- Generated spec files (`use-case-requirements`); the merge of deltas, the flip from planned to
  present at archive, the fit script, no direct edit (`source-changes`); the source folder's path, a
  status or read-by field in records, arc42 (`architecture-records`); the orientation index generator,
  typed pages (`generated-views`).
- The three phases of a project: they rest on the flip at archive.
- Any script, lint, make target or template change; Vale rules; a new agent; re-cut bundles.
- Any edit to `spec-stewardship`.
- Skillery adopting the framework for its own `openspec/specs/`: the skill serves projects that use
  the toolkit.

---

## What Changes

- New `skills/living-specification/SKILL.md`; `bundles.yaml` (`meaningfy-architecture`).
- `skills/epic-planning/references/seed-intake.md`: the fit-test pointer, offset.
- `skills/architecture/SKILL.md`: the read-back pointer, offset.
- `skills/technical-writing/SKILL.md`: the `MEMORY.md` sentence (`design.md` D-5).
- `skills/skill-orchestration/references/meaningfy-architecture.md`: one routing row.
- `tests/trigger_probes.yaml`, `tests/ownership.yaml`, `README.md`, `CHANGELOG.md`; generated
  `bundles/`, `.claude-plugin/marketplace.json`, `docs/skill-inventory.md`.

## Capabilities

### New Capabilities
- `living-specification`: the one home of the rules; today's homes; the read-back; the fit test;
  the ride-along.

### Modified Capabilities
- `epic-shape`: seed intake runs the fit test.
- `documentation-workflow`: a writer reads the glossary, never a memory file, for terms.

## Impact

Installers of `meaningfy-architecture` and `meaningfy-building` gain one skill; planners and
architects write `fit:` and `read-back:` lines.
