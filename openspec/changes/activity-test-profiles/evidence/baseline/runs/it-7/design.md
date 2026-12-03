> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`), DEC-1, DEC-2, DEC-3

## Context

Each entity's label lives in two places: the document store (the record, DEC-1) and the search
index (derived, for lookups). Callers need one `LabelService` with `create`, `rename` and `replace`
(DEC-2); the label is checked once at the service boundary (DEC-3). Appetite SMALL: one capability,
existing stores and adapters reused as they are.

Assumptions (the developer could not be asked; each is open until confirmed):

- **A-1**: The adapters to the document store and the index already exist or are thin wrappers
  over clients already in the codebase; this EPIC adds no store technology (no-go).
- **A-2**: Both adapters offer an idempotent upsert keyed by `entity_id`.
- **A-3**: Nothing outside `LabelService` writes labels (no index rebuild job, no other writer).
  If one exists, it is an *internal* write path for INV-1 and the PLAN must be revised.
- **A-4**: Concurrent calls on the same entity are not expected in the first release; no locking
  is added (RISK-2).
- **A-5**: `replace(entity_id, entity)` requires `entity.id == entity_id`.

## Goals / Non-Goals

**Goals:**

- `LabelService.create`, `rename`, `replace`, each writing the store then the index and returning
  the stored entity.
- The label rule (DEC-3) enforced once, at the service boundary.
- INV-1 proven by a stateful property test over the three write paths.

**Non-Goals:**

- Delete, bulk import, migration of existing entities, new store technology, any change to the
  search query side (EPIC no-gos).
- Index ranking or analysis settings; label history (EPIC rabbit-holes).

## Decisions

- **D-1 Write order: store first, then index.** The store is the record (DEC-1), so it is written
  first; the index is written from the entity the store returned, not from the caller's input.
  Rejected: index first (an index entry for an entity the record does not hold).
- **D-2 Index failure: retry, then raise.** The index upsert is retried up to 3 times with a short
  backoff; if it still fails, the service raises `IndexSyncError(entity_id)`. The store write is
  not rolled back: the record stays correct and the caller may repeat the same call, which is
  idempotent (D-3) and repairs the index. Rejected: compensating rollback of the store (a second
  failure point, and it discards a correct record). This leaves INV-1 broken until the retry: see
  RISK-1 and Open question Q-1.
- **D-3 Every operation is an idempotent upsert keyed by `entity_id`.** Replaying `create`,
  `rename` or `replace` with the same arguments gives the same state in both stores.
- **D-4 Errors are domain exceptions.** `InvalidLabel`, `EntityExists` (create on an existing id),
  `EntityNotFound` (rename or replace on a missing id), `IndexSyncError`.
- **D-5 Layering (cosmic-python).** `LabelService` in the service layer; `DocumentStore` and
  `SearchIndex` as abstract ports in the domain or service layer, with adapters injected (DEC-2);
  in-memory fakes of both ports for the tests.

## Algorithm / approach

```
create(entity_id, label):
    check_label(label)                       # DEC-3: str, 1..200 chars after no trimming
    if store.get(entity_id) exists: raise EntityExists
    stored = store.upsert(Entity(entity_id, label))
    index_upsert_with_retry(stored)          # D-1, D-2
    return stored

rename(entity_id, label):
    check_label(label)
    entity = store.get(entity_id) or raise EntityNotFound
    stored = store.upsert(entity.with_label(label))
    index_upsert_with_retry(stored)
    return stored

replace(entity_id, entity):
    check_label(entity.label); require entity.id == entity_id   # A-5
    store.get(entity_id) or raise EntityNotFound
    stored = store.upsert(entity)
    index_upsert_with_retry(stored)
    return stored
