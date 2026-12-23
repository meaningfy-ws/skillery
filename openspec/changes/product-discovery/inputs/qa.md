# Q&A record: product discovery

**Secondary input, never groomed.** Shaped 2026-12-21 by a planner running as a subagent, which
cannot ask the owner: round 1 below is returned to the caller unsent, each question with its
recommendation. The owner answered round 1 on 2026-12-21: every recommendation is confirmed (see
"Round 1 answered" below).

## What was read

- Seeds: `seeds/owner-request.md`, `seeds/session-brief.md`.
- Repo: `AGENTS.md`; `openspec/roadmap.yaml`; `openspec/schemas/meaningfy/templates/proposal.md`;
  `bundles.yaml`; `package.json`; `docs/skill-inventory.md` (searched);
  `tools/roadmap/derive.py` (`starts_after_line`); `tools/repo_lint/checks/plan_shape.py`
  (`change_budget`); `skills/clarity-gate/assets/change-budgets.json`.
- Changes: `architecture-records` (`proposal.md`, the head of `inputs/qa.md`, the headings of
  `tasks.md`), `port-contract-tests/proposal.md`, the heads of `use-case-requirements/proposal.md`
  and `source-changes/proposal.md`.
- Skills: `epic-planning` (`SKILL.md`, `seed-intake.md`, `plan-shapes.md`, `golden-thread.md`);
  `living-specification` (fit test); `live-conversation` (ways to ask, words per role);
  `conceptual-modelling` (validation); `linkml-engineering` (`SKILL.md`, `quality-gates.md`,
  `generation-and-templates.md`); `project-setup` (`SKILL.md`, `agentic-setup.md`, the
  `pyproject.toml.tmpl` pin); `epic-delivery` (`team-and-briefs.md`); `meaningfy-code-review` (UX
  lens); `ui-testing` (`SKILL.md`); `clarity-gate` (`SKILL.md`, checklist).

## Facts found while reading (verified)

- F-1. Failure case, the missing design skill. `skills/epic-delivery/references/team-and-briefs.md`
  L20: "| UX designer | A general-purpose subagent with the design skills | `reviewer-merged`
  (inventory) | Screens in scope, any size …". No skill in `skills/` is a design skill: the 64
  skill folders hold no design, UX, brainstorm or prototype skill. `meaningfy-code-review` L61-62
  runs a UX review lens and says "designing screens is the UX designer's job", so the role is named
  twice and equipped nowhere.
- F-2. Failure case, no front end for the business user. `docs/skill-inventory.md` has 0 matches
  for "brainstorm" or "prototyp"; no skill's `SKILL.md` contains "brainstorm". The catalogue starts
  at a written seed (`epic-planning`) or an architecture session (`architecture`): nothing helps a
  non-technical business user say what they want before a seed exists.
- F-3. `project-setup` scaffolds Python only: its description says "bootstrap a Python project"
  (L3) and its frontmatter `subject: python` (L8). The one TypeScript mention is Serena's language
  list in `references/agentic-setup.md` L16. So the prototype's template files cannot come from the
  scaffold.
- F-4. `conceptual-modelling` L54: "**Example instances.** For each aggregate, instances taken from
  real cases, written as data of the model's classes." L61: once validated, they are kept as tests.
- F-5. `linkml-engineering` `SKILL.md` L52, the working loop: "… validate the examples and run the
  tests"; `references/quality-gates.md` L38-40, the "Example round-trip" gate: "`linkml-validate`
  the schema's inline `examples:` against the schema". **Correction to the brief:** the round-trip
  gate covers the schema's inline `examples:`, not instance files; the instance files are validated
  by the working loop's step. The skill therefore validates the instances it loads itself (EPIC
  rabbit-hole).
- F-6. `gen-typescript` is listed as an optional generator in `linkml-engineering`
  `references/generation-and-templates.md` L76; the scaffold pins `linkml==1.12.1`
  (`project-setup/assets/templates/root/pyproject.toml.tmpl` L43). Whether its output carries
  `pattern`, `minimum_value` and `maximum_value` is not verified (RISK-1).
