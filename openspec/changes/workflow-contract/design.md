> Derives from: EPIC `workflow-contract` (`proposal.md`, DEC-1 to DEC-22; re-shaped 2026-12-16).
> Ids: DEC-n `proposal.md#key-decisions`; D-n `#decisions` (D-9 to D-14 of
> `evidence/delivery-decisions.md` are cited with that file's name: the two series collide, so new
> design decisions start at D-15); X-n rows of
> `openspec/changes/archive/2026-12-15-economy-rules/inputs/cross-cutting-decisions.md`; SK-n, SY-n,
> BU-n `skills/guardrails/assets/requirements.yaml`; lint-contract D-n
> `openspec/changes/archive/2026-12-15-lint-contract/design.md#decisions`; dependency-lint (DL), in
> `openspec/changes/dependency-lint/`: DEC-n `proposal.md#key-decisions`, D-5
> `design.md#d-5-rendered-dependencies-dec-6`, RISK-n `design.md#risks--trade-offs`, OQ-n
> `design.md#open-questions`.

## Context

Stage 1 is on `develop` (PR 573); `jsonschema` was already installed (delivery D-11); issue 574 is
its floor. 0 of 9 manifests carry `dependencies` (2026-12-16). Proxy of the stage-3 `loads` (owner,
`expect`, skill gates): 0 outside the reach set (2026-12-16). GitNexus: `plugin_manifests` LOW.

## Goals / Non-Goals

**Goals:** the four outcomes of the EPIC's outline in four stages, `make validate` green at every
task. **Non-Goals:** the EPIC's no-gos; navigator's cross-field rules in the schema.

## Decisions

- **D-1 Schema (DEC-2, DEC-14; X-11).** Delivered. JSON Schema Draft 2020-12 in YAML, read only by
  Python, `$defs` `phase`, `gate`, `review`, `activate`, `opponent`, `next`; shape only; new keys
  optional (DEC-6). `$defs/override`: the same properties plus `mode`, `extends`, `required:
  [name]`; D-17 adds the `extends` rule. Cross-field rules stay navigator's.
- **D-2 New keys.** Phase: `loads: [string]` (min 1; `^[a-z0-9-]+(/[^\s]+)?$`), `proponent`,
  `opponent` exactly one of `{role}`, `{human}`, `{none_yet}`, `model` `opus|sonnet|haiku`, `next`
  (min 1) of `{trigger, phase?, when?}` (DEC-4 enum; `phase` absent iff `none`; `when` required
  with two or more entries). Workflow: `decisions: {escalate: [string] (min 1)}`. Review: full or
  `{same_as: <key>}`.
- **D-3 Navigator (DEC-6, X-10).** Delivered: the new keys shape-checked; `expandReviews`.
- **D-4 The pin (X-2).** Delivered: `tests/fixtures/workflow-schema-cases.json` (each invalid case
  breaks one shape rule), `workflow-schema-keys.json`, read by both pin tests.
