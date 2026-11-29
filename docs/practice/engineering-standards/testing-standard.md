# Testing Standard (Engineering Standard)

How Meaningfy projects test, written for people. This document **narrates and points** — the
operational rules live in the skills it links. It carries no rule those skills own.

Authorities:

- [`project-setup`](../../../skills/project-setup/SKILL.md) — wires the test layout,
  markers, CI lanes, and the coverage gate ([`references/testing-setup.md`](../../../skills/project-setup/references/testing-setup.md)).
- [`cosmic-python`](../../../skills/cosmic-python/SKILL.md) — what each layer's tests check
  (real tests per layer are linked from [worked examples](worked-examples.md)).
- [`bdd-gherkin`](../../../skills/bdd-gherkin/SKILL.md) — `.feature` authoring and test data.
- [`test-strategy`](../../../skills/test-strategy/SKILL.md) — which gate each role runs, when, and
  which runs take the machine's test queue ([*The gate ladder*](../../../skills/test-strategy/references/software.md#the-gate-ladder)).

## The test taxonomy

Four test types, each with its own marker and CI lane. The marker is applied **by directory path**,
not by per-file decorators (the scaffold's conftest hook — see the `project-setup` testing-setup
reference for the mechanism). The `slow` and `quarantine` markers are the exception: they are set
on each test, never by folder.

| Type | Marker | May do | May NOT do | CI lane |
|------|--------|--------|------------|---------|
| **Unit** | `unit` | Test one module in isolation; mirrors the code tree. | No I/O, no network, no datastore. | fast lane (every push) |
| **Feature (BDD)** | `feature` | pytest-bdd `.feature` + step defs; mirrors business capabilities. | No implementation detail in the `.feature` (no SQL/API paths/class names). | fast lane |
| **Integration** | `integration` | Exercise an adapter against a real dependency (datastore, queue). | Not the place for business-logic assertions. | integration lane (needs a running datastore / testcontainers) |
| **e2e** | `e2e` | Drive a near-real stack end to end. | Kept few; slow. | slow lane |

## Test data & conftest conventions

- **`test_data/`** holds fixtures/sample files, used sparingly; load them via the `load_text_file`
  helper rather than inlining large blobs.
- **conftest scope** — shared fixtures and the marker-injection hook live in `tests/conftest.py`;
  keep fixture scope as narrow as the tests need.
- **polyfactory** for fabricating model instances; **testcontainers** for spinning up real
  dependencies in the integration lane. Each test session gets its own compose project and free
  port, so two sessions on one machine never collide (the `project-setup` testing-setup reference
  says how).

## Tools

`pytest` + `pytest-bdd` (runner + BDD), `polyfactory` (test-data factories), `testcontainers`
(real dependencies for integration/e2e), `pytest-cov` (coverage), `tox` (environments),
`import-linter` (architecture boundaries, not a test type but a CI gate).

## The coverage gate

Coverage is **≥ 80% on production code, measured per layer** (`cosmic-python:BP-COVERAGE-PER-LAYER`) —
a repo can pass overall while one layer (often `models/`) is under-tested — higher on new/critical code,
and must not drop below the prior level. It runs in CI; the gate definition is shared with
[dod-quality-gates.md](../ai-coding/dod-quality-gates.md) and owned operationally by
[`project-setup`](../../../skills/project-setup/SKILL.md).
