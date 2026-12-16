> Derives from: the EPIC in [proposal.md](proposal.md) (`lean-shaping-planning`). Decisions: [design.md](design.md).

Impact lines from `gitnexus impact`, index 62 commits behind HEAD on 2026-12-16.

## 1. Lint checks (code)

- [x] 1.1 Add the whole-change budget check · D-1 · DEC-3 · small 60
  Files: `tools/repo_lint/checks/plan_shape.py`, `skills/clarity-gate/assets/change-budgets.json`, `tests/test_plan_shape.py`
  Steps: tests first: each row of D-1; bytes not characters; `test_budget_property` (INV-1); a listed
  id skipped, an archived listed id ignored. Then `change_budget`.
  Impact: `_appetite_of` upstream LOW, 3 direct (tests). Keep: `design_budget`. Done when: the tests pass.
- [ ] 1.2 Add the plan lint · D-3 · DEC-5 · DEC-8 · small 100
  Files: `tools/repo_lint/checks/plan_shape.py`, `tests/test_plan_shape.py`
  Steps: tests first: one per rule; `test_markers_fail` (INV-3); `<!-- STATUS` fails; a marker in a
  code span passes; line numbers survive blanking; a log line defines its id; `` `stage-sessions`
  DEC-10, D-36 `` is foreign; `Add the whole-change budget check · D-99` fails. Then `plan_lint`.
  Keep: no model, no network (LI-1). Done when: the tests pass.
- [ ] 1.3 Register both, advisory · D-2 · small 20
  Files: `tools/repo_lint/registry.yaml`, `tests/lint_fixtures/change_budget.yaml`, `tests/lint_fixtures/plan_lint.yaml`
  Steps: rows with requirement C4, `level: advisory`, owner `team-lead`, due at the end of stage 3;
  a pass and a fail fixture each.
  Keep: `LEGACY_NAMES`. Done when: `make lint` is green and prints no note for this change.
- [x] 1.4 Add the fact check for migrations · D-9 · DEC-12 · small 80
  Files: `tools/migration_facts.py`, `tests/test_migration_facts.py`
  Steps: tests first: `test_lost_id_is_reported` (INV-2); an id only mentioned, not defined, is
  lost; a logged id is kept; a changed checkbox is reported; a lost no-go line is reported; a parked
  change checks its proposal only. Then the tool: prints the checklist, exits 1 on a loss.
  Keep: it reads only. Done when: the tests pass.

## 2. Gate and its agents

- [ ] 2.1 Rewrite the checklist · D-4 · DEC-4 · DEC-5 · small 30
  Files: `skills/clarity-gate/references/clarity-gate-checklist.md`, `skills/clarity-gate/SKILL.md`, `tests/trigger_probes.yaml`
  Steps: items 10, 12 and 14; *Rows by appetite*; `change-budgets.json`; the description drops the
  count; one positive and one near-miss probe.
  Keep: threshold, weights, rubric. Done when: `wc -c` of the checklist is at most 4,096, and
  `make skill-inventory` and `make lint` leave no diff.
- [ ] 2.2 Point `gate-runner` at the checklist · D-4 · small 10
  Files: `agents/gate-runner.md`, `tests/features/agents/gate-runner.feature`, `tests/trigger_probes.yaml`
  Steps: the scenario first; then the description and output name no count; probes.
  Done when: `make bundles`, `make skill-inventory` and `make lint` leave no diff.
- [ ] 2.3 Add the surplus list to `plan-attacker` · D-4 · DEC-4 · small 10
  Files: `agents/plan-attacker.md`, `tests/features/agents/plan-attacker.feature`
  Steps: the scenario "a removable row is listed as surplus" first; then the output.
  Keep: the description. Done when: `make lint` is green.
- [ ] 2.4 Drop the item count in `test-strategy` · D-4 · small 10
  Files: `skills/test-strategy/references/shaping.md`, `skills/test-strategy/references/inventory.md`, `tests/ownership.yaml`
  Done when: with 2.5, `grep -rnE '13[- ]item|13 items|Tick 13' --exclude-dir=openspec --exclude-dir=bundles .`
  lists nothing.
- [ ] 2.5 The same in `technical-writing` and the notes · D-4 · small 5
  Files: `skills/technical-writing/SKILL.md`, `docs/practice/engineering-standards/references/stream-coding-notes.md`
  Done when: as 2.4.

## 3. Planning and delivery text

- [ ] 3.1 Shrink `epic-planning` and add its shapes · D-6 · D-7 · D-8 · D-12 · DEC-2 · DEC-10 · DEC-11 · small 60
  Files: `skills/epic-planning/SKILL.md`, `skills/epic-planning/references/plan-shapes.md`
  Steps: one session with `/compact` (D-8); the narrow checks and `make lint` before gate run 1 (D-12); history to the log;
  parked EPICs; skeletons and the four rules in the reference, generic rules cited.
  Keep: steps 1 to 8, the appetite table. Done when: SKILL.md is under 16,797 bytes and
  `prose_budget` passes (body and references at most 24,576).