- **D-5 Checks (DEC-13, X-4).** `tools/repo_lint/checks/workflow_contract.py`, over
  `skills/*/assets/workflows/*.workflow.json` (and `docs/navigator/` for the schema check):

  | Id | Req | Level at landing | Finding |
  |---|---|---|---|
  | `workflow_schema` | SY-2 | blocking (delivered) | first `jsonschema` error per file, its JSON path |
  | `workflow_phase_contract` | SK-7 | advisory | phase without `loads` or `next` |
  | `workflow_phase_roles` | SK-5 | advisory | phase without `proponent` or `opponent` |
  | `workflow_phase_model` | SK-12 | advisory | phase without `model` |
  | `workflow_decision_policy` | SK-6 | advisory | workflow without `decisions.escalate` |
  | `workflow_refs_resolve` | SK-4 | advisory | a reference that does not resolve or reach (below) |

  Resolve: a `loads` entry is a `skills/<s>/` folder, a file under it, or an external of
  `dependencies.yaml` (DEC-3); `proponent`, `opponent.role` are keys of
  `skills/guardrails/assets/role-inventory.json` `roles`; `next.phase` a phase id of the same file
  or `<workflow>:<phase>` of a default file; `none_yet` a folder under `openspec/changes/` other
  than `archive`, or an `epics[].id` of an initiative in `openspec/roadmap.yaml` (DEC-20). An
  external is a `loads` entry equal to a `skills[]` name (any `kind`) or a `kind: skill` entry's
  `name` of `dependencies.yaml`, matched before the `<s>/<path>` split. A source file
  (`role-inventory.json`, `dependencies.yaml`, `roadmap.yaml`) missing or unparseable: one finding
  naming it, dependent references skipped; a node of the wrong type is skipped (`workflow_schema`
  reports it); no check raises. Reach (DEC-19, task 2.6), direct only: the owning skill is `<s>`
  of the file's `skills/<s>/` folder; the reach set is the bundle holding it, `meaningfy-core` and
  that bundle's `requires`; a `loads` skill (`<s>/<path>` reduced to `<s>`) outside it is a
  finding, its bundle printed or `no bundle`; an external with a `bundle:` is checked by that
  bundle, one without is reachable. Bundles from `tools.bundle_gen.gen.load`; exempt, reach
  skipped: `bundles.yaml` invalid (`invalid: bundle_gates reports it`), an owning skill in 0 or 2
  bundles. A file not JSON or not an object is exempt. Every check is `(repo: Path) ->
  CheckResult` over fixed paths, so fixture trees carry the minimum: a minimal schema; for
  `workflow_refs_resolve` a `role-inventory.json`, `skills/<s>/` folders, a `dependencies.yaml`, a
  `bundles.yaml` shaped as `tests/test_bundle_gen.py` `_doc` with two bundles, a one-epic
  `roadmap.yaml`. Advisory rows: `owner: epic-planner`, `due` the task's commit date plus 14 days
  (A-2, OQ-2); task 4.1 sets the five to blocking. `jsonschema` missing: one blocking finding.
- **D-6 Migration rules (stage 3).** Per phase; opponent, `continue` joins and escalations are fixed
  per file in `tasks.md` 3.1–3.9 with their source, so the builder copies, never judges:
  - `loads`: the phase `owner`, each `expect` skill and each `kind: skill` gate's skill; no
    reference files.
  - `proponent`: the role holding the file's first `activate.agents` entry in `role-inventory.json`.
  - `opponent`, the first that applies: DEC-16; `apply` with `reviews` → `reviewer-single`; a skill
    gate on `clarity-gate` → `gate-reader`; `cold-read` → `cold-reader`; the task's cited source;
    `criteria.succeeds` naming "the developer" or a `consent` gate → `{human: developer}`; else the
    task's `none_yet` id.
  - `model`: the proponent role's `model` (X-6); no exception.
  - `next`: the following phase, trigger `developer`; `continue` only for the handbook joins
    (`openspec/changes/archive/2026-12-15-economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md#end-to-end-workflow-brainstorm-to-merge`):
    explore→variants→decide→propose, design→revise, accept→archive; epic-shaping `revise` →
    `epic-delivery:ready`; delivery `apply` → `[{merge, apply, when: tasks remain}, {merge, accept,
    when: all tasks ticked}]`, the first a loop note (DEC-17); the last phase `[{trigger: none}]`.
  - `decisions.escalate`: "scope change", "breaking change to a public interface", plus each
    task's steps.
- **D-7 Cut: the phase-exit note (DEC-12).** No `session-close.ts`, `offer` input or `session:next`.
- **D-8 Docs.** `mods.md` points to the schema and lists the new keys; `workflows.md` gains the
  phase contract and the reach rule by link to the living spec.
- **D-9 Impact split.** Each `workflowError` key had its own task (1.4–1.6).
- **D-10 Spec deltas inline at LARGE** (planning and re-shape): the re-shape moves one DL
  requirement verbatim and adds one requirement and three scenarios; no subagent.
- **D-15 Rendered dependencies (DEC-19; DL D-5).** `gen.py` gains `CORE_BUNDLE = "meaningfy-core"`
  (importing `skill_inventory` would be a cycle; DL OQ-4). In `plugin_manifests`, `doc = load(repo)`,
  `doc["name"]` the marketplace (`meaningfy-skillery`), `names = {b["name"] for b in
  doc["bundles"]}`; for each bundle other than core: `[f"{CORE_BUNDLE}@{doc['name']}"]` if
  `CORE_BUNDLE in names`, plus `f"{r}@{doc['name']}"` for each `r` of its `requires` in `names` and
  not core (an unknown name or core skipped; legacy `bundle_requirements` reports both). Not empty:
  `manifest["dependencies"]`, set right after `author`, before `hooks`, `types`, `userConfig`.
  `gate_errors` compares bytes. A tree with no core bundle and no `requires` renders today's
  manifest. Bare `name@marketplace` (DL DEC-6).
