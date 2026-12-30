> Derives from: `only-opus-and-sonnet` (`proposal.md`)

## 1. One place for the models

- [x] 1.1 Put the models, the runs and the two changed roles in the inventory, and check them · D-1 · DEC-1 · DEC-2 · DEC-4 · small
  Files: `skills/guardrails/assets/role-inventory.json`, `tools/repo_lint/checks/role_inventory.py`, `tools/skill_inventory.py`
  Done when: `pytest tests/test_repo_lint_budget.py tests/test_repo_lint_present.py tests/test_skill_inventory.py` passes.
- [x] 1.2 Write the copies from the inventory · D-2 · D-4 · DEC-3 · small
  Files: `tools/bundle_gen/gen.py`, `tools/trigger_run.py`, `skills/concept-classification/`, `skills/epic-delivery/scripts/lead-automation.py`, `.github/workflows/plugin-eval.yml`, `agents/`
  Done when: `pytest tests/test_bundle_gen.py tests/test_cc_*.py` passes, with no paid call.
- [x] 1.3 Name the role everywhere else, and lint it · D-3 · D-5 · DEC-5 · small
  Files: `tools/repo_lint/checks/model_names.py`, `skills/*/assets/workflows/`, `skills/guardrails/SKILL.md`, `skills/epic-delivery/`, `docs/modules/ROOT/pages/`, `tests/features/`
  Done when: `pytest tests/test_lint_fixtures.py tests/test_lead_economy_text.py` and `make lint` pass.
- [x] 1.4 Replace the rule · DEC-4 · small
  Files: `docs/rules/`, `CHANGELOG.md`
  Done when: `git grep -niE '\b(fable|haiku)\b'` shows only history, sample data and accepted names.

## Verification

`make validate` and `make validate-spine` pass.