- [ ] 3.2 One session in `epic-planner` · D-8 · DEC-2 · small 15
  Files: `agents/epic-planner.md`, `tests/features/agents/epic-planner.feature`, `tests/trigger_probes.yaml`
  Steps: replace "Shaping and planning are two sessions" with the `@manual` scenario "the planner
  asks for /compact at the shape-to-plan boundary" (proof 4); then description, contract, refusals.
  Done when: `make bundles`, `make skill-inventory` and `make lint` leave no diff.
- [ ] 3.3 Proposal template · D-6 · DEC-7 · small 20
  Files, under `skills/project-setup/assets/openspec-schema/meaningfy/`: `templates/proposal.md`, `schema.yaml`
  Steps: Why before Appetite; one-line Parents; the DEC skeleton; What Changes and Impact as pointers.
  Keep: `## Why`, `## What Changes`. Done when: `make bundles` leaves no diff and a scratch change
  from the template passes `openspec validate --strict`.
- [ ] 3.4 Design and tasks templates · D-5 · D-6 · DEC-7 · small 25
  Files, under the same folder: `templates/design.md`, `templates/tasks.md`, `schema.yaml`
  Steps: D-n and task skeletons; invariant `none`; tasks cite `D-n`; no `## Delivery decisions`.
  Done when: as 3.3.
- [ ] 3.5 Delivery decisions to the log in `epic-delivery` · D-5 · DEC-6 · small 10
  Files: `skills/epic-delivery/SKILL.md`, `skills/epic-delivery/references/stage-loop.md`
  Keep: the stage loop. Done when: neither file places `## Delivery decisions` in `design.md`.
- [ ] 3.6 The same for the reviewer · D-5 · small 10
  Files: `agents/code-reviewer.md`, `tests/features/agents/code-reviewer.feature`, `skills/meaningfy-code-review/SKILL.md`
  Steps: the scenario first (`D-3` read from `evidence/decisions-log.md`); then the two texts.
  Done when: `make lint` is green.
- [ ] 3.7 The same in the hand-over and the retrospective · D-5 · small 5
  Files: `skills/epic-delivery/assets/templates/handover.md`, `skills/session-retrospective/SKILL.md`
  Done when: as 3.5.
- [ ] 3.8 The same in the features · D-5 · small 5
  Files: `tests/features/epic-delivery.feature`, `tests/features/initiative-flow.feature`
  Done when: as 3.5.
- [ ] 3.9 The same in the docs; changelog · D-5 · small 10
  Files: `docs/development/workflows.md`, `docs/development/mods.md`, `CHANGELOG.md`
  Done when: `grep -rn 'Delivery decisions' skills agents docs tests` names no `design.md` home.
- [ ] 3.10 Make both checks blocking; list the pending changes · D-2 · small 15
  Files: `tools/repo_lint/registry.yaml`, `openspec/changes/.lean-migration-pending`
  Steps: list every active change but this one; set both rows `blocking`, drop owner and due.
  Done when: `make validate` is green.

## 4. Migration

- [ ] 4.1 Migrate one pending change; repeat per id · D-7 · D-9 · DEC-9 · DEC-12 · one change folder, net bytes negative
  Files: one change folder (D-9). Steps: D-9, one PR per change.
  Keep: `specs/`, every fact (INV-2). Done when: `tools/migration_facts.py` exits 0, the id is off
  the list, and `make lint` and `openspec validate <id> --strict` pass.
- [ ] 4.2 Remove the design-only check · D-10 · D-2 · DEC-3 · small −120
  Files: `tools/repo_lint/lint.py`, `tests/test_repo_lint_budget.py`, `tests/test_lint_contract.py`
  Steps: only when the list is empty; `grep -rn design_budget` first; delete the function, its
  `ALL_CHECKS` entry, its tests, its legacy name; the count test reads 48.
  Impact: `design_budget` upstream HIGH, 20 direct, all in `tests/test_repo_lint_budget.py` (D-10).
  Keep: the `_appetite_of` tests. Done when: `make validate` is green.
- [ ] 4.3 Delete the lists and the old asset · D-2 · small −20
  Files: `openspec/changes/.design-budget-exempt`, `openspec/changes/.lean-migration-pending`, `skills/clarity-gate/assets/design-budgets.json`
  Steps: `test_no_exempt_lists` in `tests/test_plan_shape.py` first (INV-1); then delete.
  Done when: `make validate` is green.

## Roadmap

- [x] 1.1 · [ ] 1.2 · [ ] 1.3 · [x] 1.4 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3 · [ ] 2.4 · [ ] 2.5 · [ ] 3.1 · [ ] 3.2 · [ ] 3.3 · [ ] 3.4 · [ ] 3.5 · [ ] 3.6 · [ ] 3.7 · [ ] 3.8 · [ ] 3.9 · [ ] 3.10 · [ ] 4.1 · [ ] 4.2 · [ ] 4.3

Stages: 1, 2 and 3 are task groups 1 to 3; stage 4 is one PR per 4.1, then 4.2 and 4.3 together.

## Verification

`make validate`; `openspec validate lean-shaping-planning --strict`; the four proofs of
`inputs/qa.md#q-what-the-epic-must-prove`.
