# EPIC: Product discovery, from a business user's story to a prototype and a seed

**Parents:** seeds `inputs/seeds/owner-request.md` (the request and the owner's four decisions of 2026-12-21) and `inputs/seeds/session-brief.md`; `architecture-records` DEC-1, DEC-2, DEC-3, DEC-9; failure case `inputs/qa.md` F-1, F-2
**Starts after:** `architecture-records` archived (it owns the record kinds, ids and schema this EPIC adds the screen kind to). Not after `use-case-requirements`: a screen cites use case ids, which `architecture-records` mints, not scenario ids (DEC-5). It edits `skills/epic-delivery/references/team-and-briefs.md`, which other changes may edit: the second to land rebases.

## Why

The lifecycle from a written seed to a release is owned: `living-specification`, `architecture`,
`conceptual-modelling`, `linkml-engineering`, `epic-planning`, `epic-delivery`, `spec-stewardship`,
`meaningfy-release`. What comes before the seed is not. A non-technical business user has no
guided way to say what they want, see it as screens and correct it before an EPIC is shaped; the
delivery team names a UX designer "with the design skills" while no design skill exists (F-1, F-2).
So requirements arrive as prose nobody has seen working, and screen decisions are lost in a chat.

## Appetite

`LARGE`: several related capabilities in one new skill (a brainstorm, a live prototype with its
template codebase and three gates, a screen record kind, an exit seed), an addition to another
EPIC's record schema, a new language toolchain in this repository's CI, and a spike. One new skill,
no new agent.

## Kind

general: a change to the method and its assets, none of the three defined kinds.

## Solution outline

- **Brainstorm** (*brainstorm*: a guided conversation in which the business user says what the
  product must do): question rounds and the read-back of `live-conversation`, in the business
  owner's words; nothing is written until the user says go, then the story goes to the change's
  `inputs/` (DEC-1).
- **Live prototype**, directed by the user: one React and TypeScript codebase from the skill's
  template; per domain one interface, a mock adapter and a live HTTP adapter; the build picks one,
  so drift fails compilation (DEC-2, DEC-3).
- **Mock data is the model's example instances**, validated, converted to JSON; types from
  `gen-typescript` (DEC-6).
- **Decisions and screens are records:** UX decisions as ADRs, one `SC-` row per screen citing use
  case ids (DEC-4, DEC-5).
- **Exit:** an approved prototype becomes a seed file `epic-planning` reads (DEC-10).
- **Three gates** for prototype code: strict type check, lint, Playwright (DEC-8).

## Success measure

- Measured: of six faults seeded into a fixture prototype built from the template (a mock adapter
  missing a field of its interface, a live adapter whose operation's signature differs from its interface, a mock
  instance that breaks the model, a screen row citing an unknown use case id, a lint violation, a
  screen element the Playwright test expects removed), how many a gate or `make check-records`
  rejects; and whether the clean fixture passes all of them.
- Inputs: the fixture under `tests/fixtures/`, the template in the skill's assets, the pinned LinkML
  of the scaffold (1.12.1) and pinned Node packages, in CI.
- Baseline: 0 of 6; no template, gate or screen kind exists (F-2).
- Target: 6 of 6 rejected, each with the failing file named; the clean fixture passes.
- Not reached by: loosening `strict`, disabling a lint rule, skipping a test, typing a value `any`,
  hand-writing the TypeScript types or the mock JSON.

## Demo

The owner plays the business user: he brainstorms a two-screen feature and sees nothing written
until he says go; he runs the prototype on mock data drawn from the model's examples, asks for a
change and sees it at once; he approves, and reads the seed file and two `SC-` rows that pass
`make check-records`.

## Key decisions

- **DEC-1** The brainstorm cites `live-conversation` for its rounds, confirmation and words per role
  and restates none of them. It adds only what is its own: the order of topics, the go signal, and
  the story's file in `inputs/`. Because: a fact lives in one skill (`AGENTS.md`).
- **DEC-2** The agent invents nothing in the prototype: each screen, field and action traces to
  something the user said or approved in the read-back. So: a gap is a question, never a guess.
- **DEC-3** One codebase, one TypeScript interface per domain, two adapters (in-memory mock, live
  HTTP); a build-time switch picks one, and both must type-check against the interface. Template
  files live in the skill's `assets/`, because `project-setup` scaffolds Python only (F-3).
- **DEC-4** This EPIC adds a screen kind to `architecture-records`' schema after it lands: a
  `screens` table, ids `SC-<n>`, a relation to use cases. Because: `SC-` is free (F-7) and the gated
  `architecture-records` PLAN stays closed. Not: re-shaping `architecture-records` now, which
  re-gates it. Owner decision 2026-12-21 (`inputs/qa.md` Q-1).
- **DEC-5** A screen record cites use case ids (`UC-W<n>`, `UC-B<n>.<m>`), not scenario ids.
  Owner decision 2026-12-21 (Q-2); scenario ids would add `use-case-requirements` to `Starts after:`.
- **DEC-6** Mock data is the model's example instances (`conceptual-modelling` L54), validated with
  `linkml-validate` before conversion to JSON; TypeScript types come from `gen-typescript`
  (`linkml-engineering`, `generation-and-templates.md` L76). The skill names the model's folder by
  citing its owner, never a path, so `source-changes`' move needs no edit here.
- **DEC-7** The prototype lives in `prototype/` at the project root on the change's branch; at exit
  it is deleted, or kept as the start of a later frontend EPIC. Owner decision 2026-12-21 (Q-4).
- **DEC-8** The three gates are the prototype's own scripts (`tsc` strict, ESLint, Playwright), with
  no `tiers.tsv` row, because the prototype is not the product. Playwright craft is `ui-testing`'s,
  cited. Owner decision 2026-12-21 (Q-5).
- **DEC-9** The failure case is F-1 and F-2 in `inputs/qa.md`.
- **DEC-10** The exit seed, `inputs/seeds/prototype.md`, holds: the approved story or its path; each
  screen with its `SC-` id and cited use case ids; the UX decisions' `ADR-` ids; each domain
  interface with its operations, the contract a backend must serve; the model classes and example
  instances used; each field the screens needed that the model lacks, sent to the fit test
  (`living-specification`); the prototype's commit; the user's approval and date.
- **DEC-11** The stack (React, Vite, shadcn) lives in one reference file of the skill, not its body;
  components from the shadcn MCP server are an option of that reference, not a rule.
- **DEC-12** The UX designer row of `team-and-briefs.md` names `product-discovery` in place of "the
  design skills"; the main session runs the skill otherwise. No new agent (owner decision 1).

## Risks

- **RISK-1** `gen-typescript` may drop `pattern` and value bounds (F-6). Mitigated: a spike first
  records what LinkML 1.12.1 emits; the mock data is validated by LinkML anyway; the PLAN chooses a
  fallback for the live adapter if bounds are lost.
- **RISK-2** Node packages and Playwright browsers add CI time (F-10). Mitigated: pinned versions,
  Chromium only, in one separate CI job (owner decision 2026-12-21, Q-6).
- **RISK-3** The prototype grows into the product. Mitigated: the exit step and the no-gos.
- **RISK-4** `architecture-records` changes its schema or tables before it lands. Accepted: this
  EPIC starts after it is archived.
- **RISK-5** The front-end template rots as packages age. Accepted: exact pins; the gates fail
  first.
- **RISK-6** The agent fills gaps the user left. Mitigated: DEC-2 and the read-back.
- **RISK-7** A new skill passing the prose budget. Mitigated: the stack and templates in
  `references/` and `assets/`.

## Rabbit-holes

- The round-trip gate of `linkml-engineering` covers inline `examples:`, not instance files (F-5):
  the skill validates the instances it loads itself.
- How `SC-` rows relate to use cases: an existing relation (`refines`) or one new slot; the PLAN
  settles it in the schema's home.
- Converting instances to JSON in the shape `gen-typescript`'s types expect; the spike checks it.

## No-gos

- No new agent; no backend, API or full frontend delivery toolkit (the coding handover keeps
  TypeScript out of scope); only the three gates, for prototype code only.
- No design system content: no tokens, palettes or component library of our own.
- Nothing project-specific in the skill or its assets.
- No change to `project-setup`'s scaffold; no tier row; no use case or scenario format.

---

## What Changes

- `skills/product-discovery/` (new): `SKILL.md`, a stack reference, the prototype template and its
  gate configuration in `assets/`.
- `quality/architecture-records/records.yaml`: the screen kind (DEC-4).
- `skills/epic-delivery/references/team-and-briefs.md`: the UX designer row (DEC-12).
- `bundles.yaml`, `facets.yaml`, `docs/skill-inventory.md` (generated), CI, `CHANGELOG.md`, user docs.
- `tests/`: the fixture prototype and the gate, record and probe tests. Files per task: the PLAN.

## Capabilities

### New Capabilities
- `product-discovery`: the brainstorm, the live prototype and its gates, screen records, the exit
  seed. It also carries the screen kind and its ids for `architecture-records`' schema (DEC-4):
  that capability is not yet in `openspec/specs/`, so no delta can modify it before it is archived.

### Modified Capabilities

## Impact

Projects that prototype a UI before shaping; the UX designer role; this repository's CI; the
`architecture-records` schema.

## Owner decisions (2026-12-21)

The seven open questions are answered as assumed (`inputs/qa.md`, "Round 1 answered"):

1. Screen kind: this EPIC adds it after `architecture-records` lands (DEC-4).
2. Screens cite use case ids only (DEC-5).
3. Bundle: `meaningfy-building`, beside `ui-testing`.
4. Prototype home `prototype/`, deleted or kept at exit (DEC-7).
5. The three gates without a tier row (DEC-8).
6. CI: Playwright in one separate Chromium-only job (RISK-2).
7. Roadmap: joins `single-source`.

## Open questions for the owner

None.
