> Derives from: EPIC `agent-contract` (`proposal.md`). Each task: tests first, at most three files (generated `bundles/` output aside), one behaviour. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: GitNexus `impact(upstream)`, index 64 commits behind HEAD, so indicative; a task creating only new symbols, or editing only data and Markdown, has none. After every agent edit `make bundles`; `make lint` and `make test` stay green after every task. Agents edited by the archived `economy-rules` (`adversarial-reader`, `proposal-writer`, `lawyer`, `sales-agent`) are re-measured against the 40-line cap at task start.

## 1. Stage 1: the schema and the frontmatter check (DEC-2, 5, 6, 7, 12, 13)

- [x] 1.1 `requirements-dev.txt`, `.github/workflows/validate.yml`: `jsonschema` added to both (owner-approved, X-11); skipped as a logged `D-n` when `workflow-contract` has landed it (`design.md#d-2`, DEC-5, DEC-6) · small 2
- [x] 1.2 `skills/guardrails/assets/schemas/agent.schema.yaml`, `tests/test_agent_schema.py`: the D-1 schema, JSON Schema written in YAML (X-11); `check_schema` passes; the enum pins to `bundle_gen.AGENT_TYPES`, `MODEL_ALIASES` and lint `_EFFORTS`, one example each for an added and a removed value (`design.md#d-1`, INV-2). Impact: reads the three constants, edits none.
- [x] 1.3 `tools/repo_lint/checks/agents.py` (`agent_frontmatter`), its `tools/repo_lint/registry.yaml` row (`SY-2`, blocking), `tests/lint_fixtures/agent_frontmatter.yaml`: schema validation with `jsonschema` imported inside the check, plus the cross-field rules with the legacy messages; fail tree one `expect` per INV-1 path, including the efforts case of `test_agent_contract_accepts_the_five_efforts` (`design.md#d-3`, INV-1). Impact: calls `bundle_gen.agent_frontmatter` and `_grants_agent`, edits neither.
- [x] 1.4 `tools/repo_lint/lint.py`, `tests/test_repo_lint_budget.py`, `tests/test_repo_lint_negative.py`: remove `_agent_frontmatter_errors` and its call from `agent_conformance`, and `AGENT_REQUIRED_FIELDS`, `AGENT_OPTIONAL_FIELDS`, `CLAUDE_AGENT_COLORS`; remove `test_agent_contract_accepts_the_five_efforts` and the frontmatter-only negative cases (in 1.3's fixture); body and feature tests stay. If `lint-contract`'s legacy snapshot holds a frontmatter line, `tests/test_lint_contract.py` replaces the budget test as third file and the snapshot is re-taken from the empty-registry run, a logged `D-n` (`design.md#d-3`, RISK-2). Impact:
  - `_agent_frontmatter_errors` LOW, exact; d=1 `agent_conformance`, `test_agent_contract_accepts_the_five_efforts`; d=2 `test_agents_conform_to_standard`, `_conforming`, `test_agent_unparsable_frontmatter_is_reported`, `test_shipped_lawyer_passes_persona_and_conformance`, three feature tests in `test_repo_lint_negative.py`

## 2. Stage 2: Goal and Stop in every agent (DEC-3, 4, 11, 12)

- [x] 2.1 `tools/repo_lint/checks/agents.py` (`agent_iteration_contract`), its `registry.yaml` row (`C3`, advisory, `owner: team-lead`, `due` = stage 2's start date from its hand-over), `tests/lint_fixtures/agent_iteration_contract.yaml`: one `expect` per INV-3 path; pass tree a lead with a two-range goal over a four-phase workflow, a lead with a single first-phase goal, a delegated and a scheduled agent (`design.md#d-5`, INV-3). Impact: new symbols only; reads `_FENCED` · small 60
- [x] 2.2 `agents/release-manager.md`, `tests/features/agents/release-manager.feature`: Goal and Stop per its D-4 row; Glue step 3 moves into Stop; the D-9 row "ends the session at <phase>", phase from D-4 (`design.md#d-4`, `design.md#d-9`) · small 0
- [x] 2.3 `agents/technical-writer.md`, `tests/features/agents/technical-writer.feature`: as 2.2, its D-4 and D-9 rows (`design.md#d-4`, `design.md#d-9`) · small 0
- [x] 2.4 `agents/team-lead.md`, `tests/features/agents/team-lead.feature`: Goal per its D-4 row; `## Skills` names `spec-stewardship` loaded on demand for the close; the D-9 row for the close (`design.md#d-4`, `design.md#d-9`, re-audit 1.4) · small 0
- [x] 2.5 `agents/devops-engineer.md`, `tests/features/agents/devops-engineer.feature`: as 2.2, its D-4 and D-9 rows (`design.md#d-4`, `design.md#d-9`) · small 0
- [x] 2.6 `agents/system-architect.md`, `tests/features/agents/system-architect.feature`: as 2.2, its D-4 and D-9 rows (`design.md#d-4`, `design.md#d-9`) · small 0
- [x] 2.7 `agents/conceptual-modeller.md`, `tests/features/agents/conceptual-modeller.feature`: as 2.2, its D-4 and D-9 rows (`design.md#d-4`, `design.md#d-9`) · small 0
- [x] 2.8 `agents/epic-planner.md`, `tests/features/agents/epic-planner.feature`: as 2.2, one D-9 row per session of its D-4 row; Glue step 2 moves into Stop (`design.md#d-4`, `design.md#d-9`) · small 0
- [x] 2.9 `agents/lawyer.md`, `tests/features/agents/lawyer.feature`: as 2.2, its D-4 and D-9 rows; the D-9 merge, body at most 40 lines (`design.md#d-4`, `design.md#d-9`, RISK-3) · small 0
- [x] 2.10 `agents/adversarial-reader.md`, `agents/gate-runner.md`, `agents/plan-attacker.md`: Goal = the one run of **Input**, Stop = today's refusal and return (`design.md#d-4`) · small 0
- [x] 2.11 `agents/verifier.md`, `agents/infra-reviewer.md`, `agents/proposal-writer.md`: as 2.10 (`design.md#d-4`) · small 0
- [x] 2.12 `agents/implementer.md`: as 2.10; its D-9 merges, no meaning change, body at most 40 lines (`design.md#d-9`, RISK-3) · small 0
- [x] 2.13 `agents/code-reviewer.md`: as 2.12 (`design.md#d-9`, RISK-3) · small 0
- [x] 2.14 `agents/ops-watch.md`, `agents/sales-agent.md`: Goal one run per trigger (`design.md#d-4`) · small 0
- [x] 2.15 `tools/repo_lint/registry.yaml`: `agent_iteration_contract` blocking, `owner` and `due` dropped; the real-repository run gives no finding (`design.md#d-5`, X-4) · small 1

## 3. Stage 3: tools and roles (DEC-1, 8, 9, 12)

- [x] 3.1 `tools/repo_lint/checks/agents.py` (`agent_mcp_deferred`, `SAFETY_ALLOWLISTS`), its `registry.yaml` row (`BU-5`, advisory, `owner: team-lead`, `due` = stage 3's start date), `tests/lint_fixtures/agent_mcp_deferred.yaml`: create and update `expect`s; `lawyer` exempt in the pass tree (`design.md#d-6`, INV-4, RISK-8). Impact: new symbols only · small 30
- [x] 3.2 `agents/sales-agent.md`, `skills/guardrails/assets/role-inventory.json`: `ToolSearch` added, `disallowedTools` unchanged; `sales` row `tools.allow` gains `ToolSearch`; no tool dropped; `lawyer` unchanged (`design.md#d-6`, DEC-8) · small 1
- [x] 3.3 `tools/repo_lint/lint.py`, `skills/guardrails/assets/role-inventory.json`, `tests/test_repo_lint_budget.py`: `no_agent_reason` in `_INV_ROLE_OPTIONAL`; the eight reasons of D-7, no other row change; a test that the key is accepted and a non-string fails; `make skill-inventory` (`design.md#d-7`). Impact:
  - `_role_errors` LOW, exact; d=1 `_inventory_schema_errors`; d=2 `_role_inventory`
  - reader outside the index: `mods/navigator/hook-io.ts` (RISK-6)
- [x] 3.4 `tools/repo_lint/checks/roles.py` (`role_agent_or_reason`), its `registry.yaml` row (`BU-4`, blocking), `tests/lint_fixtures/role_agent_or_reason.yaml`: one `expect` per INV-5 path (`design.md#d-7`, INV-5). Impact: new symbols only; reads `_role_inventory`, `_agent_roles` · small 30
- [x] 3.5 `tools/repo_lint/lint.py`, `tests/test_repo_lint_budget.py`: remove `role_inventory_report` and its `ADVISORY_CHECKS` row; remove `test_role_no_agent_declares_is_a_note_not_an_error`, `test_every_role_in_use_has_no_note`, `test_role_as_a_list_does_not_crash_the_advisory_report` (cases in 3.4's fixture); `test_inventory_file_missing_is_one_error` and `test_malformed_inventory_is_one_error_not_a_crash` keep their `role_inventory` half (`design.md#d-7`). Impact:
  - `role_inventory_report` MEDIUM, exact; d=1 the five tests named, `_print_trigger_notes` (`ADVISORY_CHECKS` after `lint-contract`); d=2 `main`

## 4. Stage 4: `omitClaudeMd` and docs (DEC-10, 11)

- [ ] 4.1 BLOCKED: no model spend for now (X-12); stays blocked until the owner accepts a lead's spend proposal (OQ-6). `tests/features/agent-contract.feature`, `evidence/omit-claude-md.md`: a `@manual` scenario "omitClaudeMd lowers the first call and keeps the rules-first block", run on `plan-attacker`, same prompt with and without the key; pass when the first call's input tokens with the key are lower than without it, both numbers recorded in the stage report and the evidence file, and the `Rules (rules-first)` block is present; without approval or on failure, 4.3 and 4.4 are skipped as a logged `D-n` (`design.md#d-8`, RISK-5)
- [x] 4.2 `skills/guardrails/assets/schemas/agent.schema.yaml`, `tools/repo_lint/checks/agents.py`, `tests/lint_fixtures/agent_frontmatter.yaml`: `omitClaudeMd` boolean; the delegated-only rule; `expect`s for a lead with it and for a string value (`design.md#d-8`, INV-1) · small 6
- [ ] 4.3 SKIPPED (D-19) `agents/plan-attacker.md`, `agents/gate-runner.md`, `tests/features/agent-contract.feature`: after a 4.1 pass, `omitClaudeMd: true`; the shared Scenario Outline beside 4.1's scenario, with their two rows (`design.md#d-8`, `design.md#d-9`) · small 2
- [ ] 4.4 SKIPPED (D-19) `agents/verifier.md`, `agents/adversarial-reader.md`, `tests/features/agent-contract.feature`: as 4.3, two rows (`design.md#d-8`) · small 2
- [x] 4.5 `docs/development/agent-template.md` (frontmatter table points to the schema; Goal and Stop in *Dispatch contract*; *Field adoption* row `omitClaudeMd` per 4.1's outcome), `docs/environment/token-setup.md` (its row per 4.1's outcome), `CHANGELOG.md` line (`design.md#d-1`, `design.md#d-8`) · small 0

## Open todos

- [ ] OQ-1 Owner validates the D-4 lead ranges, chiefly `system-architect`, `conceptual-modeller`, `lawyer`; why: by recommendation (`design.md#d-4`, RISK-7).
- [ ] OQ-2 Render `no_agent_reason` on `docs/development/agent-roles.md`; why: cut as a rabbit-hole (`design.md#open-questions`).
- [ ] OQ-3 `scenario-runner` measures the `ToolSearch` deferral (A-2); `agent_mcp_deferred` turns blocking when the measurement shows deferral (with `ToolSearch` the first call's input tokens are lower than without it, same prompt and agent, both numbers recorded); why: DEC-8 keeps it advisory (`design.md#d-6`).
- [ ] OQ-4 Owner validates DEC-2 to DEC-14 and the deviation DEC-15; why: decided by recommendation while away (`inputs/qa.md`).
- [ ] OQ-5 The lead dispatches `gate-runner` (gate run 1); the planner runs gate run 2 on the gaps; why: LARGE (`evidence/clarity-gate.md`).
- [ ] OQ-6 No model spend for now (X-12): the lead proposes the 4.1 spend (two runs of one trivial prompt on `plan-attacker`, with and without the key); the owner accepts or rejects; until accepted, 4.1 stays blocked and 4.3, 4.4 wait (`design.md#d-8`).
- [x] OQ-7 The `jsonschema` dependency: decided by the owner, approved (X-11, 2026-12-15).

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6 · 2.7 · 2.8 · 2.9 · 2.10 · 2.11 · 2.12 · 2.13 · 2.14 · 2.15 · 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 4.1 · 4.2 · 4.3 · 4.4 · 4.5

## Verification

X-n: `../economy-rules/inputs/cross-cutting-decisions.md`.

`make validate` and `make validate-spine` green on each stage's head commit (X-8, local gates);
`openspec validate agent-contract --strict`; the clarity gate in `evidence/clarity-gate.md`. The
agents' feature rows and the `@manual` scenario of 4.1 are run at the stage's acceptance
(`docs/development/agent-template.md`, *Tests*).
