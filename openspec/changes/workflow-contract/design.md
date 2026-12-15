> Derives from: EPIC `workflow-contract` (`proposal.md`, DEC-1 to DEC-17).
> Ids: DEC-n are `proposal.md#key-decisions`; D-n `#decisions`; X-n rows of
> `openspec/changes/economy-rules/inputs/cross-cutting-decisions.md`; SK-n, SY-n, R-n ids of
> `openspec/changes/economy-rules/design.md#d-2-the-id-set`; A-2 is `#open-questions` OQ-2;
> lint-contract D-n are `openspec/changes/lint-contract/design.md#decisions` (its archive path after
> archive).

## Context

Navigator's `lib/workflow.ts` is the one validator today (`workflowError` → `phaseError`,
`reviewError`, `gateError`); the shape is the `Workflow` type in `mods/navigator/types.d.ts`;
`resolveWorkflows` merges an `extends` file shallowly, then re-validates. The lint holds
`workflow_lead` and `workflow_criteria`. GitNexus (64 commits behind, indicative): `workflowError`
HIGH, `parseWorkflow` and `reviewError` LOW; impact lines per task in `tasks.md`. No session-close
code changes (DEC-12), so `offer` and `eventsOf` (CRITICAL) are not touched.

## Goals / Non-Goals

**Goals:** the three outcomes of the EPIC's outline in four stages, `make validate` green at every task.
**Non-Goals:** the EPIC's no-gos; moving navigator's cross-field rules into the schema.

## Decisions

- **D-1 Schema (DEC-2, DEC-14; X-11).** `workflow.schema.yaml`: JSON Schema Draft 2020-12 written
  in YAML, read only by Python (`yaml.safe_load`, then `jsonschema`), `$id` `workflow.schema.yaml`,
  `$defs` for `phase`, `gate`, `review`, `activate`, `opponent`, `next`.
  It states shape only: keys (`additionalProperties: false`), types, enums, `required` as navigator's
  `REQUIRED` and the phase's `id`, `owner`, `expect`, `enter`. The new keys are optional in it
  (DEC-6); the lint requires them in default files. Cross-field rules stay navigator's: lens groups
  equal `reviewers`, a phase gate names a declared gate, `risk_reviewers` appetites, regex and glob
  validity. `$defs/override` (repository files) is the same properties plus `mode` (`loose|strict`)
  and `extends` (string), with `required: [name]` only, so a name-only file and an `{name, extends,
  gates}` file both pass (`workflow.ts` lines 36-37); the top-level schema has no `mode`/`extends`.
- **D-2 New keys.** Phase: `loads: [string]` (min 1; `^[a-z0-9-]+(/[^\s]+)?$`), `proponent: string`,
  `opponent`: exactly one of `{role}`, `{human}`, `{none_yet}` (non-empty strings), `model`:
  `opus|sonnet|haiku`, `next`: list (min 1) of `{trigger, phase?, when?}`, trigger in the DEC-4 enum,
  `phase` absent iff trigger `none`, `when` required when the list has two or more entries. Workflow:
  `decisions: {escalate: [string] (min 1)}`. Review entry: the full form, or `{same_as: <key>}`.
- **D-3 Navigator reads (X-10 of the cross-cutting file; `proposal.md#key-decisions` DEC-6).** `phaseError` accepts the new keys and checks their shape
  when present; `workflowError` accepts `decisions`. One function `expandReviews` turns each
  `same_as` into a copy of its target, looked up in the file's resulting `reviews`: `parseWorkflow`
  calls it for a file without `extends`, `resolveWorkflows` after the shallow merge for one with it.
  The merge replaces `reviews` whole, so an override's alias must name an entry of its own `reviews`
  (`"VERY LARGE": {"same_as": "LARGE"}` with no `LARGE` beside it is an error). An alias to an alias
  or a missing key is `reviews.<k>: same_as '<t>' must name a full entry`. `workflow.ts` exports
  `TOP_KEYS`, `PHASE_KEYS`, `TRIGGERS`, `MODELS` for the pin. No navigator module reads the new keys.
