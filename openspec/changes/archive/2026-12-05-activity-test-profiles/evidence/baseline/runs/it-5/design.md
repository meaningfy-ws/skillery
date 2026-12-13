> Derives from: EPIC "Entity labels in the store and the index" (`epic-1.md`); DEC-1, DEC-2, DEC-3

## Context

Each entity has a label held in two places: the document store, the record (DEC-1), and the search
index, built from the record for lookups. Today no single service owns writes to both. The EPIC
asks for one `LabelService` with `create`, `rename` and `replace`, adapters injected (DEC-2), and
the label checked once at the service boundary (DEC-3). Appetite is SMALL: existing structure is
reused as it is, and the index's ranking, analysis and query side do not change.

The Q&A round was not held (Q&A: none). Every gap the EPIC leaves open is closed below by a planner
decision marked **Assumed** and listed again under Open Questions for the developer to confirm.

**Readiness check (lightweight, step 5):** problem stated, no-gos present, three key decisions with
ids. Gap found: the EPIC is silent on what happens when one of the two writes fails, on concurrent
writes and on the error contract. Handled here as PLAN-level decisions (D-1 to D-6); the bet holds.

## Goals / Non-Goals

**Goals:**

- One `LabelService` with `create(entity_id, label)`, `rename(entity_id, label)` and
  `replace(entity_id, entity)`, each returning the stored entity.
- After a successful call, the store holds the new entity and the index holds the entry built from
  it.
- A failed index write never loses or corrupts the record, and a retry of the same call repairs the
  index.