- F-7. `architecture-records` DEC-3 mints `DR-`, `UC-W`/`UC-B`, `CT-`, `C-`, `ADR-`, `RK-`, `XC-`;
  `SC-` is used nowhere in `skills/`, `docs/`, `agents/`, `tools/`, `quality/` or the open changes.
  Its relations are `shapes`, `depends_on`, `supersedes`, `refines` (DEC-2); its schema's one home is
  `quality/architecture-records/records.yaml` (DEC-9); its tables live in
  `architecture/modules/architecture/examples/` (DEC-1). It is shaped and gated, not archived.
- F-8. The model moves to `architecture/model/` in `source-changes` DEC-9, which starts after four
  open EPICs; use case files live in `architecture/use-cases/` per `use-case-requirements` DEC-1.
  Neither path exists in a scaffold today.
- F-9. `live-conversation` L50, the Confirmation row: "write only on an explicit yes"; L57, words for
  a business owner: "outcome, cost, risk; no internal ids". `ui-testing` L24: Playwright with
  TypeScript is its craft.
- F-10. This repository already has a Node toolchain: `package.json` pins `typescript` 5.6.3, Node
  ≥22.6, for the mods. No React, Vite, ESLint or Playwright dependency exists.
- F-11. `change_budget` counts `proposal.md`, `design.md` and `tasks.md` only once a PLAN exists;
  LARGE's budget is 32,768 bytes.

fit: 4 · general (a change to the method and its assets, none of the three defined kinds) · consulted: `architecture-records` DEC-1, DEC-2, DEC-3, DEC-9; `use-case-requirements` DEC-1; `source-changes` DEC-9

## Failure case

The UX designer role is described as working "with the design skills" (F-1) while no design skill
exists, and the catalogue has no skill for brainstorming with a business user or prototyping a UI
(F-2). → DEC-9.

## Round 1 answered 2026-12-21 by the owner: "as assumed"

Every Q-1 to Q-7 takes the recommended option (the `Answer:` lines below say so):
1. Screen record kind `SC-<n>`: added by this EPIC after `architecture-records` lands.
2. Screens cite use case ids only, not scenario ids.
3. Bundle: `meaningfy-building`.
4. Prototype home: `prototype/` at the project root, deleted or kept as the start of a later
   frontend EPIC at exit.
5. Gates: the three (strict type check, lint, Playwright) run as the prototype's own scripts, with
   no tier row.
6. CI: Playwright in one separate Chromium-only job.
7. Roadmap: joins the `single-source` initiative.

## Round 1 (returned to the caller unsent, 2026-12-21)

## Q-1: Who adds the screen record kind
- Asked because: screens need a record kind (`SC-`) that `architecture-records` does not define (F-7).
- Recommendation: this EPIC adds it after `architecture-records` is archived, so its gated PLAN is
  not re-opened. Other option: re-shape `architecture-records` to include it now (re-gate).
- Answer: recommended option (owner, 2026-12-21).
- → DEC-4.

## Q-2: What a screen record cites
- Asked because: scenario ids belong to `use-case-requirements`; use case ids to
  `architecture-records`.
- Recommendation: use case ids only; `Starts after:` then needs `architecture-records` alone.
- Answer: recommended option (owner, 2026-12-21).
- → DEC-5.

## Q-3: Which bundle
- Asked because: the skill sits between the business user and architecture, and is loaded by a
  delivery role.
- Recommendation: `meaningfy-building`, beside `ui-testing` and `epic-delivery`. Other:
  `meaningfy-architecture`, beside `living-specification`.
- Answer: recommended option, `meaningfy-building` (owner, 2026-12-21).
- → the proposal's What Changes (`bundles.yaml`).

## Q-4: Where the prototype lives and what "promoted" means
- Asked because: the brief says "local, thrown away or promoted" and names no folder.
- Recommendation: `prototype/` at the project root on the change's branch; promoted means a later
  frontend EPIC starts from it; thrown away means deleted at exit. The seed holds what matters
  either way.
- Answer: recommended option (owner, 2026-12-21).
- → DEC-7.

## Q-5: Do the three gates enter the assurance tiers
- Asked because: every other check of a project has a `tiers.tsv` row.
- Recommendation: no tier row; they are the prototype's own scripts, because the prototype is not
  the product.
- Answer: recommended option (owner, 2026-12-21).
- → DEC-8.

## Q-6: How this repository's CI runs Playwright
- Asked because: Playwright downloads browsers (F-10: none installed today).
- Recommendation: type check and lint on the template in the main job; Playwright in one separate
  job with Chromium only.
