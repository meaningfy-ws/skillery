# EPIC: workflow-contract — one session, one phase, one stated goal

**Parents:** the handbook's "Iteration contract", "Where workflows live" and "What each type adds" (SK-4, SK-6, SK-7, SK-12, SY-2, CO-2, C2, R1, R2), audit F-2, F-10, F-12, re-audit 2.10, 3.1 and 3.4 (`../economy-rules/inputs/`); BU-2 (since DEC-18); X-1, X-2, X-4, X-6, X-8, X-10, X-11, X-12; the archived `workflow-engine` and `stage-sessions`; `dependency-lint` DEC-6 and D-5 (moved here by DEC-19)
**Starts after:** `lint-contract` archived

## Why

The workflow file is the one contract three readers should share: the skill's prose explains it,
navigator enforces it inside a session, Orca sequences it across sessions. Today no phase names what
it loads, its opponent, its model or what starts the next session (F-2, 0 of 50 phases), so a short
session cannot know what to read, R2 is checked only in prose, and `orca-binding` has nothing to
read. The schema is a TypeScript type inside the navigator bundle, while CO-2 wants it defined once
in core.

A phase's `loads` is only useful if the loaded skill is installed. Today no installed bundle
declares a dependency: `requires` never reaches a `plugin.json` (re-audit 3.4, verified 2026-12-16:
0 of 9 manifests), so installing `meaningfy-building` leaves out `meaningfy-architecture`, whose
skills building's workflows and skills name.

## Appetite

**VERY LARGE** (DEC-24). A schema is defined once in core and gains fields; navigator reads them; the 9 default
workflow files (50 phases) migrate; six checks land on the lint contract; since the re-shape
(DEC-18) one check also reads `bundles.yaml` and the bundle generator renders `requires` into the
installed manifests: no new check, one generator function (DEC-18). Shares
`tools/repo_lint/` (`registry.yaml`, `checks/`) with the deferred `dependency-lint`: the later
lander rebases. Q&A: `inputs/qa.md`.

## Solution outline

Outcome: every phase of every default workflow states what it loads, its proponent and opponent, its
model and its next session, beside the done condition it already has, so a session can read only
what its phase loads and Orca has something to sequence; and what a phase loads is installed with
the bundle that owns the workflow.

1. One JSON Schema in core for the whole workflow file; navigator's validator is pinned to it and
   accepts the new keys.
2. Per phase: `loads`, `proponent`, `opponent`, `model`, `next`; per workflow a `decisions` policy;
   identical review entries written once.
3. The 9 default files migrate; the checks turn blocking when they pass.
4. A `loads` skill sits in the workflow's bundle, core, a required bundle or `dependencies.yaml`
   (SK-4); each installed non-core manifest declares core and its `requires` (BU-2).

## Key decisions

DEC-1 comes from the handbook; DEC-2 to DEC-17 are by recommendation (owner away, 2026-12-15), to
validate; DEC-12 follows a lead decision after the plan attack; DEC-2, DEC-11, DEC-14 and DEC-15
are decided by the owner (X-11, 2026-12-15). DEC-18 to DEC-23 come from the owner's group C merge
(2026-12-16), by recommendation, to validate. The reasoning is in `inputs/qa.md`.

- **DEC-1** One phase per session is the default unit; a delivery stage is one session inside
  `apply` (handbook, iteration contract; `stage-sessions` DEC-1).
- **DEC-2** The schema is JSON Schema written in YAML,
  `skills/guardrails/assets/schemas/workflow.schema.yaml` (X-2, X-11); only Python reads it;
  navigator keeps its validator, pinned to it by a shared case file and a key-set file the Python
  test checks against the schema. Not: a run-time schema engine or a YAML reader in navigator, a
  copy into the navigator bundle.
- **DEC-3** `loads` lists skill names or `<skill>/<path>` files, each resolvable; an external skill
  resolves through `dependencies.yaml` only (navigator's register), not lint.py's `EXTERNAL_SKILLS`.
  Not: skills only.
- **DEC-4** `next` is a list of `{trigger, phase, when}`, trigger one of
  `continue | developer | merge | ci | schedule | webhook | none`. Not: free text, one object.
- **DEC-5** `proponent` is a role id; `opponent` is one of `{role}`, `{human}`,
  `{none_yet: <change id>}`. Not: agent names.
- **DEC-6** The new fields are required in default files by the lint and optional in repository
  overrides, as `criteria` is; nothing breaks. Not: required everywhere.
- **DEC-7** The goal and done condition are `criteria.succeeds`; no `goal` field. Not: a goal string.
- **DEC-8** `model` per phase, `opus | sonnet | haiku`, written as the proponent role's model unless
  the phase states an exception (X-6). Not: implied by role, a model per workflow stage.
- **DEC-9** `decisions.escalate` lists what waits for the owner; the rest is decided by
  recommendation (R1). Not: listing what is decided.
- **DEC-10** A review entry may be `{"same_as": "<appetite>"}`, expanded at parse time. Not: a range
  key.
- **DEC-11** The schema check loads the YAML with PyYAML and validates with `jsonschema` (Draft
  2020-12), added to the dev and CI dependencies; no fallback. Not: an in-house subset.
- **DEC-12** Navigator changes only its validator, pinned to the schema and accepting the new keys;
  the next-session note at a phase exit, a shared-session offer input and a `session:next` warning
  are cut (R-0021, X-10) and go to the roadmap as a post-MVP candidate. Not: the note in this EPIC.
- **DEC-13** Six checks on the lint contract, one requirement each: SY-2 (blocking at once), SK-7,
  SK-5 (the opponent; R2 is its parent rule), SK-12, SK-6, SK-4 (advisory, then blocking after
  migration).
- **DEC-14** This EPIC creates `schemas/` if it does not yet exist, and the workflow schema only;
  `agent-contract` owns `agent.schema.yaml`; both use `jsonschema` (DEC-11), added by whichever
  lands first; phases name roles, never agents.
- **DEC-15** `jsonschema` is the one exception, for schema checks, to `lint-contract` D-1's
  "standard library and PyYAML only". Not: a subset interpreter.
- **DEC-16** Phases with no opponent source name a post-MVP id: release's six phases
  `release-opponents`, documentation's phases other than `cold-read` `docs-opponents`, devops
  phases with no source `devops-opponents` (all three ids of `openspec/roadmap.yaml`, DEC-20; one
  EPIC since DEC-23); epic-delivery `ready` names `{role: gate-reader}`, since its done condition is the gate's
  evidence. Not: reusing `review-profiles` (skill-level, not phase).
- **DEC-17** A `next` entry back to its own phase (`apply` → `apply`) is a loop note only: no reader
  acts on it in this EPIC. Not: a loop trigger.
- **DEC-18** This EPIC is the main one of group C; `dependency-lint` is deferred with its folder
  kept. It absorbs only what reads the workflow contract or is needed for what a phase loads to be
  installed (R-0021, R-0022); the appetite is DEC-24's. Not: `dependency-lint` main (it would strand
  stages 2 to 4 here and re-plan a delivering EPIC); both whole (VERY LARGE).