- **D-16 Placement (DEC-22).** Tasks 2.6 to 2.9 join stage 2; 4.2 and 4.3 carry their docs.
- **D-17 A partial override needs `extends` (DEC-21; issue 574 item 1).** As `parseWorkflow`
  reads a repository file: name-only (delivery D-9), with `extends`, or a full new workflow.
  `$defs/override` gains `anyOf: [{required: [extends]}, {maxProperties: 1}, {required: [name,
  title, owner, activate, phases]}]`. Invalid cases `{name, gates}`, `{name, mode: strict}`; valid
  cases a full repository file without `extends`, and one with `mode: strict`; the case "a mode
  outside loose and strict" gains `extends` so it still breaks one rule.

## Algorithm / approach

Lint: `contract.run` → registry rows → `workflow_contract.*`. Navigator: `resolveWorkflows` →
`parseWorkflow` → merge → `expandReviews` → `workflowError`. `make bundles` → `plugin_manifests`.

**Example 1, `epic-shaping` `propose` after migration (D-6).** `"loads": ["epic-planning"],
"proponent": "planner", "opponent": {"human": "developer"}, "model": "opus", "next": [{"trigger":
"developer", "phase": "design"}]`.

**Example 2, a reach finding (D-5).** In the 2.6 fail tree, which copies the catalogue's paths and
bundles, `sales.workflow.json` phase `offer` loads
`cosmic-python` (building); sales requires consulting only: `SK-4 advisory
skills/sales-operations/assets/workflows/sales.workflow.json: phase 'offer' loads 'cosmic-python'
(meaningfy-building), not required by meaningfy-sales — fix: drop the load, or ask the owner to
require the bundle`.