```

Worked examples:

- `create("e1", "Alpha")` → store `e1: Alpha`, index `e1: Alpha`, returns `Entity(e1, Alpha)`.
- `rename("e1", "Beta")` → both hold `Beta`. A second identical call changes nothing (D-3).
- `rename("e1", "")` → `InvalidLabel`; neither store is touched.
- `rename("e1", "x" * 201)` → `InvalidLabel`; neither store is touched.
- `rename("e1", "Gamma")` with the index down → store `Gamma`, index `Beta`, `IndexSyncError`
  raised; repeating the call once the index is back gives both `Gamma`.

Idempotency: every write is an upsert keyed by `entity_id` and the index is written from the stored
entity, so replay and at-least-once delivery are safe (D-3).

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Check the label in an adapter | Check once in `LabelService` | DEC-3 |
| Write the index from the caller's input | Write it from the entity the store returned | Keeps the index derived from the record (DEC-1) |
| Let a caller reach an adapter | Callers use `LabelService` only | DEC-2 |
| Swallow `IndexSyncError` | Raise it to the caller | A silent drift breaks INV-1 unseen |
| Test the stores only with mocks of method calls | Use in-memory fakes and assert state | The invariant is about state, not calls |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | For every entity, the label in the index equals the label in the document store | holds: after `rename("e1", "Beta")` both hold `Beta`; breaks: create writes the store and the index write fails, so the index has no `e1` | create: `LabelService.create`; update: `LabelService.rename`; replace: `LabelService.replace`; delete: none (no-go); bulk or import: none (no-go); internal: none (A-3) | tester: one stateful property test (hypothesis `RuleBasedStateMachine`) over create, rename and replace on the in-memory fakes, asserting INV-1 after every successful step |

The failure path of D-2 (index down) breaks INV-1 by design until the caller retries; it is not
covered by the property, it is an error-matrix row with its own example test (T2.4).

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Empty label, non-string label, label over 200 characters | `check_label` at the boundary | `InvalidLabel`; no store or index write |
| `create` on an existing `entity_id` | `store.get` returns an entity | `EntityExists`; no write |
| `rename` or `replace` on a missing `entity_id` | `store.get` returns nothing | `EntityNotFound`; no write |
| `replace` with `entity.id != entity_id` | Check at the boundary (A-5) | `InvalidLabel`-family `ValueError`; no write |
| Store write fails | Adapter raises | Exception propagates; index not written; both stores unchanged |
| Index write fails transiently | Adapter raises | Retry up to 3 times (D-2); success leaves INV-1 true |
| Index write fails after retries | Retries exhausted | `IndexSyncError(entity_id)`; store keeps the new label; caller repeats the call (D-3) |
| Duplicate delivery of the same call | Same arguments arrive twice | Upserts make the second call a no-op on state (D-3) |
| Two concurrent renames of one entity | Not detected (A-4) | Accepted for the first release: RISK-2 |

## Risks / Trade-offs

- **RISK-1** Index left behind after an index failure (likelihood: low; impact: medium, a lookup
  returns the old label). Mitigation: retry (D-2), `IndexSyncError` raised to the caller, the call
  is idempotent so a retry repairs it. Accepted: no background repair in this EPIC (Q-1).
- **RISK-2** Concurrent writes to one entity interleave so the store holds one label and the index
  the other (likelihood: low under A-4; impact: medium). Accepted for the first release; a
  per-entity lock or a version check is a follow-up if A-4 is false.
- **RISK-3** A writer outside `LabelService` exists (A-3 false). Impact: INV-1 has an unlisted
  internal path. Mitigation: confirm A-3 with the developer before delivery.

## Open Questions

- **Q-1**: Is "index behind until the caller retries" (D-2) acceptable, or must INV-1 hold after
  every failed call, which would need a repair job or an outbox? Recommendation: accept for SMALL.
- **Q-2**: Confirm A-1 to A-5, in particular A-3 (no other writer) and A-4 (no concurrent writes).
- **Q-3**: Is the label trimmed or normalised before the 200-character check? Assumed: no.