- **DEC-19** Moved in from `dependency-lint`: (a) the `loads` half of its hard edges, as a reach rule
  inside `workflow_refs_resolve` (SK-4: a named skill exists in its bundle or a declared
  dependency), not a new check; (b) its rendering of `requires` into each non-core `plugin.json`
  (its DEC-6, D-5, INV-3, RISK-1 to RISK-3, the two @manual scenarios), the fix for re-audit 3.4.
  Not: the reference graph and the five other checks, the anatomy view.
- **DEC-20** `none_yet` resolves against the epic ids of `openspec/roadmap.yaml`, the one source
  since `roadmap-spine`. Not: reading the generated page.
- **DEC-21** Issue 574 item 1 (the schema accepts `{name, gates}` without `extends`, an INV-1 gap)
  is fixed in stage 2; items 2 to 7 stay in the issue (R-0012 todo).
- **DEC-22** The new work lands in stage 2 (the next stage), so the defect is fixed first and no
  stage is added; `orca-binding` waits no extra session. Not: a stage 5.
- **DEC-23** DEC-16's three post-MVP ids and `design-opponents` are one EPIC, `phase-opponents`:
  every `none_yet` that named `release-opponents`, `docs-opponents`, `devops-opponents` or
  `design-opponents` names `phase-opponents`; `commercial-opponents` stays (deferred with
  `commercial-portfolio`). Not: keeping the four old ids as aliases (two names for one EPIC).
- **DEC-24** (owner, 2026-12-16) Appetite VERY LARGE: the re-shape (DEC-18 to DEC-23) took the
  lean PLAN to about 42 KB, over the LARGE budget. Not: splitting the `requires` rendering back out
  into `dependency-lint`; a deferred lean pass.

## Rabbit-holes

- Navigator rework: only the validator's accepted keys and the review alias change (X-10).
- Filling opponents that do not exist yet: a phase names `none_yet` with the EPIC that fills it;
  `phase-opponents` and `commercial-opponents` fill them later (DEC-23).
- Encoding navigator's cross-field rules in JSON Schema: they stay in navigator (`design.md`).

## No-gos

- No Orca trigger or binding (`orca-binding`).
- No new methodology (consulting, vault) and no new workflow file.
- No agent schema, no agent change (`agent-contract`).
- No stop condition or output field per phase: they stay in `handover.md`.
- No change to phase detection, plan drift, gates, the fresh offer or any session-close behaviour
  (X-10, DEC-12).
- No new required field for repository overrides (DEC-6).
- No reference graph, mention, layer or coverage check, no anatomy view, no port of the legacy
  `bundle_requirements` (deferred in `dependency-lint`, DEC-18).
- No new `requires` entry, no re-bundling, no version range or marketplace-entry dependency
  (`dependency-lint` DEC-6, kept).

---

## What Changes

- `skills/guardrails/assets/schemas/workflow.schema.yaml` (new); `requirements-dev.txt` and
  `.github/workflows/validate.yml` carry `jsonschema` (stage 1, already present).
- `mods/navigator/types.d.ts`, `lib/workflow.ts` (new optional keys, `same_as`), their tests.
- The 9 `skills/*/assets/workflows/*.workflow.json`.
- `tools/repo_lint/checks/workflow_contract.py`, six `registry.yaml` rows and fixtures.
- `tools/bundle_gen/gen.py` renders `dependencies`; the 8 non-core `bundles/*/.claude-plugin/plugin.json`
  regenerated. Installing a bundle then installs core and its required bundles.
- `docs/development/mods.md`, `workflows.md`, `governance.md`, `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow-definitions`: the schema's home, the phase contract fields, the decision policy, review
  aliases, the reach of `loads`.
- `catalogue-governance`: gains "Required bundles are rendered into the installed manifest",
  moved from `dependency-lint`'s `skill-dependencies` delta (DEC-19).

## Impact

Core (`guardrails` assets), navigator, Skillery tooling and CI, and every bundle that owns a workflow
(building, architecture, legal, devops, sales, core) through its workflow file. Every installed
non-core bundle: its manifest declares its dependencies, so an install pulls them (owner approves
before the release, RISK-7).
