> Derives from: EPIC `workflow-contract` (`proposal.md`). Each task: tests first, at most three files (after a navigator edit, `make bundles` and commit the `bundles/meaningfy-navigator/` copy), one behaviour; `· small <n>` marks it for bundling, `n` its added lines outside tests and docs. Impact lines: GitNexus `impact(upstream)` at planning, 64 commits behind, indicative. `make validate` and `make validate-spine` stay green after every task (X-8). X-n, SK-n, SY-n: see `design.md`.

## 1. Stage 1: the schema, defined once, and navigator pinned to it (DEC-2, DEC-6, DEC-10, DEC-11, DEC-14, DEC-15)

- [x] 1.1 Add `jsonschema` to `requirements-dev.txt` and `.github/workflows/validate.yml` · DEC-11 · DEC-15 · small 2
- [x] 1.2 Write `skills/guardrails/assets/schemas/workflow.schema.yaml` (D-1, D-2 keys optional, `$defs/override`) · DEC-14 · small 0
- [x] 1.3 Pin the shape cases: `tests/fixtures/workflow-schema-cases.json`, `workflow-schema-keys.json`, `tests/test_workflow_schema.py` · D-4 · INV-1 · INV-5
- [x] 1.4 Accept and shape-check the phase keys in navigator (`types.d.ts`, `lib/workflow.ts` `phaseError`) · D-2 · D-3 · INV-5 · small 40. Impact: `workflowError` HIGH; d=1 `parseWorkflow`, `resolveWorkflows`; d=2 `workflowsSignal`, `load`
- [x] 1.5 Accept and shape-check `decisions` (`TOP`, `workflowError`) · D-2 · D-3 · small 10. Impact: as 1.4
- [x] 1.6 Add `expandReviews` for `same_as` · D-3 · DEC-10 · INV-4 · small 25. Impact: `parseWorkflow`, `resolveWorkflows` LOW
- [x] 1.7 Export the key sets and test them in `mods/navigator/lib/workflow-schema.test.ts` · D-4 · INV-1 · small 10. Impact: as 1.4
- [x] 1.8 Add the `workflow_schema` check (SY-2, blocking) and its fixture · D-5 · RISK-5 · INV-1

## 2. Stage 2: the phase contract checks, advisory (DEC-13)

Each task: one function in `tools/repo_lint/checks/workflow_contract.py`, its `registry.yaml` row (advisory, `owner: epic-planner`, `due` the task's commit date plus 14 days, OQ-2), its `tests/lint_fixtures/<id>.yaml` with one planted `expect` per path of INV-2 or INV-3, trees carrying the minimal files of D-5. Impact: new symbols only.

- [ ] 2.1 `workflow_phase_contract` (`SK-7`): phase without `loads` or without `next` (INV-2) · small 25
- [ ] 2.2 `workflow_phase_roles` (`SK-5`): phase without `proponent` or `opponent` (INV-2) · small 25
- [ ] 2.3 `workflow_phase_model` (`SK-12`): phase without `model` (INV-2) · small 20
- [ ] 2.4 `workflow_decision_policy` (`SK-6`): workflow without `decisions.escalate` (INV-2) · small 20
- [ ] 2.5 `workflow_refs_resolve` (`SK-4`): `loads` (externals from `dependencies.yaml`, DEC-3), `proponent`, `opponent.role`, `next.phase`, `none_yet` resolve as D-5 states (INV-3) · small 60

## 3. Stage 3: the 9 default files migrate (D-6)

Each task: one workflow file, filled by the D-6 rules; `loads`, `proponent` and `model` follow D-6 mechanically; opponent, `continue` joins and escalations are the task's own list below, each with its source, copied as written. Proponent role and model from `skills/guardrails/assets/role-inventory.json`. Handbook: its "End-to-end workflow" table (`economy-rules` seeds). Done when: the five stage-2 checks report no note for that file, `make mods` (TC-16 and the file's `*-workflow.test.ts`) is green, and the stage report lists each phase's opponent and its source (RISK-3).

- [ ] 3.1 `skills/epic-planning/assets/workflows/epic-shaping.workflow.json` (6 phases; proponent `planner`, `opus`) · small 40
  - opponent: `explore`, `variants`, `decide` → `{human: developer}` (their `criteria.succeeds` name the developer); `propose` → `{human: developer}` (`agents/epic-planner.md` description: "asking the open questions directly"); `design` → `{role: attacker}` (`plan-attacker` attacks `design.md` and `tasks.md`, `agents/plan-attacker.md`); `revise` → `{role: gate-reader}` (`clarity` skill gate)
  - `continue`: explore→variants→decide→propose (handbook row "Shape the EPIC"), design→revise ("Plan and gate"); `propose` → `design` and `revise` → `epic-delivery:ready`, trigger `developer`
  - escalate: the two defaults only
