> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`), appetite SMALL

## 1. Domain and ports

- [ ] 1.1 Domain layer: `Label` value object enforcing DEC-3 (non-empty, at most 200 code points, whitespace-only rejected) and `Entity`; unit tests first, including 200 and 201 characters (`design.md#decisions` D-4, A-2). Depends on: none.
- [ ] 1.2 Ports: abstract `DocumentStore` (insert, update label, overwrite, get) and `SearchIndex` (upsert), plus in-memory fakes with switchable failure (`design.md#decisions` D-2, D-4). Depends on: 1.1.
- [ ] 1.3 Typed errors `InvalidLabel`, `InvalidEntity`, `EntityExists`, `EntityNotFound`, `StoreWriteFailed`, `IndexWriteFailed(entity_id)` (`design.md#decisions` D-3). Depends on: none.

## 2. Service

- [ ] 2.1 `LabelService.create`: validate, insert in store, upsert index from the stored entity, return it; tests first per error-matrix rows for create (`design.md#algorithm--approach`, D-1). Depends on: 1.1, 1.2, 1.3.
- [ ] 2.2 `LabelService.rename`: same order; `EntityNotFound` on unknown id; tests first (`design.md#algorithm--approach`). Depends on: 2.1.
- [ ] 2.3 `LabelService.replace`: id match check, overwrite store, upsert index from the stored entity; tests first (`design.md#algorithm--approach`, A-5). Depends on: 2.1.
- [ ] 2.4 Retry tests: an index failure then a repeated call heals both stores, for each of the three calls (`design.md#error-matrix`, D-2). Depends on: 2.2, 2.3.

## 3. Invariant properties (tester)

- [ ] 3.1 INV-1: one stateful property over `create`, `rename`, `replace` with randomly failing fakes; after each normal return, index label equals store label (`design.md#invariants`). Depends on: 2.4.
- [ ] 3.2 INV-2: one property over `create`, `rename`, `replace` with generated labels; no invalid label reaches the store (`design.md#invariants`). Depends on: 2.3.

## 4. Adapters and boundary

- [ ] 4.1 Concrete `DocumentStore` and `SearchIndex` adapters over the existing clients, with integration tests against the existing local services (`design.md#decisions` D-4, A-1). Depends on: 1.2.
- [ ] 4.2 Import-linter contract: the service layer imports ports only, never concrete adapters (`design.md#decisions` D-4). Depends on: 4.1.

## Roadmap

- [ ] 1.1 · [ ] 1.3 · [ ] 1.2 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3 · [ ] 2.4 · [ ] 3.1 · [ ] 3.2 · [ ] 4.1 · [ ] 4.2

Stages: stage 1 = 1.1–1.3; stage 2 = 2.1–2.4; stage 3 = 3.1–3.2; stage 4 = 4.1–4.2.

## Verification

Unit, property and integration tests green; import-linter green; INV-1 and INV-2 confirmed by the developer and the clarity gate ≥ 9/10 on this pair before stage 1 starts.
