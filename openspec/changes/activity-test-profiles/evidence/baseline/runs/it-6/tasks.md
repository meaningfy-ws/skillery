> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`)

## 1. Domain and adapters (stage 1)

- [ ] 1.1 Add `InvalidLabel`, `EntityNotFound`, `EntityExists`, `IndexSyncError` and the label
      validator; unit tests for lengths 0, 1, 200, 201 and whitespace-only (`design.md#decisions`
      DEC-3, A-1). Layer: domain.
- [ ] 1.2 Confirm the store and index adapters upsert by `entity_id`; add the upsert inside the
      adapter where missing, with an adapter test (`design.md#decisions` D-2, A-7). Layer: adapters.
- [ ] 1.3 Add in-memory fakes of both adapters; the index fake fails on demand (needed by 2.x and
      3.1). Layer: tests.

## 2. LabelService (stage 2, depends on 1)

- [ ] 2.1 `create`: validate, `EntityExists` check, store then index, return the stored entity
      (`design.md#decisions` D-1, D-5). Layer: service.
- [ ] 2.2 `rename`: validate, `EntityNotFound` check, store then index (D-1, D-5). Layer: service.
- [ ] 2.3 `replace`: id match (D-6), validate, `EntityNotFound` check, store then index. Layer:
      service.
- [ ] 2.4 Index retry (assumed 3) and `IndexSyncError` after exhaustion (D-3). Layer: service.
- [ ] 2.5 `resync(entity_id)`: rebuild the index entry from the store (D-4). Layer: service.
- [ ] 2.6 One example test per error-matrix row (`design.md#error-matrix`). Layer: tests.

## 3. Invariants (stage 3, depends on 2)

- [ ] 3.1 `tester`: stateful property for INV-1 over create, rename, replace, resync, with index
      failures injected; after each successful call store label = index label
      (`design.md#invariants`).
- [ ] 3.2 `tester`: property for INV-2 over the same four paths with generated labels
      (`design.md#invariants`).

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 1.3 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3 · [ ] 2.4 · [ ] 2.5 · [ ] 2.6 · [ ] 3.1 · [ ] 3.2

## Verification

Unit, error-matrix and property tests green in the default CI lane; no test is moved or rewritten;
open assumptions A-1 to A-7 confirmed by the developer before the clarity gate.