- Answer: recommended option (owner, 2026-12-21).
- → RISK-2.

## Q-7: Roadmap initiative
- Asked because: the EPIC builds on the `single-source` records and model but is not about one
  source.
- Recommendation: join `single-source`; a new initiative for one EPIC adds a heading and no order.
- Answer: recommended option (owner, 2026-12-21).
- → `openspec/roadmap.yaml`, the `single-source` initiative.

## Test scenarios (proposed, for the PLAN; unconfirmed)

- Brainstorm writes nothing before an explicit go; after go, the story lands in `inputs/` and is read
  back.
- A mock adapter whose return type lacks a field of the domain interface fails the type check.
- A mock instance that breaks the model fails validation before conversion.
- A screen record citing an unknown use case id fails `make check-records`.
- A lint violation fails lint; a removed screen element fails the Playwright test on the mock build.
- The clean template passes all three gates; the exit seed holds every listed section.
- Description probes: positive "let's brainstorm the product with our business user and sketch the
  screens"; near-miss "write a Playwright test for the login page" (`ui-testing`).

## Invariants

Confirmed by the owner, 2026-12-22, in the lead's question round: "Confirm all three: INV-1, INV-2 as
narrowed to the JSON files loaded, and INV-3 stand as written. The known gap in INV-2 (hand-typed
literals) stays recorded as a gap." The wording confirmed is that of `design.md#invariants`; I-1 to
I-3 below are the proposals it came from.

- I-1. Every domain interface has exactly one mock and one live implementation, and both satisfy it.
  Holds: both adapters compile. Breaks: the live adapter's operation changes its signature and the
  build still compiles because the adapter is typed `any`.
- I-2. Every mock record the prototype loads has passed model validation. Holds: an instance file
  validated, then converted. Breaks: a hand-typed JSON fixture.
- I-3. Every screen record cites at least one use case id that resolves. Breaks: `SC-2` citing
  `UC-W9`, which no row carries.

## Amendment round 2026-12-22

Owner decision, 2026-12-22, brought by the lead: conflicts are fixed "by small amendments to
source-changes, product-discovery and generated-views, each re-gated". The invariants keep their wording.

| Point | Taken as |
|---|---|
| `architecture-coverage` AM-3: the shared spec delta is written last | Task 0.1 is now 4.2. Task 1.7, a first delta in stage 1, is added: AM-3 alone would leave `test_spec_names_every_table` of that change red from stage 1 to the archive |
| `architecture-coverage` AM-5: D-10, task 1.5 | D-10 and 1.5. D-3 unchanged, as AM-5 says |
| `artefact-governance` AM-5: a registry row for `screens.csv`, the page reading | D-10, D-12, tasks 1.6 and 3.4. Adapted: the row's owner is `architecture` until the skill exists, because the registry's lint wants `skills/<owner>/SKILL.md` and stage 1 lands before stage 3 |
| Re-check: guard and fit check on `screens.csv` and `readers.txt`; how a row becomes present | D-2, D-11, D-12, the error matrix; read against `source-changes` as amended the same day, whose archive step reads every table. Found with it: the delivery subagent would have written draft rows in a development change; it now writes none |
| Re-check: no count of record tables | proposal, tasks 1.2, 1.4, 1.5, 4.2. Records of earlier rounds that quote the old text stay |

Assumed, the owner not asked: the registry phase of `screens` is `architecting/use-cases`; discovery
merges in a pull request of its own before the EPIC is shaped; a change that has a `proposal.md` gets no new
discovery; the log lines carry `DEC-<n>` numbers that shaping continues; the skill runs `make page-read` on
the user's word that they read the page.

## Risks (proposed; the EPIC's Risks section carries them)

RISK-1 to RISK-7 in `proposal.md`.

## Readiness check (lightweight `clarity-gate` over the EPIC, 2026-12-21)

Kind named; success measure with inputs, baseline, target and "not reached by"; a demo the owner can
watch; no-gos; every key decision a `DEC-`; parents and `Starts after:` on their lines; specific
references; planned versus present marked. Result: pass on form. DEC-4, DEC-5, DEC-7 and DEC-8 were
assumptions awaiting open questions 1, 2, 4 and 5; the owner confirmed them on 2026-12-21, so no
re-shape is needed.
