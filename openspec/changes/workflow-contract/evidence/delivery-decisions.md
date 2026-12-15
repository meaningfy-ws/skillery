# Delivery decisions: workflow-contract

Taken by the lead by recommendation, the owner being away; the owner may overrule each.

## Stage 1 (PR 573)

- **D-9 Name-only override.** A repository file whose only key is a string `name` loads as
  `{name, extends: name}` in `parseWorkflow`, so it overrides the default of that name (D-1: a
  name-only file passes). Alternative: drop the pin case. Undo: revert the `parseWorkflow` change and
  the `override: a name only` case.
- **D-10 Review floor.** The stage review (correctness and design, one run) found no Critical
  finding; its 3 warnings and 4 suggestions are under the floor, listed in issue 574, none fixed
  here. The most material: the schema accepts `{name, gates}` without `extends`, which navigator
  rejects (INV-1 gap, untested). Undo: fix per issue 574.
- **D-11 Task 1.1** needed no change: `jsonschema` was already in `requirements-dev.txt` and
  `validate.yml`.
- **D-12 One commit for tasks 1.4 to 1.6**, which edit the same three files.
- **D-13 `tests/test_lint_contract.py`** `_synthetic_tree` carries a minimal schema, since the new
  `workflow_schema` row fails any tree without the schema file.
- **D-14 Delivery decisions file.** `design.md` is at the LARGE budget (16,384 bytes), so delivery
  decisions live here, not in `design.md`.
- **Checker notes (stage 1).** Task 1.7's test takes its verdict from `parseWorkflow`, not
  `workflowError` directly; INV-5 names a test `override without the new keys loads` that does not
  exist under that name (covered by `workflow-schema.test.ts` and `test_workflow_schema.py`).
