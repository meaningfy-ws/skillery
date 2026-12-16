> Derives from: EPIC `workflow-contract` (`proposal.md`). Each task: tests first, at most three files (generated files aside: after a navigator edit run `make bundles` and commit the `bundles/meaningfy-navigator/` copy), one behaviour. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: GitNexus `impact(upstream)`, index 64 commits behind HEAD, so indicative; a task creating only new symbols has none; `bundles/` duplicates omitted. `make validate` and `make validate-spine` stay green after every task (X-8).
>
> Ids: DEC-n are `proposal.md#key-decisions`; D-n, INV-n, RISK-n are `design.md#decisions`, `design.md#invariants`, `design.md#risks--trade-offs` (delivery D-9 to D-14 are `evidence/delivery-decisions.md`); X-n are rows of `openspec/changes/archive/2026-12-15-economy-rules/inputs/cross-cutting-decisions.md`; SK-n, SY-n, BU-n are `skills/guardrails/assets/requirements.yaml`; A-2 is `design.md#open-questions` OQ-2.
>
> Re-derived 2026-12-16 after the logged re-shape (`proposal.md#key-decisions` DEC-18 to DEC-22): stage 1 is delivered and untouched; stage 2 gains 2.6 to 2.9, stage 4 its docs; stage 3 is unchanged except its roadmap source (DEC-20).

## 1. Stage 1: the schema, defined once, and navigator pinned to it (`proposal.md#key-decisions` DEC-2, 6, 10, 11, 14, 15)

