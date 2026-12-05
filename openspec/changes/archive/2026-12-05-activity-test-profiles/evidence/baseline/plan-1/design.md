> Derives from: `evidence/baseline/epic-1.md` (SMALL)

## Context

`LabelService` is new, in package `labels/` (layers: `models/`, `adapters/`, `services/`). The document
store is the record (DEC-1); the search index is built from it. Both are reached through adapter
interfaces, so the service tests run on in-memory fakes (D-2).

## Goals / Non-Goals

**Goals:**

- `create`, `rename` and `replace` on one service (DEC-2).
- The label rule of DEC-3, checked once in the service.

**Non-Goals:**

- Delete, bulk import, migration, label history (EPIC no-gos).
- Index ranking or analysis settings.

## Decisions

<a id="d-1"></a>
### D-1 Model

`Entity(entity_id: str, label: Label)`; `Label` is a Pydantic `constr(min_length=1, max_length=200)`
(DEC-3). `labels/models/entity.py`.

<a id="d-2"></a>
### D-2 Adapters

`DocumentStoreABC` with `put(entity)` and `get(entity_id)`; `SearchIndexABC` with `index(entity_id,
label)`. Each has an in-memory fake. The real adapters wrap the existing store and index clients in
`labels/adapters/`. Rejected: one adapter for both, because DEC-1 gives them different roles.

<a id="d-3"></a>
### D-3 Service

`labels/services/label_service.py`: `create`, `rename`, `replace`, each validates the label, writes
the document store, then the index, and returns the stored entity. `rename` and `replace` raise
`EntityNotFound` when `get` returns nothing.

<a id="d-4"></a>
### D-4 Retry

All three calls are safe to retry: `put` is an upsert by `entity_id` and `index` overwrites the
entry for the same id. A retry after a failed index write repeats both writes with the same result.

## Algorithm / approach

`create("e1", "Alpha")`: validate; `put(Entity("e1", "Alpha"))`; `index("e1", "Alpha")`; return the
entity. `rename("e1", "Beta")`: `get("e1")`; validate; `put` with the new label; `index("e1",
"Beta")`. `replace("e1", entity)`: `get("e1")`; validate; `put(entity)`; `index(entity.entity_id,
entity.label)`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Validate the label in each adapter | Validate once in the service (D-3) | DEC-3; two checks drift |
| Let a caller write the store or the index | Go through `LabelService` | DEC-2 |
| Read the index to answer `get` | Read the document store | DEC-1; the index cannot hold the full entity |

## Invariants

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An entity's label is the same in both stores | holds: rename updates both | rename, replace | one scenario each |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The label is empty or longer than 200 characters | `Label` validation in the service | raise `ValidationError`; no store is written |
| `rename` or `replace` on an unknown `entity_id` | `get` returns nothing | raise `EntityNotFound`; no store is written |
| The index write fails after the document store write | the adapter raises `IndexUnavailable` | the error reaches the caller, who retries; the retry is safe (D-4) |

## Risks / Trade-offs

- The index write can fail after the store write; the retry of D-4 is the remedy, no compensation.

## Open Questions

None.
