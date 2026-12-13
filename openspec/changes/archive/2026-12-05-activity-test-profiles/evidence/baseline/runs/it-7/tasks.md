> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`)

## 1. Ports, fakes and the label rule

- [ ] 1.1 Define the `Entity` model and the `DocumentStore` and `SearchIndex` ports with an upsert
  and a get keyed by `entity_id` (`design.md#decisions`, D-5, DEC-2). Layer: domain. Done: ports
  importable, import-linter green.
- [ ] 1.2 Write in-memory fakes of both ports, with a switch that makes the index fail N times
  (D-5, D-2). Layer: tests. Done: fakes used by 2.x and 3.1.
- [ ] 1.3 Test first, then implement `check_label` and the domain exceptions (`InvalidLabel`,
  `EntityExists`, `EntityNotFound`, `IndexSyncError`) (DEC-3, D-4). Layer: domain. Done: examples
  for empty, non-string, 200 and 201 characters pass.

## 2. LabelService

- [ ] 2.1 Test first, then implement `create` (store then index, returns the stored entity;
  `EntityExists` on an existing id) (D-1, D-3). Layer: service. Depends: 1.1-1.3.
- [ ] 2.2 Test first, then implement `rename` (`EntityNotFound` on a missing id; replay is a no-op)
  (D-1, D-3). Layer: service. Depends: 2.1.
- [ ] 2.3 Test first, then implement `replace` (`EntityNotFound`; id mismatch rejected, A-5)
  (D-1, D-3). Layer: service. Depends: 2.1.
- [ ] 2.4 Test first, then implement the index retry and `IndexSyncError`: index down after the
  retries leaves the store updated and raises; repeating the call repairs the index (D-2,
  error matrix). Layer: service. Depends: 2.1-2.3.
- [ ] 2.5 Example test per error-matrix row not covered above (store write fails; duplicate
  delivery). Layer: tests. Depends: 2.4.

## 3. Invariant and wiring

- [ ] 3.1 tester: stateful property test (hypothesis `RuleBasedStateMachine`) over create, rename
  and replace on the fakes, asserting INV-1 after every successful step (`design.md#invariants`).
  Depends: 2.1-2.3.
- [ ] 3.2 Wire the real adapters into `LabelService` at the entrypoint or bootstrap; one
  integration test per adapter for upsert and get (DEC-2, A-1). Layer: adapters. Depends: 2.4.

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 1.3 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3 · [ ] 3.1 · [ ] 2.4 · [ ] 2.5 · [ ] 3.2

Stages: stage 1 = group 1; stage 2 = 2.1-2.3 and 3.1; stage 3 = 2.4, 2.5, 3.2.
No existing test is moved or rewritten.

## Verification

Unit, property and integration tests green, import-linter green, `openspec validate --strict`,
then the clarity gate on this pair (not run here).