- [x] 1.1 `requirements-dev.txt`, `.github/workflows/validate.yml`: add `jsonschema` to both install lists (CI's line is today `pip install pyyaml pytest`; owner-approved, X-11) unless `agent-contract` landed it first (then this task only confirms both lines; `proposal.md#key-decisions` DEC-14); acceptance: the CI `validate` job's install line names it and `make validate` is green locally after `pip install -r requirements-dev.txt` (`proposal.md#key-decisions` DEC-11, DEC-15) · small 2
- [x] 1.2 `skills/guardrails/assets/schemas/workflow.schema.yaml` (the folder created if it does not yet exist, `proposal.md#key-decisions` DEC-14): the JSON Schema, written in YAML (X-11), of `design.md#decisions` D-1 with today's keys, the D-2 keys optional, and `$defs/override` with `mode`, `extends` and `required: [name]` only; acceptance: a throw-away `jsonschema` run accepts the 9 default files and the 2 `docs/navigator` overrides · small 0 (data). Impact: new symbols only.
- [x] 1.3 `tests/fixtures/workflow-schema-cases.json`, `tests/fixtures/workflow-schema-keys.json`, `tests/test_workflow_schema.py`: shape cases only (`design.md#decisions` D-4), each with its `origin`: one valid per new key, a name-only override, an `{name, extends, gates}` override, one invalid per D-2 shape rule; the test loads the YAML schema with PyYAML, validates every case, the 9 default files and the 2 overrides, and asserts the keys file equals the schema's property sets and enums (`design.md#invariants` INV-1, INV-5). Impact: new symbols only.
- [x] 1.4 `mods/navigator/types.d.ts` (`Phase`), `mods/navigator/lib/workflow.ts` (`phaseError`), `mods/navigator/lib/workflow.test.ts`: accept and shape-check `loads`, `proponent`, `opponent`, `model`, `next`; an override phase without them loads (`design.md#decisions` D-2, D-3; `design.md#invariants` INV-5) · small 40. Impact:
  - `workflowError` HIGH (processes axis; shared axes LOW), exact; d=1 `parseWorkflow`, `resolveWorkflows`; d=2 `workflowsSignal`, `load` (`workflow-gates.test-helpers.ts`)
- [x] 1.5 `mods/navigator/types.d.ts` (`Workflow`), `lib/workflow.ts` (`TOP`, `workflowError`), `lib/workflow.test.ts`: accept and shape-check `decisions: {escalate: [string] (min 1)}` (`design.md#decisions` D-2, D-3) · small 10. Impact: `workflowError` HIGH, as 1.4.
- [x] 1.6 `mods/navigator/types.d.ts` (`Review`), `lib/workflow.ts` (new `expandReviews`, called in `parseWorkflow` for a file without `extends` and in `resolveWorkflows` after the merge), `lib/workflow.test.ts`: alias to alias, missing key and an override alias with no target of its own are errors; one case per path of `design.md#invariants` INV-4 (`design.md#decisions` D-3; `proposal.md#key-decisions` DEC-10) · small 25. Impact:
  - `parseWorkflow` LOW, exact; d=1 `resolveWorkflows`; d=2 `workflowsSignal`, `load`
  - `resolveWorkflows` LOW (2 direct, 12 impacted; processes axis not enriched)
- [x] 1.7 `lib/workflow.ts` (export `TOP_KEYS`, `PHASE_KEYS`, `TRIGGERS`, `MODELS`), `mods/navigator/lib/workflow-schema.test.ts`: run from the repository root by `make mods` (reads only the two JSON files under `tests/fixtures/`, never the YAML schema; the bundled copy carries no tests); every shape case gets the same verdict from `workflowError` as its section; the four constants equal `workflow-schema-keys.json` (`design.md#decisions` D-4; `design.md#invariants` INV-1) · small 10. Impact: `workflowError` HIGH, as 1.4 (exports only).
- [x] 1.8 `tools/repo_lint/checks/workflow_contract.py` (`workflow_schema`), its `registry.yaml` row (`SY-2`, blocking), `tests/lint_fixtures/workflow_schema.yaml`: first read `openspec/changes/lint-contract/design.md#the-check-contract` (its archive path after archive) and the economy-rules `requirements.yaml` (`design.md#risks--trade-offs` RISK-5); the check loads the YAML schema with PyYAML; trees carry the minimal schema (YAML) of `design.md#decisions` D-5; fail tree one `expect` each for an unknown key, a bad `next.trigger`, a non-JSON file, a missing schema; the missing-package finding (`design.md#invariants` INV-1). Impact: new symbols only.

## 2. Stage 2: the phase contract checks (advisory), the override rule and the rendered dependencies (`proposal.md#key-decisions` DEC-13, DEC-19, DEC-21, DEC-22)

Tasks 2.1 to 2.5: one function in `tools/repo_lint/checks/workflow_contract.py`, its `registry.yaml` row (advisory, `owner: epic-planner`, `due` the task's commit date plus 14 days, `design.md#open-questions` OQ-2), its `tests/lint_fixtures/<id>.yaml` with one planted `expect` per path of `design.md#invariants` INV-2 or INV-3, trees carrying the minimal files of `design.md#decisions` D-5. Impact: new symbols only. Tasks 2.6 to 2.9: their own files and impact below. Order: 2.1 to 2.5, then 2.6 (needs 2.5); 2.7 and 2.8 depend on nothing in this stage; 2.9 needs 2.8.

- [ ] 2.1 `workflow_phase_contract` (`SK-7`, `design.md#decisions` D-5): phase without `loads` or without `next`; a `phases` that is not a list gives no crash (INV-2) · small 25
- [ ] 2.2 `workflow_phase_roles` (`SK-5`, `design.md#decisions` D-5): phase without `proponent` or `opponent`; an `opponent` that is a string gives no crash (INV-2) · small 25
- [ ] 2.3 `workflow_phase_model` (`SK-12`, `design.md#decisions` D-5): phase without `model`; a phase that is not an object gives no crash (INV-2) · small 20
- [ ] 2.4 `workflow_decision_policy` (`SK-6`, `design.md#decisions` D-5): workflow without `decisions.escalate`; a `decisions` that is a list gives no crash (INV-2) · small 20
- [ ] 2.5 `workflow_refs_resolve` (`SK-4`): `loads` (externals from `dependencies.yaml`, `proposal.md#key-decisions` DEC-3), `proponent`, `opponent.role`, `next.phase`, `none_yet` (a change folder other than `archive`, or an `epics[].id` of `openspec/roadmap.yaml`, DEC-20) resolve as `design.md#decisions` D-5 states (INV-3); fail-tree `expect`s also for `none_yet: archive`, each of the three source files missing and each unparseable (one finding naming it, no crash); pass tree: an external named by its `dependencies.yaml` `name`; a phase with `loads: 5` gives no crash and no `workflow_refs_resolve` finding (`design.md#decisions` D-5) · small 60
- [ ] 2.6 `tools/repo_lint/checks/workflow_contract.py` (`workflow_refs_resolve`, the reach rule of `design.md#decisions` D-5), `tests/lint_fixtures/workflow_refs_resolve.yaml`: a resolved `loads` skill outside the workflow's reach set is a finding; fail tree, one `expect` each: a load into a bundle not required, a `<skill>/<path>` load into one, a load into a bundle required only by a required bundle (reach is direct), an external whose `bundle:` is not in the reach set; a load of a skill in no bundle (printed `no bundle`); pass tree: a load into the workflow's own bundle, into core, into a required bundle, an external without `bundle:`, an external whose `bundle:` is in the reach set; exempt, one each: an invalid `bundles.yaml` (reason `invalid: bundle_gates reports it`), an owning skill in no bundle, one in two bundles; acceptance: `design.md#algorithm--approach` example 2 reproduced, and the scenario "A phase loads a skill of a bundle not required" (`specs/workflow-definitions/spec.md`); the catalogue check is stage 3's (no default file has `loads` before it; the 2026-12-16 proxy finds 0 notes, `design.md#context`) (INV-3; `proposal.md#key-decisions` DEC-19) · small 25. Impact: `workflow_refs_resolve` is new in 2.5 (none indexed); reads `tools.bundle_gen.gen.load` without changing it.
- [ ] 2.7 `skills/guardrails/assets/schemas/workflow.schema.yaml` (`$defs/override`), `tests/fixtures/workflow-schema-cases.json`, `tests/lint_fixtures/workflow_schema.yaml`: the three-branch `anyOf` of `design.md#decisions` D-17, taken from how `parseWorkflow` treats a repository file; invalid `repo` cases `{name, gates}` and `{name, mode: strict}` (why "a partial override names extends"); valid `repo` cases a full file without `extends` and a full file with `mode: strict`; the case "override: a mode outside loose and strict" gains `"extends": "documentation"`; the keys file is unchanged; one `workflow_schema` fail `expect` on a `docs/navigator` `{name, gates}` file (the finding names `$`); acceptance: `make test` and `make mods` green, both pin tests agreeing on the four new cases, the 2 `docs/navigator` overrides still valid; the PR body cites issue 574 item 1 (INV-1; `proposal.md#key-decisions` DEC-21) · small 0 (data). Impact: none on indexed symbols (data files).
- [ ] 2.8 `tools/bundle_gen/gen.py` (`CORE_BUNDLE`, `plugin_manifests`), `tests/test_bundle_gen.py`: render `dependencies` as `design.md#decisions` D-15; `test_plugin_manifests` stays as is; new cases, each labelled with its INV-6 path: a core bundle gets no key; create: a bundle with core only; update: core then `requires` in order; replace: an unknown `requires` name skipped; delete: `requires` emptied leaves core only; a `requires` without a core bundle in the tree; `requires: [meaningfy-core]` not written twice; bulk: `gate_errors` empty on the repository after `make bundles`; internal: a stale manifest caught by `gate_errors` (`design.md#invariants` INV-6); then `make bundles` and commit the 8 changed `bundles/*/.claude-plugin/plugin.json`; acceptance: scenarios "A bundle with requirements", "A hand-edited manifest", "Core is rendered explicitly" (`specs/catalogue-governance/spec.md`), `design.md#algorithm--approach` example 3 in the committed devops manifest · small 15. Impact:
  - `plugin_manifests` LOW, exact; 2 direct, 5 impacted; process `main` (`tools/bundle_gen/__main__.py`); index 62 commits behind
- [ ] 2.9 @manual, no file (the stage report), after 2.8, from the repository root: (1) `for b in bundles/*/; do claude plugin validate "$b"; done`; (2) `export CLAUDE_CONFIG_DIR="$(mktemp -d)"`, `claude plugin marketplace add "$PWD"`, `claude plugin install meaningfy-sales@meaningfy-skillery`, `claude plugin list`, then `unset CLAUDE_CONFIG_DIR`; a stripped key shows as a validate warning on `dependencies` or as a missing dependency in the list; acceptance: the @manual scenarios "claude plugin validate accepts `dependencies`" and "A throw-away install pulls the dependencies" (`specs/catalogue-governance/spec.md`), the report pasting the 9 runs and the list; a warning, a stripped key or a missing dependency stops the stage before its merge, for the owner (`design.md#risks--trade-offs` RISK-9). Calls no model.

## 3. Stage 3: the 9 default files migrate (`design.md#decisions` D-6)

Each task: one workflow file, filled by the D-6 rules; `loads`, `proponent` and `model` follow D-6 mechanically; opponent, `continue` joins and escalations are the task's own list below, each with its source, copied as written. Proponent role and model from `skills/guardrails/assets/role-inventory.json`. Handbook: `openspec/changes/archive/2026-12-15-economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md#end-to-end-workflow-brainstorm-to-merge`. Every `none_yet` id below is an epic id of `openspec/roadmap.yaml` (DEC-20). Acceptance: the five stage-2 checks (reach included) report no note for that file, `make mods` (TC-16 and the file's `*-workflow.test.ts`) green, and the stage report lists each phase's opponent and its source (`design.md#risks--trade-offs` RISK-3).

- [ ] 3.1 `skills/epic-planning/assets/workflows/epic-shaping.workflow.json` (6 phases; proponent `planner`, `opus`) · small 40
  - opponent: `explore`, `variants`, `decide` → `{human: developer}` (their `criteria.succeeds` name the developer); `propose` → `{human: developer}` (`agents/epic-planner.md` description: "asking the open questions directly"); `design` → `{role: attacker}` (`plan-attacker` attacks `design.md` and `tasks.md`, `agents/plan-attacker.md`); `revise` → `{role: gate-reader}` (`clarity` skill gate)
  - `continue`: explore→variants→decide→propose (handbook row "Shape the EPIC"), design→revise ("Plan and gate"); `propose` → `design` and `revise` → `epic-delivery:ready`, trigger `developer`
  - escalate: the two defaults only
- [ ] 3.2 `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json` (4 phases; proponent `lead`, `sonnet`; `VERY LARGE` and `HUGE` become `{"same_as": "LARGE"}`, re-audit 2.10; INV-4) · small 30
  - opponent: `ready` → `{role: gate-reader}` (`proposal.md#key-decisions` DEC-16); `apply` → `{role: reviewer-single}` (`reviews`); `accept` → `{human: developer}` (criteria); `archive` → `{human: developer}` (handbook row "Accept, docs, archive": developer validates)
  - `continue`: accept→archive (same row); `apply` loop note (`proposal.md#key-decisions` DEC-17)
  - escalate: the two defaults only
- [ ] 3.3 `skills/technical-writing/assets/workflows/documentation.workflow.json` (5 phases; proponent `lead`) · small 30
  - opponent: `cold-read` → `{role: cold-reader}`; `inventory`, `write`, `verify`, `publish` → `{none_yet: phase-opponents}` (DEC-16, DEC-23; `openspec/roadmap.yaml`)
  - `continue`: none; escalate: publishing (`published` gate)
- [ ] 3.4 `skills/architecture/assets/workflows/architecting.workflow.json` (5 phases; proponent `lead`) · small 30
  - opponent: `drivers` → `{human: developer}` (criteria); `use-cases`, `c4`, `decide`, `domain` → `{none_yet: phase-opponents}` (DEC-23)
  - `continue`: none; escalate: the two defaults only
- [ ] 3.5 `skills/conceptual-modelling/assets/workflows/modelling.workflow.json` (4 phases; proponent `lead`) · small 25
  - opponent: `elicit` → `{human: developer}` (criteria); `validate` → `{human: domain expert}` (criteria: "the domain expert's review"); `model`, `generate` → `{none_yet: phase-opponents}` (DEC-23)
  - `continue`: none; escalate: the two defaults only
- [ ] 3.6 `skills/meaningfy-release/assets/workflows/release.workflow.json` (6 phases; proponent `lead`) · small 35
  - opponent: all six → `{none_yet: phase-opponents}` (DEC-16, DEC-23)
  - `continue`: none; escalate: publishing (`published` gate)
- [ ] 3.7 `skills/infrastructure-operations/assets/workflows/devops.workflow.json` (9 phases; proponent `lead`) · small 50
  - opponent: `plan` → `{role: reviewer-single}` (`skills/infrastructure-operations/references/safe-change-protocol.md#the-reviewer`: `infra-reviewer` on the plan before execution); `apply` → `{human: developer}` (`consent` gate); `read`, `triage`, `check`, `dry-run`, `card`, `verify`, `record` → `{none_yet: phase-opponents}` (DEC-16, DEC-23)
  - `continue`: none; escalate: the apply step (`consent` gate)
- [ ] 3.8 `skills/sales-operations/assets/workflows/sales.workflow.json` (4 phases; proponent `proposal`, the role of `proposal-writer`, the first `activate.agents`) · small 25
  - opponent: all four → `{none_yet: commercial-opponents}` (roadmap, same anchor)
  - `continue`: none; escalate: an offer sent to a client (phase `offer`)
- [ ] 3.9 `skills/contract-practice/assets/workflows/contract.workflow.json` (7 phases; proponent `lead`) · small 40
  - opponent: all seven → `{none_yet: commercial-opponents}`
  - `continue`: none; escalate: signing (phase `sign`)

## 4. Stage 4: blocking and docs

- [ ] 4.1 `tools/repo_lint/registry.yaml`: the five stage-2 rows become `level: blocking` (owner and due removed; `design.md#decisions` D-5, D-8); acceptance: `make lint` green on the catalogue (X-4; `design.md#invariants` INV-2, INV-3) · small 0
- [ ] 4.2 `docs/development/mods.md` (Workflow files), `docs/development/workflows.md` (the phase contract and the reach rule, `design.md#decisions` D-8), `docs/development/governance.md` (where it describes `requires`: each non-core manifest declares core and its `requires`, by link to `specs/catalogue-governance/spec.md`; restates no rule) · small 0
- [ ] 4.3 `CHANGELOG.md` lines (workflow schema in core, phase contract, review alias, `jsonschema` dev dependency; installing a bundle now installs core and its required bundles, `design.md#risks--trade-offs` RISK-7); `make bundles` and `make skill-inventory`, commit any diff (CO-4) · small 0

## Open todos

- [ ] OQ-1 `loads` in place of `expect`/`allow` for navigator; why: X-10 kept navigator as is (`design.md#open-questions`).
- [ ] OQ-2 Owner sets other `due` dates for the advisory rows if wanted; why: A-2 is the planner's assumption (`design.md#open-questions`).
- [x] OQ-3 DEC-15, the `jsonschema` exception to `openspec/changes/lint-contract/design.md#decisions` D-1: decided by the owner (X-11, 2026-12-15).
- [ ] OQ-4 Owner validates DEC-2 to DEC-17 and the scenarios (R-0033 skip); why: decided by recommendation while away (`inputs/qa.md`).
- [x] OQ-5 The `jsonschema` dev and CI dependency (DEC-11): decided by the owner (X-11, 2026-12-15).
- [ ] OQ-6 Owner reviews the stage-3 opponent lists (RISK-3) and the DEC-16 post-MVP ids, now `phase-opponents` and `commercial-opponents` (DEC-23).
- [ ] OQ-7 Owner validates the 2026-12-16 re-shape, DEC-18 to DEC-22, and the moved scenarios; why: decided by recommendation (`inputs/qa.md#round-5-2026-12-16-group-c-merge`).
- [ ] OQ-8 Owner approves the install change and runs the @manual "A synced copy keeps the bundle enabled" before the next release (`design.md#open-questions` OQ-5; RISK-7, RISK-8).
- [ ] Issue 574 items 2 to 7 (stage 1 review floor) stay open in the issue; item 1 is task 2.7 (DEC-21; R-0012).

## Roadmap

- [x] 1.1 · 1.2 · 1.3 · 1.4 · 1.5 · 1.6 · 1.7 · 1.8
- [ ] 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6 · 2.7 · 2.8 · 2.9 · 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 3.6 · 3.7 · 3.8 · 3.9 · 4.1 · 4.2 · 4.3

Stage sizes against `small_stage.max_added_lines` (150): stage 2 about 190 lines and holds the riskiest tasks (2.8 and 2.9, an install change with a stop rule), so it merges with nothing; stage 3 about 305; stage 4 0. Stage order 2, 3, 4.

## Verification

`make validate` and `make validate-spine` green on each stage's head commit (X-8, local gates);
`openspec validate workflow-contract --strict`; the stage report records `make lint`'s time (LI-8);
the clarity gate in `evidence/clarity-gate.md`. No task spends on models or paid runs and none is
gated on an approval row (X-12): every check is local (`make`, `pytest`, `node --test`, and the
local `claude plugin validate` and throw-away install of task 2.9, which call no model).
