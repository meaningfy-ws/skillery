> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`), appetite SMALL.

## 1. Stage 1: the service and its ports

- [ ] 1.1 Define the `DocumentStore` and `SearchIndex` ports and in-memory fakes, each fake holding a version per entity (domain/adapters layer; design.md#d-3)
- [ ] 1.2 Add label validation at the service boundary with unit tests for empty, 200 and 201 characters (service layer; DEC-3; depends on 1.1)
- [ ] 1.3 Implement `create`, `rename` and `replace` with the existence rules, test-first per error-matrix row (service layer; design.md#d-1, design.md#d-4; depends on 1.2)
- [ ] 1.4 Tester: the INV-1 stateful property over create, rename, replace and concurrent renames, against the fakes (design.md#invariants; depends on 1.3)

## 2. Stage 2: failure handling and real adapters

- [ ] 2.1 Implement the index retry from the store and `IndexSyncError`, test-first with an injected index failure; extend the INV-1 property with the retry path (service layer; design.md#d-2; depends on 1.4)
- [ ] 2.2 Implement the document-store adapter with the version upsert, with an integration test (adapters layer; design.md#d-3; depends on 1.1)
- [ ] 2.3 Implement the search-index adapter with the version-conditional write, with an integration test for an older version being ignored (adapters layer; design.md#d-3, RISK-2; depends on 1.1)
- [ ] 2.4 Wire the service with the real adapters at the entrypoint and run the INV-1 property once against them (entrypoints; depends on 2.1, 2.2, 2.3)

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 1.3 · [ ] 1.4 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3 · [ ] 2.4

No existing test is moved or rewritten.

## Verification

Unit and property tests green for both stages, the INV-1 property green against the real adapters, `openspec validate --strict` green; clarity gate not run in this run (skipped by instruction).
