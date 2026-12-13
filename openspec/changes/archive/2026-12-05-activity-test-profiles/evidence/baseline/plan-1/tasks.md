> Derives from: `evidence/baseline/epic-1.md`

## 1. Model and adapters

- [ ] 1.1 Write `Entity` and `Label` with unit tests for an empty and a 201-character label (`design.md#d-1`)
- [ ] 1.2 Write `DocumentStoreABC`, `SearchIndexABC` and their in-memory fakes (`design.md#d-2`)
- [ ] 1.3 Write the real adapters over the existing store and index clients, with adapter tests on a double (`design.md#d-2`)

## 2. Service

- [ ] 2.1 Write `LabelService.create` with a service test on the fakes: both fakes hold the entity (`design.md#d-3`)
- [ ] 2.2 Write `rename` and `replace` with service tests, including the unknown-id case (`design.md#d-3`)
- [ ] 2.3 Write the retry test: the index fake fails once, the second call leaves one entry per entity (`design.md#d-4`)

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 1.3 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3

## Verification

`make test` green on every layer, `make check-architecture` green, clarity gate on this PLAN at 9 or more.