**Non-Goals (from the EPIC's no-gos and rabbit-holes):** delete, bulk import, migration of existing
entities, a new store technology, any change to search queries, ranking or analysis, label history.

## Decisions

### D-1: The store is written first, the index second, from what the store returned

**Assumed.** Follows DEC-1. Each call writes the document store, then builds the index entry from
the entity the store returned (never from the caller's input). Rejected: index first (a failed
store write would leave an index entry with no record); a distributed transaction (no shared
transaction exists across the two, and a new coordinator is out of SMALL appetite).

### D-2: A failed index write raises `IndexSyncError`; the record stands

**Assumed.** If the store write succeeds and the index write fails, the service does not roll back
the store. It raises `IndexSyncError(entity_id)`, which tells the caller the record is saved and the
index is stale. Rejected: compensating rollback of the store (a second failure leaves both wrong,
and the record is the truth per DEC-1); silent success (the caller could not know search is stale).

### D-3: Every operation is safe to retry

**Assumed.** `rename` and `replace` are upserts of a full value, so replaying them gives the same
state. `create` on an id that exists with the **same** label returns the stored entity (a replay
after `IndexSyncError` re-indexes it); with a **different** label it raises `EntityExistsError`.
The index write is an upsert keyed by `entity_id`. So a caller who receives `IndexSyncError`
repairs the index by repeating the same call. Rejected: a separate public `resync` operation (it
adds a fourth operation the EPIC does not name).

### D-4: The index ignores an older write (version guard)

**Assumed.** The store returns a revision number with each write; the index adapter writes with
that revision and skips the write when the index already holds a higher one. This keeps two
concurrent renames from leaving the index on the older label while the store holds the newer.
Rejected: a lock around both writes (a lock store is new technology, a no-go).

### D-5: Label rule (completes DEC-3)

**Assumed.** A valid label is a `str` that is not empty and not whitespace only, at most 200
Unicode code points, stored exactly as given (no trimming). `create`, `rename` and `replace` (on
`entity.label`) all check it in one function, before any write. Invalid → `InvalidLabelError`, and
neither store nor index is touched.

### D-6: Error contract

**Assumed.** `rename` and `replace` on an unknown id raise `EntityNotFoundError`. `replace` with an
`entity` whose id differs from `entity_id` raises `EntityIdMismatchError`. Store failures propagate
as `StoreError` with no index write. All errors subclass `LabelServiceError`.

## Algorithm / approach

Layers (cosmic-python): domain (`Entity`, label rule, errors), service layer (`LabelService`),
adapters (`DocumentStore` and `SearchIndex` ports, with an in-memory fake of each for tests).

```
rename(entity_id, label):
    check_label(label)                       # D-5, before any write
    stored = store.update_label(entity_id, label)   # raises EntityNotFoundError, StoreError
    index_from(stored)                       # D-1, D-4
    return stored

index_from(stored):
    try: index.upsert(stored.id, to_index_doc(stored), revision=stored.revision)
    except IndexError_: raise IndexSyncError(stored.id)   # D-2
```

`create` and `replace` follow the same shape with `store.insert` and `store.put`.

Worked examples:

| Call | Before | After (store / index) | Result |
|---|---|---|---|
| `create("e1", "Paris")` | none | `e1: Paris` rev 1 / `Paris` rev 1 | entity `e1` |
| `rename("e1", "Lutetia")`, index down | `Paris` rev 1 both | `Lutetia` rev 2 / `Paris` rev 1 | `IndexSyncError("e1")` |
| same `rename` repeated, index up | as above | `Lutetia` rev 3 / `Lutetia` rev 3 | entity `e1` |
| `rename("e1", "   ")` | any | unchanged | `InvalidLabelError` |
| `create("e1", "Rome")` | `e1: Lutetia` | unchanged | `EntityExistsError` |

Idempotency: replaying any call with the same arguments reaches the same store and index state (D-3,
D-4).

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Build the index entry from the caller's input | Build it from the entity the store returned | The record is the truth (DEC-1) |
| Validate the label inside an adapter | One `check_label` in the service | DEC-3 |
| Swallow an index failure | Raise `IndexSyncError` | The caller must know search is stale (D-2) |
| Let callers reach the adapters | Expose only `LabelService` | DEC-2 |
| Touch index mappings or analysers | Write documents only | Rabbit-hole: ranking and analysis stay |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Invalid label (empty, blank, > 200, not str) | `check_label` | `InvalidLabelError`; no write |
| Unknown id on `rename`/`replace` | store reports missing | `EntityNotFoundError`; no index write |
| `create` on existing id, other label | store insert conflict | `EntityExistsError`; no write |
| `create` replay, same label | store insert conflict, labels equal | return stored entity; re-index (D-3) |
| `replace` with mismatched id | service compares ids | `EntityIdMismatchError`; no write |
| Store write fails or times out | adapter exception | `StoreError`; no index write; caller retries |
| Index write fails or times out after store write | adapter exception | `IndexSyncError(entity_id)`; record kept; caller repeats call (D-3) |
| Index write succeeded but the reply was lost | timeout | `IndexSyncError`; repeat is a harmless upsert |
| Two concurrent renames | revisions differ | index keeps the higher revision (D-4) |
| Caller never retries after `IndexSyncError` | not detected by the service | index stays stale; RISK-1 |

## Risks / Trade-offs

- **RISK-1** (likelihood medium, impact medium): a caller ignores `IndexSyncError`, so search shows
  an old label until the next write of that entity. Mitigation: the error is typed and documented;
  a store-wide reindex is out of scope (no migration). Accepted for SMALL appetite.
- **RISK-2** (likelihood unknown, impact high): the store does not return a revision, or the index
  cannot skip older writes. Then D-4 falls and concurrent renames can leave the index stale.
  Mitigation: task 1.1 checks this first; if it fails, the developer chooses between accepting the
  risk and re-shaping.
- **RISK-3** (likelihood low, impact low): existing callers that write the store or index directly
  keep doing so; this EPIC does not migrate them (no-go). Trade-off accepted.

Tests moved or rewritten: none; this change adds tests only.

## Open Questions

All Q&A was skipped, so each assumption below needs the developer's confirmation:

1. D-1 / D-2: store first, no rollback, `IndexSyncError` on index failure. Is a stale index after an
   error acceptable?
2. D-3: `create` replay with the same label returns the entity rather than failing. Right?
3. D-4: do the current store and index support revisions (RISK-2)?
4. D-5: blank labels rejected, no trimming, 200 counted in code points.
5. D-6: the exception names and hierarchy.
6. The implementation language and the existing adapter code are assumed to be Python with
   cosmic-python layering; the adapters' current interfaces were not read.
7. The spec delta (`specs/entity-labels/spec.md`) with the WHEN/THEN scenarios is not yet written;
   tasks below name the scenarios it must hold.