**Example 3, the rendering (D-15).** `meaningfy-devops` (requires consulting): `"dependencies":
["meaningfy-core@meaningfy-skillery", "meaningfy-consulting@meaningfy-skillery"]`;
`meaningfy-navigator`: core only; `meaningfy-core`: no key.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Add `goal` beside `criteria` | Read `criteria.succeeds` | One source (DEC-7) |
| Name an agent as opponent | Name a role | DEC-5 |
| Read the new keys in `hygiene.ts` or `lean.ts` | Validate them only | DEC-12, X-10 |
| Encode cross-field rules in the schema | Keep them navigator's | D-1, D-4 |
| Invent an opponent the skill lacks | `none_yet` with the EPIC that fills it | D-6 |
| Add `requires` to silence a reach note | Drop the load or ask the owner | No-go; hides a cycle |
| Build a reference graph for reach | Read `bundles.yaml` only | DEC-19; the graph is DL's |
| Add a version range | Bare `name@marketplace` | DL DEC-6 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Schema and navigator give the same verdict on every shape case and accept every default and override file | Holds: `loads: []` invalid in both. Breaks: `{name, gates}` (issue 574) | create: new case; update: schema edited; replace: validator edited; delete: key removed; bulk: stage-3 migration; internal: `same_as` expansion | the two pin tests over the case file and the keys file; 2.7 adds the issue-574 cases |
| INV-2 | After 4.1 every default phase has `loads`, `next`, `proponent`, `opponent`, `model`, every default file `decisions` | Holds: migrated file. Breaks: a new phase without `model` | create: phase added; update: key removed; replace: file rewritten; delete: field deleted; bulk: stage 3 then 4.1; internal: none, no code writes default files | the five checks' fail trees, one `expect` per path; bulk: `make lint` after each 3.x and at 4.1 |
| INV-3 | Every reference resolves, and every `loads` skill is in the workflow's reach set (D-5; role agents are out of scope) | Holds: building loads `architecture`. Breaks: `opponent: {role: tester}`; sales loads `cosmic-python` | create: new entry; update: renamed; replace: skill moved between bundles; delete: role or `requires` entry removed; bulk: stage 3 then 4.1; internal: none, `expandReviews` copies no reference | `workflow_refs_resolve.yaml`, one `expect` per path; bulk: `make lint` after each 3.x and at 4.1 |
| INV-4 | A `same_as` entry equals its target after parsing and merge; six review keys | Holds: `VERY LARGE` = `LARGE`. Breaks: alias of an alias | create, update, replace, delete: alias or target edited; bulk: none; internal: expansion before merge | `workflow.test.ts`, one case per path |
| INV-5 | A repository override without the new keys loads | Holds: `docs/navigator/*.json`. Breaks: navigator requires `loads` | create: override; update, replace, delete, bulk: none, the EPIC writes no override; internal: `required` edited | the two override cases in both pin tests |
| INV-6 | Each non-core manifest's `dependencies` is core then `requires` in order; core has none | Holds: devops core, consulting. Breaks: core manifest with the key | create: bundle added; update: `requires` edited; replace: bundle renamed; delete: `requires` emptied; bulk: `make bundles`; internal: hand edit of `bundles/` | `tests/test_bundle_gen.py`, the 2.8 cases labelled by path (create: core-only bundle; update: core then `requires` order; replace: unknown name skipped; delete: `requires` emptied; bulk: `gate_errors` empty on the repository; internal: the stale case) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `jsonschema` not installed | import | one blocking finding naming the package |
| Schema missing or not YAML | `workflow_schema` | one blocking finding naming the path |
| Workflow file not JSON | `json.loads` | `workflow_schema` finding; others exempt it |
| `same_as` to alias or missing key | `expandReviews` | file error; default kept |
| `next.phase` unknown; `loads` out of reach | `workflow_refs_resolve` | finding naming file, phase, target |
| `bundles.yaml` invalid; owning skill in 0 or 2 bundles | `load` raises; lookup | reach skipped, one exempt |
| Role inventory, `dependencies.yaml` or `roadmap.yaml` missing or unparseable | `workflow_refs_resolve` | one finding naming it; dependent references skipped |
| A node of the wrong type (`phases` not a list, `loads: 5`) | checks 2.1 to 2.6 | node skipped; `workflow_schema` reports it |
| `requires` names an unknown bundle or core | `plugin_manifests` | skipped; legacy `bundle_requirements` blocks |
| `claude plugin validate` warns or strips `dependencies`; the throw-away install lacks core | task 2.9 | the stage does not merge; owner decides (RISK-9) |
| Navigator and schema disagree | pin tests | `make mods` or `make test` fails naming the case |
| Migration finds no opponent source | builder | report; lead logs a delivery D-n |

## Risks / Trade-offs

- **RISK-1 `jsonschema` missing** (low) → the finding names the fix.
- **RISK-2 Sibling rebases** (high, small): `orca-binding` and later `dependency-lint` touch
  `registry.yaml`, `gen.py` → the later lander rebases.
- **RISK-3 Opponents judged wrong** (medium, small) → the stage-3 report lists each opponent and source.
- **RISK-4 `next` too thin for Orca** (medium) → `orca-binding` extends it additively.
- **RISK-5, RISK-6** Closed 2026-12-16: ids in `requirements.yaml`; `devops-opponents` in the roadmap.
- **RISK-7 Installs change** (certain, medium; DL RISK-1): installing a bundle installs core and
  its required bundles → BU-2's intent; CHANGELOG line; the owner approves before the release (OQ-5).
- **RISK-8 Synced desktop copies** (possible, high; DL RISK-2) → `name@marketplace` is the
  documented synced form; @manual "A synced copy keeps the bundle enabled" before the release.
- **RISK-9 `dependencies` unverified** (unknown, medium; DL RISK-3): an unknown key is stripped, so
  a bundle would install without core; validation proves syntax only → task 2.9 also installs
  `meaningfy-sales` in a throw-away config; a failure stops the stage (plan B is the owner's).

Tests moved: none; `workflow_criteria`, `workflow_lead` and `bundle_requirements` stay legacy.

## Open Questions

- **OQ-1** Should `loads` replace `expect`/`allow` for navigator later? Not here (X-10).
- **OQ-2** A-2: advisory `due` = the task's commit date plus 14 days; the owner may set others.
- **OQ-3** Closed: `jsonschema` approved (X-11).
- **OQ-5** The owner approves the install change and runs the desktop check before the release.

## Delivery decisions

In `evidence/delivery-decisions.md` (the LARGE budget is full).
