> Derives from: EPIC `workflow-contract` (`proposal.md`). Each task: tests first, at most three files (generated files aside: after a navigator edit run `make bundles` and commit the `bundles/meaningfy-navigator/` copy), one behaviour. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: GitNexus `impact(upstream)`, index 64 commits behind HEAD, so indicative; a task creating only new symbols has none; `bundles/` duplicates omitted. `make validate` and `make validate-spine` stay green after every task (X-8).
>
> Ids: DEC-n are `proposal.md#key-decisions`; D-n, INV-n, RISK-n are `design.md#decisions`, `design.md#invariants`, `design.md#risks--trade-offs`; X-n are rows of `openspec/changes/economy-rules/inputs/cross-cutting-decisions.md`; SK-n, SY-n are `openspec/changes/economy-rules/design.md#d-2-the-id-set`; A-2 is `design.md#open-questions` OQ-2.

## 1. Stage 1: the schema, defined once, and navigator pinned to it (`proposal.md#key-decisions` DEC-2, 6, 10, 11, 14, 15)

- [ ] 1.1 `requirements-dev.txt`, `.github/workflows/validate.yml`: add `jsonschema` to both install lists (CI's line is today `pip install pyyaml pytest`; owner-approved, X-11) unless `agent-contract` landed it first (then this task only confirms both lines; `proposal.md#key-decisions` DEC-14); acceptance: the CI `validate` job's install line names it and `make validate` is green locally after `pip install -r requirements-dev.txt` (`proposal.md#key-decisions` DEC-11, DEC-15) · small 2
- [ ] 1.2 `skills/guardrails/assets/schemas/workflow.schema.yaml` (the folder created if it does not yet exist, `proposal.md#key-decisions` DEC-14): the JSON Schema, written in YAML (X-11), of `design.md#decisions` D-1 with today's keys, the D-2 keys optional, and `$defs/override` with `mode`, `extends` and `required: [name]` only; acceptance: a throw-away `jsonschema` run accepts the 9 default files and the 2 `docs/navigator` overrides · small 0 (data). Impact: new symbols only.
- [ ] 1.3 `tests/fixtures/workflow-schema-cases.json`, `tests/fixtures/workflow-schema-keys.json`, `tests/test_workflow_schema.py`: shape cases only (`design.md#decisions` D-4), each with its `origin`: one valid per new key, a name-only override, an `{name, extends, gates}` override, one invalid per D-2 shape rule; the test loads the YAML schema with PyYAML, validates every case, the 9 default files and the 2 overrides, and asserts the keys file equals the schema's property sets and enums (`design.md#invariants` INV-1, INV-5). Impact: new symbols only.
- [ ] 1.4 `mods/navigator/types.d.ts` (`Phase`), `mods/navigator/lib/workflow.ts` (`phaseError`), `mods/navigator/lib/workflow.test.ts`: accept and shape-check `loads`, `proponent`, `opponent`, `model`, `next`; an override phase without them loads (`design.md#decisions` D-2, D-3; `design.md#invariants` INV-5) · small 40. Impact:
  - `workflowError` HIGH (processes axis; shared axes LOW), exact; d=1 `parseWorkflow`, `resolveWorkflows`; d=2 `workflowsSignal`, `load` (`workflow-gates.test-helpers.ts`)
- [ ] 1.5 `mods/navigator/types.d.ts` (`Workflow`), `lib/workflow.ts` (`TOP`, `workflowError`), `lib/workflow.test.ts`: accept and shape-check `decisions: {escalate: [string] (min 1)}` (`design.md#decisions` D-2, D-3) · small 10. Impact: `workflowError` HIGH, as 1.4.
- [ ] 1.6 `mods/navigator/types.d.ts` (`Review`), `lib/workflow.ts` (new `expandReviews`, called in `parseWorkflow` for a file without `extends` and in `resolveWorkflows` after the merge), `lib/workflow.test.ts`: alias to alias, missing key and an override alias with no target of its own are errors; one case per path of `design.md#invariants` INV-4 (`design.md#decisions` D-3; `proposal.md#key-decisions` DEC-10) · small 25. Impact:
  - `parseWorkflow` LOW, exact; d=1 `resolveWorkflows`; d=2 `workflowsSignal`, `load`
  - `resolveWorkflows` LOW (2 direct, 12 impacted; processes axis not enriched)
- [ ] 1.7 `lib/workflow.ts` (export `TOP_KEYS`, `PHASE_KEYS`, `TRIGGERS`, `MODELS`), `mods/navigator/lib/workflow-schema.test.ts`: run from the repository root by `make mods` (reads only the two JSON files under `tests/fixtures/`, never the YAML schema; the bundled copy carries no tests); every shape case gets the same verdict from `workflowError` as its section; the four constants equal `workflow-schema-keys.json` (`design.md#decisions` D-4; `design.md#invariants` INV-1) · small 10. Impact: `workflowError` HIGH, as 1.4 (exports only).
- [ ] 1.8 `tools/repo_lint/checks/workflow_contract.py` (`workflow_schema`), its `registry.yaml` row (`SY-2`, blocking), `tests/lint_fixtures/workflow_schema.yaml`: first read `openspec/changes/lint-contract/design.md#the-check-contract` (its archive path after archive) and the economy-rules `requirements.yaml` (`design.md#risks--trade-offs` RISK-5); the check loads the YAML schema with PyYAML; trees carry the minimal schema (YAML) of `design.md#decisions` D-5; fail tree one `expect` each for an unknown key, a bad `next.trigger`, a non-JSON file, a missing schema; the missing-package finding (`design.md#invariants` INV-1). Impact: new symbols only.

## 2. Stage 2: the phase contract checks, advisory (`proposal.md#key-decisions` DEC-13)

Each task: one function in `tools/repo_lint/checks/workflow_contract.py`, its `registry.yaml` row (advisory, `owner: epic-planner`, `due` the task's commit date plus 14 days, `design.md#open-questions` OQ-2), its `tests/lint_fixtures/<id>.yaml` with one planted `expect` per path of `design.md#invariants` INV-2 or INV-3, trees carrying the minimal files of `design.md#decisions` D-5. Impact: new symbols only.

- [ ] 2.1 `workflow_phase_contract` (`SK-7`): phase without `loads` or without `next` (INV-2) · small 25
- [ ] 2.2 `workflow_phase_roles` (`SK-5`): phase without `proponent` or `opponent` (INV-2) · small 25
- [ ] 2.3 `workflow_phase_model` (`SK-12`): phase without `model` (INV-2) · small 20
- [ ] 2.4 `workflow_decision_policy` (`SK-6`): workflow without `decisions.escalate` (INV-2) · small 20
- [ ] 2.5 `workflow_refs_resolve` (`SK-4`): `loads` (externals from `dependencies.yaml`, `proposal.md#key-decisions` DEC-3), `proponent`, `opponent.role`, `next.phase`, `none_yet` resolve as `design.md#decisions` D-5 states (INV-3) · small 60

## 3. Stage 3: the 9 default files migrate (`design.md#decisions` D-6)

Each task: one workflow file, filled by the D-6 rules; `loads`, `proponent` and `model` follow D-6 mechanically; opponent, `continue` joins and escalations are the task's own list below, each with its source, copied as written. Proponent role and model from `skills/guardrails/assets/role-inventory.json`. Handbook: `openspec/changes/economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md#end-to-end-workflow-brainstorm-to-merge`. Acceptance: the five stage-2 checks report no note for that file, `make mods` (TC-16 and the file's `*-workflow.test.ts`) green, and the stage report lists each phase's opponent and its source (`design.md#risks--trade-offs` RISK-3).

- [ ] 3.1 `skills/epic-planning/assets/workflows/epic-shaping.workflow.json` (6 phases; proponent `planner`, `opus`) · small 40
  - opponent: `explore`, `variants`, `decide` → `{human: developer}` (their `criteria.succeeds` name the developer); `propose` → `{human: developer}` (`agents/epic-planner.md` description: "asking the open questions directly"); `design` → `{role: attacker}` (`plan-attacker` attacks `design.md` and `tasks.md`, `agents/plan-attacker.md`); `revise` → `{role: gate-reader}` (`clarity` skill gate)
  - `continue`: explore→variants→decide→propose (handbook row "Shape the EPIC"), design→revise ("Plan and gate"); `propose` → `design` and `revise` → `epic-delivery:ready`, trigger `developer`
  - escalate: the two defaults only
- [ ] 3.2 `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json` (4 phases; proponent `lead`, `sonnet`; `VERY LARGE` and `HUGE` become `{"same_as": "LARGE"}`, re-audit 2.10; INV-4) · small 30
  - opponent: `ready` → `{role: gate-reader}` (`proposal.md#key-decisions` DEC-16); `apply` → `{role: reviewer-single}` (`reviews`); `accept` → `{human: developer}` (criteria); `archive` → `{human: developer}` (handbook row "Accept, docs, archive": developer validates)
  - `continue`: accept→archive (same row); `apply` loop note (`proposal.md#key-decisions` DEC-17)
  - escalate: the two defaults only
- [ ] 3.3 `skills/technical-writing/assets/workflows/documentation.workflow.json` (5 phases; proponent `lead`) · small 30
  - opponent: `cold-read` → `{role: cold-reader}`; `inventory`, `write`, `verify`, `publish` → `{none_yet: docs-opponents}` (DEC-16; `docs/development/roadmap.md#after-the-mvp-candidates-no-proposal-yet`)
  - `continue`: none; escalate: publishing (`published` gate)
- [ ] 3.4 `skills/architecture/assets/workflows/architecting.workflow.json` (5 phases; proponent `lead`) · small 30
  - opponent: `drivers` → `{human: developer}` (criteria); `use-cases`, `c4`, `decide`, `domain` → `{none_yet: design-opponents}` (roadmap, same anchor)
  - `continue`: none; escalate: the two defaults only
- [ ] 3.5 `skills/conceptual-modelling/assets/workflows/modelling.workflow.json` (4 phases; proponent `lead`) · small 25
  - opponent: `elicit` → `{human: developer}` (criteria); `validate` → `{human: domain expert}` (criteria: "the domain expert's review"); `model`, `generate` → `{none_yet: design-opponents}`
  - `continue`: none; escalate: the two defaults only
- [ ] 3.6 `skills/meaningfy-release/assets/workflows/release.workflow.json` (6 phases; proponent `lead`) · small 35
  - opponent: all six → `{none_yet: release-opponents}` (DEC-16; roadmap, same anchor)
  - `continue`: none; escalate: publishing (`published` gate)
- [ ] 3.7 `skills/infrastructure-operations/assets/workflows/devops.workflow.json` (9 phases; proponent `lead`) · small 50
  - opponent: `plan` → `{role: reviewer-single}` (`skills/infrastructure-operations/references/safe-change-protocol.md#the-reviewer`: `infra-reviewer` on the plan before execution); `apply` → `{human: developer}` (`consent` gate); `read`, `triage`, `check`, `dry-run`, `card`, `verify`, `record` → `{none_yet: devops-opponents}` (DEC-16; the lead adds the roadmap row, RISK-6)
  - `continue`: none; escalate: the apply step (`consent` gate)
- [ ] 3.8 `skills/sales-operations/assets/workflows/sales.workflow.json` (4 phases; proponent `proposal`, the role of `proposal-writer`, the first `activate.agents`) · small 25
  - opponent: all four → `{none_yet: commercial-opponents}` (roadmap, same anchor)
  - `continue`: none; escalate: an offer sent to a client (phase `offer`)
- [ ] 3.9 `skills/contract-practice/assets/workflows/contract.workflow.json` (7 phases; proponent `lead`) · small 40
  - opponent: all seven → `{none_yet: commercial-opponents}`
  - `continue`: none; escalate: signing (phase `sign`)

## 4. Stage 4: blocking and docs

- [ ] 4.1 `tools/repo_lint/registry.yaml`: the five stage-2 rows become `level: blocking` (owner and due removed); precondition: `devops-opponents` is in the roadmap (`design.md#risks--trade-offs` RISK-6); acceptance: `make lint` green on the catalogue (X-4; `design.md#invariants` INV-2) · small 0
- [ ] 4.2 `docs/development/mods.md` (Workflow files), `docs/development/workflows.md` (`design.md#decisions` D-8) · small 0
- [ ] 4.3 `CHANGELOG.md` line (workflow schema in core, phase contract, review alias, `jsonschema` dev dependency); `make bundles` and `make skill-inventory`, commit any diff (CO-4) · small 0

## Open todos

- [ ] OQ-1 `loads` in place of `expect`/`allow` for navigator; why: X-10 kept navigator as is (`design.md#open-questions`).
- [ ] OQ-2 Owner sets other `due` dates for the advisory rows if wanted; why: A-2 is the planner's assumption (`design.md#open-questions`).
- [x] OQ-3 DEC-15, the `jsonschema` exception to `openspec/changes/lint-contract/design.md#decisions` D-1: decided by the owner (X-11, 2026-12-15).
- [ ] OQ-4 Owner validates DEC-2 to DEC-17 and the scenarios (R-0033 skip); why: decided by recommendation while away (`inputs/qa.md`).
- [x] OQ-5 The `jsonschema` dev and CI dependency (DEC-11): decided by the owner (X-11, 2026-12-15).
- [ ] OQ-6 Owner reviews the stage-3 opponent lists (RISK-3) and the DEC-16 post-MVP ids, including `devops-opponents`.

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 1.5 · 1.6 · 1.7 · 1.8 · 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 3.6 · 3.7 · 3.8 · 3.9 · 4.1 · 4.2 · 4.3

## Verification

`make validate` and `make validate-spine` green on each stage's head commit (X-8, local gates);
`openspec validate workflow-contract --strict`; the stage report records `make lint`'s time (LI-8);
the clarity gate in `evidence/clarity-gate.md`. No task spends on models or paid runs and none is
gated on an approval row (X-12): every check is local (`make`, `pytest`, `node --test`).