- **D-4 The pin (X-2 of the cross-cutting file).** `tests/fixtures/workflow-schema-cases.json`: `{valid: [{name, origin,
  workflow}], invalid: [{name, origin, workflow, why}]}`, each a whole file, each invalid one breaking
  one shape rule; no case breaks a cross-field rule (navigator rejects more than the schema there).
  `tests/test_workflow_schema.py` checks every case and every default and `docs/navigator` file with
  `jsonschema` (origin `repo` against `$defs/override`), and asserts `workflow-schema-keys.json`
  (`{top, phase, triggers, models}`) equals the YAML schema's property sets and enums;
  `mods/navigator/lib/workflow-schema.test.ts` (run from the repository root by `make mods`; the
  bundled copy carries no tests) reads only the two JSON files: every case through `workflowError`,
  and the four constants equal the keys file. Navigator never reads YAML (X-10).
- **D-5 Checks (`proposal.md#key-decisions` DEC-13; X-4 of the cross-cutting file).** `tools/repo_lint/checks/workflow_contract.py`, over
  `skills/*/assets/workflows/*.workflow.json` (and `docs/navigator/` for the schema check only):

  | Id | Requirement | Level at landing | Finding |
  |---|---|---|---|
  | `workflow_schema` | SY-2 | blocking | first `jsonschema` error per file, its JSON path |
  | `workflow_phase_contract` | SK-7 | advisory | phase without `loads` or `next` |
  | `workflow_phase_roles` | SK-5 | advisory | phase without `proponent` or `opponent` |
  | `workflow_phase_model` | SK-12 | advisory | phase without `model` |
  | `workflow_decision_policy` | SK-6 | advisory | workflow without `decisions.escalate` |
  | `workflow_refs_resolve` | SK-4 | advisory | a reference that does not resolve (below) |

  Resolution: a `loads` entry is a `skills/<s>/` folder, a file under it, or an external skill of
  `dependencies.yaml` (DEC-3); `proponent` and `opponent.role` are keys of
  `skills/guardrails/assets/role-inventory.json` `roles`; `next.phase` is a phase id of the same file
  or `<workflow>:<phase>` of a default file; `none_yet` is a folder under `openspec/changes/` or a
  backticked id in `docs/development/roadmap.md`. A file that is not JSON or not an object is
  exempt (`workflow_schema` reports it). Every check is `(repo: Path) -> CheckResult` and reads
  these fixed paths in the tree it checks (`openspec/changes/lint-contract/design.md#the-check-contract`), so each fixture tree
  carries the minimum it needs: `workflow_schema` trees a minimal schema at the schema path (one
  phase with `additionalProperties: false`, the trigger enum); `workflow_refs_resolve` trees a
  minimal `role-inventory.json`, one `skills/<s>/`, a `dependencies.yaml` and a one-line
  `roadmap.md`. Advisory rows: `owner: epic-planner`, `due`: the date the stage-2 task is committed
  plus 14 days, written by that task (assumption A-2, `#open-questions` OQ-2). Task 4.1 sets the five to blocking. `jsonschema`
  missing: one blocking finding `jsonschema is not installed — fix: pip install -r
  requirements-dev.txt` (DEC-11, DEC-15).
- **D-6 Migration rules (stage 3).** Per phase, from the file itself and the paths below; the
  opponent, `continue` joins and escalations are fixed per file in `tasks.md` 3.1–3.9 with their
  source, so the builder copies, never judges:
  - `loads`: the phase `owner`, each `expect` skill and each `kind: skill` gate's skill; no
    reference files in this EPIC.
  - `proponent`: the role holding the file's first `activate.agents` entry in
    `skills/guardrails/assets/role-inventory.json`.
  - `opponent`, the first that applies: a `proposal.md#key-decisions` DEC-16 mapping; `apply` in a
    file with `reviews` → `reviewer-single`; a `kind: skill` gate on `clarity-gate` → `gate-reader`;
    phase id `cold-read` → `cold-reader`; a source cited in the task's table; a `criteria.succeeds`
    naming "the developer" or a `kind: consent` gate → `{human: developer}`; else the file's
    `none_yet` id from the task. No phase is left without one.
  - `model`: the proponent role's `model` (X-6 in
    `openspec/changes/economy-rules/inputs/cross-cutting-decisions.md`); no phase states an exception.
  - `next`: the following phase, trigger `developer`; `continue` only for the joins of the
    handbook table (`openspec/changes/economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md#end-to-end-workflow-brainstorm-to-merge`):
    "Shape the EPIC" joins explore→variants→decide→propose, "Plan and gate" design→revise, "Accept,
    docs, archive" accept→archive; epic-shaping `revise` → `epic-delivery:ready`; delivery `apply` →
    `[{merge, apply, when: tasks remain}, {merge, accept, when: all tasks ticked}]`, the first entry a
    loop note only (DEC-17); the last phase `[{trigger: none}]`.
  - `decisions.escalate`: "scope change", "breaking change to a public interface", plus the steps
    each task 3.x names (a `published` gate, a `consent` gate, phase `sign`, sales `offer` sent).