- [ ] 3.2 `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json` (4 phases; proponent `lead`, `sonnet`; `VERY LARGE` and `HUGE` become `{"same_as": "LARGE"}`, re-audit 2.10; INV-4) · small 30
  - opponent: `ready` → `{role: gate-reader}` (DEC-16); `apply` → `{role: reviewer-single}` (`reviews`); `accept` → `{human: developer}` (criteria); `archive` → `{human: developer}` (handbook row "Accept, docs, archive": developer validates)
  - `continue`: accept→archive (same row); `apply` loop note (DEC-17)
  - escalate: the two defaults only
- [ ] 3.3 `skills/technical-writing/assets/workflows/documentation.workflow.json` (5 phases; proponent `lead`) · small 30
  - opponent: `cold-read` → `{role: cold-reader}`; `inventory`, `write`, `verify`, `publish` → `{none_yet: docs-opponents}` (DEC-16; `docs/development/roadmap.md`, post-MVP candidates)
  - `continue`: none; escalate: publishing (`published` gate)
- [ ] 3.4 `skills/architecture/assets/workflows/architecting.workflow.json` (5 phases; proponent `lead`) · small 30
  - opponent: `drivers` → `{human: developer}` (criteria); `use-cases`, `c4`, `decide`, `domain` → `{none_yet: design-opponents}` (roadmap, same section)
  - `continue`: none; escalate: the two defaults only
- [ ] 3.5 `skills/conceptual-modelling/assets/workflows/modelling.workflow.json` (4 phases; proponent `lead`) · small 25
  - opponent: `elicit` → `{human: developer}` (criteria); `validate` → `{human: domain expert}` (criteria: "the domain expert's review"); `model`, `generate` → `{none_yet: design-opponents}`
  - `continue`: none; escalate: the two defaults only
- [ ] 3.6 `skills/meaningfy-release/assets/workflows/release.workflow.json` (6 phases; proponent `lead`) · small 35
  - opponent: all six → `{none_yet: release-opponents}` (DEC-16; roadmap, same section)
  - `continue`: none; escalate: publishing (`published` gate)
- [ ] 3.7 `skills/infrastructure-operations/assets/workflows/devops.workflow.json` (9 phases; proponent `lead`) · small 50
  - opponent: `plan` → `{role: reviewer-single}` (`skills/infrastructure-operations/references/safe-change-protocol.md`, "The reviewer": `infra-reviewer` on the plan before execution); `apply` → `{human: developer}` (`consent` gate); `read`, `triage`, `check`, `dry-run`, `card`, `verify`, `record` → `{none_yet: devops-opponents}` (DEC-16; the lead adds the roadmap row, RISK-6)
  - `continue`: none; escalate: the apply step (`consent` gate)
- [ ] 3.8 `skills/sales-operations/assets/workflows/sales.workflow.json` (4 phases; proponent `proposal`, the role of `proposal-writer`, the first `activate.agents`) · small 25
  - opponent: all four → `{none_yet: commercial-opponents}` (roadmap, same section)
  - `continue`: none; escalate: an offer sent to a client (phase `offer`)
- [ ] 3.9 `skills/contract-practice/assets/workflows/contract.workflow.json` (7 phases; proponent `lead`) · small 40
  - opponent: all seven → `{none_yet: commercial-opponents}`
  - `continue`: none; escalate: signing (phase `sign`)

## 4. Stage 4: blocking and docs

- [ ] 4.1 `tools/repo_lint/registry.yaml`: the five stage-2 rows become `level: blocking` (owner and due removed); precondition: `devops-opponents` is in the roadmap (RISK-6); done when `make lint` is green on the catalogue (X-4; INV-2) · small 0
- [ ] 4.2 `docs/development/mods.md` (Workflow files), `docs/development/workflows.md` (D-8) · small 0
- [ ] 4.3 `CHANGELOG.md` line (workflow schema in core, phase contract, review alias, `jsonschema` dev dependency); `make bundles` and `make skill-inventory`, commit any diff (CO-4) · small 0

## Open todos

- [ ] OQ-1 `loads` in place of `expect`/`allow` for navigator; why: X-10 kept navigator as is.
- [ ] OQ-2 Owner sets other `due` dates for the advisory rows if wanted; why: A-2 is the planner's assumption.
- [x] OQ-3 DEC-15, the `jsonschema` exception to `lint-contract` D-1: decided by the owner (X-11, 2026-12-15).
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
