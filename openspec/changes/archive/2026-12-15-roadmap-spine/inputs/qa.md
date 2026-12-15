# Q&A record: roadmap-spine

Secondary, preserved, never groomed. The owner was present but prefers decisions by recommendation;
the planner ran as a subagent and could not ask, so every question below was answered by the
planner's recommendation, for the owner to validate (`tasks.md` OT-1). Cross-cutting decisions X-1
to X-19 (`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and cited, not re-asked.

## Seed (owner, 2026-12-15, verbatim)

> "we can extend the openspec with a new feature that we call roadmap, and that roadmap shall be a
> formal structure (e.g. json/markdown/yaml) from which we generate those status pages and roadmap,
> with gantt style view and where is each epic in its execution phase, and how epics and epic phases
> are interdependent, and how are they grouped."

> "all three rules must be in fact baked into the skillery skills"

Recorded as X-18 and X-19. The lead's starting proposal (source `openspec/roadmap.yaml`, positions
derived, generated page with Mermaid graph and Gantt, drift check, no invented dates) was taken as
the default and changed where noted.

## Inputs read (2026-12-15)

- `docs/development/roadmap.md`, `docs/development/spine.md`, `docs/development/README.md` §8 (the
  register row: "hand-written … the order of record is each proposal's `Starts after:` line").
- `openspec/config.yaml`, `openspec/schemas/meaningfy/schema.yaml`, `openspec/openspec-version.txt`
  (1.4.1).
- `tools/skill_inventory.py`, `tools/bundle_gen/gen.py` (`SCHEMA_COPY`), `tests/test_skill_inventory.py`,
  `Makefile`, `.github/workflows/validate.yml`, `requirements-dev.txt`.
- `skills/spec-stewardship/SKILL.md`, `skills/epic-planning/SKILL.md`, `openspec/specs/epic-shape/spec.md`.
- `../lint-contract/` (proposal, design "The check contract", tasks, evidence, spec), the
  proposals, `tasks.md` and `evidence/clarity-gate.md` of the 13 open changes; `../orca-binding/handover.md`.
- `../workflow-contract/tasks.md` 1.1 and `../agent-contract/tasks.md` 1.1 (both add `jsonschema`).
- GitNexus `impact` on `doc_register_complete` (UNKNOWN, no callers; index 64 commits behind).

## Findings that shaped the EPIC

- **F-1 The page drifts.** `../orca-binding/handover.md` lists "the roadmap row still says LARGE" as
  open; the page itself says a proposal wins when they disagree. This is the recorded failure case.
- **F-2 Position facts come in several forms.** Gate lines: `run 2, 2026-12-15, 9.3/10 …, pass`
  (lint-contract); `run 2, 2026-12-15, planner inline, …: 9/10, pass` (skill-types); `- Gate run 2:
  run 2, 2026-12-15, 9.3/10, pass` (agent-contract); unprefixed lines (evidence-scope). Stage
  headings start at `## 0.` (evaluate-catalogue); a Roadmap line holds an inline `[x]`
  (evidence-scope); open todos are checked (economy-rules, workflow-contract). `context-economy` has
  no `## Appetite` and no `## No-gos`; `stage-sessions` holds only `deviations.md`. Appetite bold
  text varies (`**MEDIUM, in gated batches.**`, `**LARGE** (DEC-14; …)`).
- **F-3 `Starts after:` forms.** One line (`none`, one or two ids), a wrapped paragraph naming other
  ids not as dependencies (dependency-lint), a line inside a blockquote (evaluate-catalogue), and
  none at all (context-economy, commercial-portfolio, evidence-scope).
- **F-4 Today's waves match a rule.** Wave = 1 + deepest dependency gives the page's waves 1 to 4.

## Round 1 (2026-12-15), answered by recommendation

## Q: Part of the forked OpenSpec schema, a repo tool, or both?
- Asked because: the seed says "extend the openspec"; OpenSpec is pinned upstream.
- Recommendation and answer: a repo tool (`tools/roadmap.py`) and a file in `openspec/`; the schema
  describes one change's files, the roadmap spans changes; no patch of OpenSpec (DEC-1).

## Q: Generate the proposals' `Starts after:` lines, or check them?
- Recommendation and answer: check; the yaml is the order of record (X-18); a generator writing into
  frozen EPICs is rejected; a proposal without the line is unchecked (F-3, DEC-2).

## Q: Dependencies between stages, as the lead first proposed?
- Recommendation and answer: no. `epic-shape` forbids stage-to-stage dependencies; an edge means
  "delivery after the other is archived" (DEC-3). Conflict with the lead's proposal flagged here.

## Q: Typed or derived waves?
- Recommendation and answer: derived (F-4, DEC-4).

## Q: How does a Gantt show without dates?
- Recommendation and answer: relative bars, appetite on a fixed display scale, after their
  dependencies, the axis in units (DEC-5). Real dates later (`roadmap-dates`).
- **A-1** (assumption) GitHub's Mermaid renders `dateFormat X` with `axisFormat %j` and second
  offsets; checked by the owner on the stage 2 PR (OT-2), fallback in RISK-1.

## Q: Which skill owns the format?
- Recommendation and answer: `spec-stewardship` (the living view of all changes; its
  orientation-index policy already asks for generated, checked digests); `epic-planning` writes
  entries while slicing (DEC-6, X-19).

## Q: Boundary with `initiative-flow`?
- Recommendation and answer: this EPIC owns file, generator, views and the optional `branch` fields;
  `initiative-flow` owns the method and what `branch` holds; it should start after this one (DEC-7).

## Q: Lint check or test?
- Recommendation and answer: a freshness test (the `skill_inventory` pattern); `lint-contract`
  freezes the legacy check names and is not yet delivered (DEC-8, X-4 governs lint checks).

## Q: Show tasks done or the stage?
- Recommendation and answer: the stage, so parallel branches conflict only at stage ends (DEC-10).

## Q: Wave and `Starts after:` of this EPIC?
- Recommendation and answer: `none`, wave 1; shared files rebase (RISK-3).

## Test scenarios (what the EPIC must prove)

A typed position is refused; a cycle is named; each position rule on the real forms of F-2; an
appetite typed twice is refused; a Starts-after mismatch names both sets; a new change without an
entry is named; a stale page fails `make test`; the same tree gives the same bytes; the Gantt shows
no date. They are the `#### Scenario:` blocks of `../specs/roadmap/spec.md`.

## Invariants

INV-1 to INV-6, `../design.md#invariants`: no typed position; page equals a fresh run; graph closed
and acyclic; every open change listed once; Starts-after copy agrees; deterministic.

## Risks

RISK-1 to RISK-5, `../design.md#risks--trade-offs`: the Gantt render, prose formats, parallel edits
of shared files, page conflicts across branches, a stage's last tick reddening `make test`.