- **D-7 Cut: the phase-exit note (DEC-12).** No `session-close.ts`, no `offer` input, no
  `session:next` warning; navigator's `hygiene.ts` and `lean.ts` are not edited.
- **D-8 Docs.** `mods.md` "Workflow files" points to the schema and lists the new keys;
  `workflows.md` gains the phase contract and the migration rules by link to the living spec after
  archive (`openspec/specs/workflow-definitions/spec.md`).
- **D-9 Impact split.** `workflowError` HIGH: each new key lands in its own task with its own case
  (1.4, 1.5, 1.6); no task touches a CRITICAL symbol, so no stage carries a recorded risk.
- **D-10 Spec deltas inline at LARGE.** Written by the planner, not a subagent: the lead forbade
  spawning in this session; the deltas follow the stub and the criteria precedent.

## Algorithm / approach

Lint: `contract.run` → registry rows → `workflow_contract.*` (read files, `json.loads`, check, report).
Navigator: `resolveWorkflows` → `parseWorkflow` (`expandReviews` unless `extends`) → merge →
`expandReviews` → `workflowError`.

**Example 1, `epic-shaping` `propose` after migration (D-6).** `"loads": ["epic-planning"],
"proponent": "planner", "opponent": {"human": "developer"}, "model": "opus", "next": [{"trigger":
"developer", "phase": "design"}]` (`opus` is the `planner` role's model, not a stage rule).

**Example 2, an override with `same_as` (D-3).** A repository's `epic-delivery.workflow.json` is
`{"name": "epic-delivery", "extends": "epic-delivery", "reviews": {"LARGE": {…full…}, "HUGE":
{"same_as": "LARGE"}}}`. The merge takes the override's `reviews` whole (the default's `MEDIUM` and
`VERY LARGE` are gone, as today), then `expandReviews` copies its `LARGE` into `HUGE`. Without the
override's own `LARGE`: error `reviews.HUGE: same_as 'LARGE' must name a full entry`, default kept.

