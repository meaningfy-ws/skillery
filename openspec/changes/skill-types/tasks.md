> Derives from: EPIC `skill-types` (`proposal.md`). Each task: tests first, one behaviour, at most three files apart from generated ones (`docs/skill-inventory.md`, `bundles/`, the class-view SVG) and the DEC-12 migration tasks. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: GitNexus `impact(upstream)`, index 64 commits behind HEAD, so indicative; a task creating only new symbols has none. `make validate` green after every task. References: A-1 is `design.md#context`; `X-n` are rows of `../economy-rules/inputs/cross-cutting-decisions.md`; `lint-contract` DEC-n are in `../lint-contract/proposal.md#key-decisions`.

## 1. Stage 1: tooling ready for types, no skill touched (DEC-2, 3, 4, 7, 8, 9, 13)

- [ ] 1.1 `facets.yaml`, `tools/skill_inventory.py`, `tests/test_skill_inventory.py` (+ `docs/skill-inventory.md` regenerated): add `skill_facets.type`, remove `posture` from `facets:`; the generator reads `skill_facets` (skill `type` column and table, `facet_gaps` on an unknown skill type only), and renders `## Type work list` (mixed skills; methodologies without a workflow file); tests: a planted mixed skill and a methodology without a workflow file appear; an unknown type fails generation; an untyped skill renders `—` and generation succeeds (`design.md#d-1-vocabulary-dec-3-dec-4`, `design.md#d-6-catalogue-map-dec-7`). Impact:
  - `load_facets` LOW; d=1 `generate`, `generate_use_cases`; d=2 `_outputs`
  - `render_by_facet` LOW; d=1 `render`; d=2 `generate`
  - `facet_gaps` (not run; reached from `generate` only, as above)
- [ ] 1.2 `tests/test_requirements_catalogue.py`: first read economy-rules' archived design for the `types:` shape; then INV-5, the names of `skill_facets.type` equal those of `requirements.yaml` `types:` (`design.md#d-1-vocabulary-dec-3-dec-4`, A-1 in `design.md#context`, `../economy-rules/design.md#d-1-the-catalogue-file`, RISK-1). Impact: new test only · small 0
- [ ] 1.3 `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`, `tests/test_lint_contract.py`: `_procedures` reads `disable-model-invocation: true`; delete `skill_invocation`, `INVOCATIONS` and the five `skill_invocation` tests; the preload tests plant the flag instead of `invocation: procedure`; add the INV-6 pin (real hidden set equals the six names); re-take the legacy snapshots if they change, logged as a `D-n` (`design.md#d-3-procedures-by-the-flag-dec-2-dec-9`, INV-6, RISK-6). Impact:
  - `_procedures` LOW; d=1 `procedure_preload`, `probe_coverage` (after lint-contract); d=2 three preload tests
  - `skill_invocation` MEDIUM, exact; d=1 its five tests only (deleted with it) · small 5
- [ ] 1.4 `tools/repo_lint/checks/skill_types.py` `skill_type_declared`, its `registry.yaml` row (`SK-1`, **advisory**, owner `skill-types lead`, `due` per DEC-13), `tests/lint_fixtures/skill_type_declared.yaml`. Pass tree: `facets.yaml` with `skill_facets.type`, a methodology `SKILL.md` with `assets/workflows/w.workflow.json`, a practice `SKILL.md` without one, an agent `.md` with five facets and `type: lead`, and a skill with `type: [a, b]` listed exempt. Fail tree: one planted file and `expect` per D-4 row and per INV-1, INV-2, INV-4 path; a second fail tree without `facets.yaml` expects the single `facets.yaml` finding (`design.md#d-4-skill_type_declared-dec-8-sk-1`). Impact: new symbols only.

## 2. Stage 2: the migration, by bundle, and the caps by type (DEC-5, DEC-6, DEC-9, DEC-12)

Tasks 2.1 to 2.6 each edit the frontmatters listed (`type` in, `invocation` and `posture` out; agents
`posture` out), run `make skill-inventory` and `make bundles` and commit any change, and change no
`description:` line. The `skill_type_declared` notes for the bundle drop to zero. Each task cites
`design.md#d-2-classification-t-1-dec-5-dec-6` (the edit) and `design.md#d-8-plan-deviations` (DEC-12).

