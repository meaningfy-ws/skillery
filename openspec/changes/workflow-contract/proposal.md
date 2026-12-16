# EPIC: workflow-contract — one session, one phase, one stated goal

**Parents:** the handbook's "Iteration contract", "Where workflows live" and "What each type adds" (SK-4, SK-6, SK-7, SK-12, SY-2, CO-2, C2, R1, R2), audit F-2, F-10, F-12, re-audit 2.10 and 3.1 (`../economy-rules/inputs/`); X-1, X-2, X-4, X-6, X-8, X-10, X-11, X-12; the archived `workflow-engine` and `stage-sessions`
**Starts after:** `lint-contract` archived

## Why

The workflow file is the one contract three readers should share: the skill's prose explains it,
navigator enforces it inside a session, Orca sequences it across sessions. Today no phase names what
it loads, its opponent, its model or what starts the next session (F-2, 0 of 50 phases), so a short
session cannot know what to read, R2 is checked only in prose, and `orca-binding` has nothing to
read. The schema is a TypeScript type inside the navigator bundle, while CO-2 wants it defined once
in core.

## Appetite

**LARGE.** A schema is defined once in core and gains fields; navigator reads them; the 9 default
workflow files (50 phases) migrate; six checks land on the lint contract. Shares `tools/repo_lint/`
with `skill-types` and `agent-contract`, and `skills/guardrails/assets/schemas/` with
`agent-contract`: all start, the later ones rebase. Q&A: `inputs/qa.md`.

## Solution outline

Outcome: every phase of every default workflow states what it loads, its proponent and opponent, its
model and its next session, beside the done condition it already has, so a session can read only
what its phase loads and Orca has something to sequence.

1. One JSON Schema in core for the whole workflow file; navigator's validator is pinned to it and
   accepts the new keys.
2. Per phase: `loads`, `proponent`, `opponent`, `model`, `next`; per workflow a `decisions` policy;
   identical review entries written once.
3. The 9 default files migrate; the checks turn blocking when they pass.

## Key decisions

DEC-1 comes from the handbook; DEC-2 to DEC-17 are by recommendation (owner away, 2026-12-15), to
validate; DEC-12 follows a lead decision after the plan attack; DEC-2, DEC-11, DEC-14 and DEC-15
are decided by the owner (X-11, 2026-12-15). The reasoning is in `inputs/qa.md`.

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
  phases with no source `devops-opponents` (all in `docs/development/roadmap.md`, the lead adds the
  third); epic-delivery `ready` names `{role: gate-reader}`, since its done condition is the gate's
  evidence. Not: reusing `review-profiles` (skill-level, not phase).
- **DEC-17** A `next` entry back to its own phase (`apply` → `apply`) is a loop note only: no reader
  acts on it in this EPIC. Not: a loop trigger.

## Rabbit-holes

- Navigator rework: only the validator's accepted keys and the review alias change (X-10).
- Filling opponents that do not exist yet: a phase names `none_yet` with the EPIC that fills it;
  `commercial-opponents`, `design-opponents`, `release-opponents` and `docs-opponents` fill them
  later.
- Encoding navigator's cross-field rules in JSON Schema: they stay in navigator (`design.md`).

## No-gos

- No Orca trigger or binding (`orca-binding`).
- No new methodology (consulting, vault) and no new workflow file.
- No agent schema, no agent change (`agent-contract`).
- No stop condition or output field per phase: they stay in `handover.md`.
- No change to phase detection, plan drift, gates, the fresh offer or any session-close behaviour
  (X-10, DEC-12).
- No new required field for repository overrides (DEC-6).

---

## What Changes

- `skills/guardrails/assets/schemas/workflow.schema.yaml` (new); `requirements-dev.txt` and
  `.github/workflows/validate.yml` (today `pip install pyyaml pytest`) gain `jsonschema`.
- `mods/navigator/types.d.ts`, `lib/workflow.ts` (new optional keys, `same_as`), their tests.
- The 9 `skills/*/assets/workflows/*.workflow.json`.
- `tools/repo_lint/checks/workflow_contract.py`, six `registry.yaml` rows and fixtures.
- `docs/development/mods.md`, `docs/development/workflows.md`, `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow-definitions`: the schema's home, the phase contract fields, the decision policy, review
  aliases.

## Impact

Core (`guardrails` assets), navigator, Skillery tooling and CI, and every bundle that owns a workflow
(building, architecture, legal, devops, sales, core) through its workflow file.
