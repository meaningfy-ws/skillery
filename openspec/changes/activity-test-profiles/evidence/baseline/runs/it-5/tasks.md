> Derives from: EPIC "Entity labels in the store and the index" (`epic-1.md`); DEC-1, DEC-2, DEC-3

## 1. Ground the assumptions

- [ ] 1.1 Read the existing store and index adapters; record whether the store returns a revision
  and the index can skip an older revision (design.md#d-4, RISK-2). If not, stop and bring RISK-2
  to the developer.
- [ ] 1.2 Write the spec delta `specs/entity-labels/spec.md` with WHEN/THEN scenarios: create, rename,
  replace, invalid label, unknown id, id mismatch, create replay, index failure then repeat,
  concurrent renames (design.md#error-matrix).

## 2. Domain (layer: domain)

- [ ] 2.1 Test first, then `check_label` for the label rule (design.md#d-5); scenarios "invalid
  label".
- [ ] 2.2 The `LabelServiceError` family of errors (design.md#d-6).

## 3. Ports and fakes (layer: adapters)

- [ ] 3.1 `DocumentStore` and `SearchIndex` ports, and in-memory fakes; the fake index honours
  revisions and can be told to fail (design.md#d-1, design.md#d-4). Depends on 1.1.

## 4. Service (layer: service)

- [ ] 4.1 Test first, then `create` with the replay rule (design.md#d-3); scenarios "create",
  "create replay". Depends on 2.1, 2.2, 3.1.
- [ ] 4.2 Test first, then `rename` (design.md#d-1); scenarios "rename", "unknown id".
- [ ] 4.3 Test first, then `replace` (design.md#d-6); scenarios "replace", "id mismatch".
- [ ] 4.4 Test first, then index failure handling and repeat (design.md#d-2, design.md#d-3);
  scenario "index failure then repeat".
- [ ] 4.5 Test first, then the concurrent-rename guard (design.md#d-4); scenario "concurrent renames".

## 5. Real adapters (layer: adapters)

- [ ] 5.1 Wire the existing store and index clients behind the ports, with one integration test
  each against the real backends (design.md#d-1). No mapping or analyser change.

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 2.1 · [ ] 2.2 · [ ] 3.1 · [ ] 4.1 · [ ] 4.2 · [ ] 4.3 · [ ] 4.4 · [ ] 4.5 · [ ] 5.1

Stage A: 1.1 to 3.1. Stage B: 4.1 to 5.1.

## Verification

Unit tests on the fakes and the integration tests green, every spec scenario covered, `openspec
validate --strict` green, then the clarity gate on this PLAN (not run here).