- [x] 2.1 `meaningfy-core`. methodology: `technical-writing`, `skillery-feedback`, `rulebook`, `rule-learner`, `rule-steward`, `skill-orchestration`; policy: `writing-antipatterns`, `meaningfy-voice`, `guardrails`; practice: `explanatory-writing`, `meaningfy-git-workflow`, `corpus-repository`, `test-strategy`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`; agents: `technical-writer`, `adversarial-reader` (`design.md#d-2-classification-t-1-dec-5-dec-6`) · small 0
- [x] 2.2 `meaningfy-building`. methodology: `epic-planning`, `epic-delivery`, `session-retrospective`, `meaningfy-release`; policy: `stage-check`; practice: `spec-stewardship`, `clarity-gate`, `bdd-gherkin`, `meaningfy-code-review`, `cosmic-python`, `test-suite-care`, `ui-testing`, `project-setup`, `ci-cd-delivery` (`design.md#d-2-classification-t-1-dec-5-dec-6`) · small 0
- [x] 2.3 `meaningfy-architecture`, `meaningfy-consulting`, `meaningfy-legal`. methodology: `architecture`, `conceptual-modelling`, `contract-practice`; policy: `modelling-conventions`; practice: `linkml-engineering`, `formal-reasoning`, `semantic-consulting-coach`, `decision-package`, `executive-communication` (`design.md#d-2-classification-t-1-dec-5-dec-6`) · small 0
- [x] 2.4 `meaningfy-sales`, `meaningfy-devops`. methodology: `sales-operations`, `infrastructure-operations`; policy: `sales-pipeline-custody`, `sales-accounts`, `infrastructure-security`; practice: `proposal-writing`, `estimation`, `sales-qualification`, `sales-conversations`, `stack-operations`, `service-reliability` (`design.md#d-2-classification-t-1-dec-5-dec-6`) · small 0
- [x] 2.5 `vault-assistant`. policy: `vault-conventions`; practice: `vault-setup`, `vault-project`, `vault-resume`, `vault-capture`, `vault-promote`, `vault-tidy`, `vault-planning`, `vault-daily` (`design.md#d-2-classification-t-1-dec-5-dec-6`) · small 0
- [ ] 2.6 agents, `posture` out: `epic-planner`, `team-lead`, `implementer`, `code-reviewer`, `verifier`, `plan-attacker`, `gate-runner`, `release-manager`, `system-architect`, `conceptual-modeller`, `proposal-writer`, `sales-agent`, `devops-engineer`, `ops-watch`, `infra-reviewer`, `lawyer` (`design.md#d-2-classification-t-1-dec-5-dec-6`, `design.md#d-1-vocabulary-dec-3-dec-4`) · small 0
- [ ] 2.7 `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`, `tests/test_lint_contract.py`: remove the legacy `description_caps`, `_invocation`, the cap constants and the five cap tests (the id must be free before 2.8 registers it, DEC-11 of `lint-contract`, `../lint-contract/proposal.md#key-decisions`); re-take the legacy snapshots if they change, logged (`design.md#d-5-description_caps-on-the-contract-dec-9-sk-3-blocking`, RISK-6). Impact:
  - `description_caps` MEDIUM, exact; d=1 its five tests (their cases move to 2.8's fixture)
  - `_invocation`: no reader left after 1.3 and this task · small 0
- [ ] 2.8 `tools/repo_lint/checks/listing.py` `description_caps`, its `registry.yaml` row (`SK-3`, blocking), `tests/lint_fixtures/description_caps.yaml`. Pass tree: `bundles.yaml` naming the skills, `SKILL.md` files for a policy at 200, a practice at 320, a hidden skill at 900 (exempt) and an untyped one (exempt). Fail tree: one `expect` each for policy 201, practice 321 and a 900-character practice with the flag removed (on their `SKILL.md`) and sum 19,001 (on `bundles.yaml`); a pass tree without `bundles.yaml` lists the sum exempt (`design.md#d-5-description_caps-on-the-contract-dec-9-sk-3-blocking`, INV-3). Impact: new symbols only.

## 3. Stage 3: the check blocking, and the docs (DEC-8, 10)

- [ ] 3.1 `tools/repo_lint/registry.yaml` (`skill_type_declared` level `blocking`, `owner` and `due` removed), `docs/development/skill-template.md` (`type: <type>`, no `posture`), so a new skill starts valid the day the check blocks (`design.md#d-4-skill_type_declared-dec-8-sk-1`) · small 1
- [ ] 3.2 `docs/development/README.md` (§2 caps by type, §3 the type rule in place of the posture paragraph), `docs/development/creating-skills.md` (step 4, caps, facet list), `CHANGELOG.md` (one line, **BREAKING** for `metadata.invocation` and `metadata.posture`) (`design.md#d-7-the-type-rule-replaces-the-posture-rule-dec-10`) · small 0
- [ ] 3.3 `docs/development/agent-template.md` (no `posture`), `docs/development/catalogue-architecture.class.puml` (`type` for skills, no `posture`) and its SVG re-rendered with `plantuml` (`design.md#d-1-vocabulary-dec-3-dec-4`) · small 0

## Open todos

- [x] OQ-1 Owner confirms the T-1 classification once, notably the governance six as methodologies and `skillery-feedback`; why: outline item 2, DEC-5 by recommendation (`design.md#d-2-classification-t-1-dec-5-dec-6`). (owner accepted the recommendation, 2026-12-15)
- [x] OQ-2 Owner validates DEC-2 to DEC-12 and DEC-13's no-go exception (a lead decision); why: decided by recommendation while away (`inputs/qa.md`). (owner accepted the recommendation, 2026-12-15)
- [ ] OQ-3 Owner: make "a methodology owns a workflow file" a check, with a due date, once the governance six have workflows; why: DEC-7, DEC-8 (`design.md#open-questions`).
- [ ] OQ-4 Whether single-file templates make a skill mixed; why: DEC-6 counts folders only. No owner yet: `template-split` is a post-MVP candidate with no proposal (`docs/development/roadmap.md`) (`design.md#open-questions`).
- [ ] OQ-5 `evaluate-catalogue` planner: replace its D-7 "revision by posture" with the type rule on rebase; why: RISK-4.
- [x] OQ-6 Owner validates the reading of X-5: `invocation` retires by mapping, not as a facet, and `type` sits in a separate `skill_facets:` block, a literal deviation from "added to `facets.yaml` as the facet `type`" (DEC-3); why: `inputs/qa.md` finding 2, OQ-6. (owner accepted the recommendation, 2026-12-15)

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6 · 2.7 · 2.8 · 3.1 · 3.2 · 3.3

## Verification

`make validate` and `make validate-spine` green on each stage's head commit (X-8, local gates);
`openspec validate skill-types --strict`; the stage 2 report shows that no description changed:
`git diff <base> -- 'skills/*/SKILL.md' | grep '^[-+]description:'` is empty, `<base>` being the
stage branch's merge-base with `develop` before 2.1; the exempt list is empty by plan, and any entry
needs a logged `D-n`; the clarity gate in `evidence/clarity-gate.md`.