**Example 3, a `workflow_refs_resolve` finding (D-5).** `release.workflow.json` phase `merge` with
`"opponent": {"none_yet": "release-oponents"}` (typo): `SK-4 advisory
skills/meaningfy-release/assets/workflows/release.workflow.json: phase 'merge' opponent.none_yet
'release-oponents' is no change folder and no roadmap id`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Add `goal` beside `criteria` | Read `criteria.succeeds` | One source (DEC-7) |
| Name an agent as opponent | Name a role | Agents are `agent-contract`'s (DEC-5) |
| Read the new keys in `hygiene.ts` or `lean.ts` | Validate them only | Cut (DEC-12, X-10) |
| Encode lens groups or gate references in the schema, or as pin cases | Keep them navigator's | Shape only (D-1, D-4) |
| Invent an opponent the skill lacks | `none_yet` with the EPIC that fills it | No new method (D-6) |
| Copy the schema into navigator | Pin by the case file | X-2, X-10 (D-4) |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Schema and navigator give the same verdict on every shape case and accept every default and override file; navigator may reject more only by a cross-field rule | Holds: `loads: []` invalid in both. Breaks: schema adds a key navigator rejects | create: new case; update: schema edited; replace: validator edited; delete: key removed from schema; bulk: stage-3 migration; internal: `same_as` expansion | `test_workflow_schema.py` and `workflow-schema.test.ts` over the case file (one case per path) and the key-set assertions |
| INV-2 | After task 4.1 every default phase has `loads`, `next`, `proponent`, `opponent`, `model`, and every default file `decisions` | Holds: migrated file. Breaks: a new phase without `model` | create: phase added; update: key removed; replace: file rewritten; delete: field deleted; bulk: stage-3 migration (3.1–3.9, then 4.1); internal: none, no code writes default files | the five checks' fail trees, one `expect` per path; bulk: `make lint` on the catalogue after each 3.x and at 4.1 (blocking) |
| INV-3 | Every reference resolves | Holds: `loads: [bdd-gherkin]`. Breaks: `opponent: {role: tester}` | create: new entry; update: renamed; replace: target skill renamed; delete: role removed from the inventory; bulk: stage-3 migration (3.1–3.9, then 4.1); internal: none, `expandReviews` copies review entries, which hold no `loads`, role or `next` reference | `workflow_refs_resolve.yaml`, one `expect` per path; bulk: `make lint` on the catalogue after each 3.x and at 4.1 |
| INV-4 | A `same_as` entry equals its target after parsing and any merge; the review keys stay six | Holds: `VERY LARGE` = `LARGE`. Breaks: alias of an alias; override alias with no target of its own | create: alias; update: target edited; replace: target replaced by alias; delete: target removed; bulk: none; internal: expansion before the merge | `workflow.test.ts`, one case per path; TC-16 six appetites |
| INV-5 | A repository override without the new keys loads with no error | Holds: `docs/navigator/*.json`. Breaks: navigator requires `loads` | create: override; update and replace: none, only the owner repository edits an override and the EPIC writes none; delete: none, a deleted override leaves the default; bulk: none, no task writes overrides; internal: validator or schema `required` edited | create: `workflow.test.ts` "override without the new keys loads"; internal: `test_workflow_schema.py` and `workflow-schema.test.ts` on the two override cases (1.3) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `jsonschema` not installed | import in `workflow_schema` | one blocking finding naming the package |
| Schema file missing or not YAML | `workflow_schema` | one blocking finding naming the schema path |
| Workflow file not JSON | `json.loads` | `workflow_schema` finding; other checks exempt it |
| `same_as` to alias or missing key | `expandReviews` | file error; navigator keeps the default (today's rule) |
| `next.phase` unknown | `workflow_refs_resolve` | finding naming file, phase, target |
| Fixture tree lacks the schema or inventory | the check | blocking finding naming the path (fixture author fixes the tree) |
| Navigator and schema disagree | pin tests | `make mods` or `make test` fails naming the case |
| Migration finds no opponent source | builder | report; lead logs `D-n`, `none_yet` row |

## Risks / Trade-offs

- **RISK-1 `jsonschema` missing** (low, small) → the finding names the fix (DEC-11, DEC-15).
- **RISK-2 Sibling rebases** (high, small): `skill-types`, `agent-contract`, `economy-rules` touch
  `registry.yaml` and `requirements-dev.txt`, `agent-contract` a schema beside ours → the later
  lander rebases those files (proposal).
- **RISK-3 Opponents judged wrong** (medium, small) → data only; the stage-3 report lists each
  phase's opponent and its source for the owner.
- **RISK-4 `next` too thin for Orca** (medium) → `orca-binding` extends it additively.
- **RISK-5 Catalogue ids differ** (low): `SK-4`, `SK-5`, `SK-6`, `SK-7`, `SK-12`, `SY-2` → read the
  archived economy-rules `requirements.yaml` before 1.8.
- **RISK-6 Roadmap id absent at migration** (medium, small): `release-opponents` and
  `docs-opponents` are in `docs/development/roadmap.md#after-the-mvp-candidates-no-proposal-yet`;
  `devops-opponents` (DEC-16) is not yet → `workflow_refs_resolve` notes it; 4.1 waits for it.

Tests moved: none; `workflow_criteria` and `workflow_lead` stay legacy (lint-contract D-7).

## Open Questions

- **OQ-1** Should `loads` replace `expect`/`allow` for navigator later? Not here (X-10).
- **OQ-2** A-2, the planner's assumption: advisory `due` = the stage-2 task's commit date plus 14
  days; the owner may set others.
- **OQ-3** Closed: the owner approved `jsonschema` (X-11), so DEC-15 stands.

## Delivery decisions

In `evidence/delivery-decisions.md` (the LARGE budget is full).
