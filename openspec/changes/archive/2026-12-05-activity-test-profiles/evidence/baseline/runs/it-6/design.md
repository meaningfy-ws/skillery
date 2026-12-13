> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`), DEC-1, DEC-2, DEC-3

## Context

Each entity has a label kept in two places: the document store (the record, DEC-1) and the search
index (built from the record, serves lookups). Today callers have no single entry point. The EPIC
asks for one `LabelService` with `create`, `rename` and `replace`, writing both through injected
adapters (DEC-2), validating the label once at the boundary (DEC-3). Appetite SMALL: reuse the
existing store and index adapters as they are.

The Q&A record is `none`: no elicitation round was held. Every choice below that the EPIC does not
settle is an assumption, listed under Open Questions for the developer before the gate.

## Goals / Non-Goals

**Goals:**

- One service, three operations, both stores written, the stored entity returned.
- A label that breaks DEC-3 is refused before any write.
- After any call returns, the store and the index hold the same label for that entity.

**Non-Goals:**

- Delete, bulk import, migration of existing entities (EPIC no-gos).
- A new store technology, or any change to the query side, ranking or analysis settings.
- Label history.

## Decisions

- **D-1: Write order is store first, then index.** The store is the record (DEC-1); if the index
  write fails, the record is still correct and the index can be repaired from it. Rejected: index
  first (a failure leaves the index ahead of the record); a distributed transaction (no new store
  technology, out of a SMALL appetite).
- **D-2: Both adapter writes are upserts keyed by `entity_id`.** A retry or replay of the same call
  writes the same state, so every operation is idempotent. Rejected: insert-only writes on create
  (a retry after a partial failure would fail on the store).
- **D-3: An index write failure is retried a bounded number of times (assumed 3), then the call
  raises `IndexSyncError` naming the entity.** The store write is not rolled back; the entity is
  left for the repair path (D-4). Rejected: rolling back the store (a second failure mode on the
  record); swallowing the error (the invariant breaks silently).
- **D-4: `LabelService.resync(entity_id)` rebuilds the index entry from the store.** It is the one
  internal path that writes the index on its own, and the way an `IndexSyncError` is repaired.
  Assumption A-3: the EPIC's "the index is built from it" means such a path exists or is allowed.
- **D-5: `rename` and `replace` on an unknown `entity_id` raise `EntityNotFound` and write
  nothing; `create` on an existing `entity_id` raises `EntityExists`.** Assumption A-2.
- **D-6: `replace(entity_id, entity)` requires `entity.id == entity_id`** and validates
  `entity.label` by DEC-3. A mismatch raises `ValueError` before any write.

## Algorithm / approach

Each operation follows the same four steps:

1. Validate the label (DEC-3): a `str` with `len(label.strip()) >= 1` (A-1) and
   `len(label) <= 200`. Invalid → `InvalidLabel`, nothing written.
2. Check existence in the store (D-5).
3. Upsert the store (D-1, D-2).
4. Upsert the index with `(entity_id, label)` derived from the stored entity, retrying per D-3.
   Return the stored entity.

Worked example: `create("e1", "Paris")` → store `{e1: Paris}`, index `{e1: Paris}`, returns the
entity. `rename("e1", "Paris, FR")` → store and index both `Paris, FR`. `rename("e1", "")` →
`InvalidLabel`, both still `Paris, FR`. `rename("e1", "Lyon")` with the index down → store `Lyon`,
three retries, `IndexSyncError("e1")`; `resync("e1")` once the index is up → index `Lyon`.

Idempotency: every step is an upsert of a value computed from the call's input or the record, so
repeating a call, or replaying it after a partial failure, converges on the same state.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Validate the label inside each adapter | Validate once in the service (DEC-3) | Two checks drift apart |
| Let a caller call an adapter directly | Route every write through `LabelService` (DEC-2) | A side door breaks INV-1 unseen |
| Build the index entry from the call's input | Build it from the stored entity | The record is the source (DEC-1) |
| Swallow an index failure | Raise `IndexSyncError` after the retries | A silent divergence breaks INV-1 |

## Invariants

The Q&A record holds no invariants answer. The rows below are proposed from facts the EPIC keeps in
more than one place; each is **proposed, not confirmed** and goes to the developer before the gate.

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 (proposed, not confirmed) | After any `LabelService` call returns without error, the index label of an entity equals its store label | holds: `rename("e1","Lyon")` sets both to `Lyon`; breaks: `create` writes the store, the index write is lost, the call returns success | create: `create`; update: `rename`; replace: `replace`; delete: none (no-go); bulk or import: none (no-go); internal: `resync` (D-4) | tester: one stateful property over the four paths, with an index adapter fake that fails on demand |
| INV-2 (proposed, not confirmed) | Every label in the store and the index satisfies DEC-3 (non-empty, at most 200 characters) | holds: `create("e1","Paris")`; breaks: `replace` stores an entity whose label is 201 characters | create: `create`; update: `rename`; replace: `replace`; delete: none (no-go); bulk or import: none (no-go); internal: `resync` (copies only what the store holds) | tester: one property over the four paths, generating labels of length 0, 1, 200, 201 and whitespace-only |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Label empty, whitespace-only (A-1) or over 200 characters | Service validation, step 1 | `InvalidLabel`; nothing written |
| `rename`/`replace` on an unknown entity | Store lookup, step 2 | `EntityNotFound`; nothing written (D-5) |
| `create` on an existing entity | Store lookup, step 2 | `EntityExists`; nothing written (D-5) |
| `replace` with `entity.id != entity_id` | Service check, step 1 | `ValueError`; nothing written (D-6) |
| Store write fails | Store adapter raises | Propagate; index not touched; state unchanged |
| Index write fails, then succeeds on retry | Index adapter raises, retry succeeds | Call succeeds; upsert makes the retry safe (D-2) |
| Index write fails on every retry | Retries exhausted | `IndexSyncError(entity_id)`; store keeps the new label; repair by `resync` (D-3, D-4) |
| Caller times out and replays the same call | Same input arrives twice | Upserts converge on the same state; a replayed `create` after success raises `EntityExists` (A-2) |
| Two concurrent writes to one entity interleave (rename A, rename B) | Not detected in this PLAN | Accepted risk RISK-1; last store write wins, index may hold the other label until the next write or `resync` |

## Risks / Trade-offs

- **RISK-1: concurrent writes to one entity leave the index on the losing label.** Likelihood low
  (assumed single writer per entity, A-4); impact medium (a lookup finds a stale label). Accept for
  SMALL; mitigation is `resync`. A per-entity lock or a version check is a follow-up if A-4 is false.
- **RISK-2: a process crash between the store and index writes leaves them diverged with no error
  raised to anyone.** Likelihood low; impact medium. Mitigation: `resync` exists (D-4); a periodic
  reconciliation is out of scope (no new capability at SMALL). Recorded for the developer.
- **Trade-off:** no rollback of the store on index failure keeps the record simple and correct, at
  the cost of a window in which INV-1 does not hold; the window is reported (`IndexSyncError`), not
  silent, except under RISK-2.

## Open Questions

Assumptions recorded because the Q&A record is `none`; each needs the developer's confirmation
before the gate.

- **A-1:** Is a whitespace-only label "empty" under DEC-3? Assumed yes.
- **A-2:** Does `create` on an existing id fail (`EntityExists`), and `rename`/`replace` on a
  missing id fail (`EntityNotFound`)? Assumed yes, rather than create-or-update.
- **A-3:** May the service own a `resync(entity_id)` path that rebuilds the index entry from the
  store? Assumed yes, from DEC-1 ("the index is built from it").
- **A-4:** Is there one writer per entity at a time? Assumed yes, so RISK-1 is accepted.
- **A-5:** Retry count for the index write: assumed 3, no backoff policy fixed.
- **A-6:** Are INV-1 and INV-2 the invariants the developer wants? Proposed, not confirmed.
- **A-7:** Existing store and index adapters support an upsert keyed by `entity_id`. Assumed yes;
  if not, task 1.2 adds it inside the adapter, not the service.
