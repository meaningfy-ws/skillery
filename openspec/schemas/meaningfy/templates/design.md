<!-- PLAN (design half). PLAN = this file + tasks.md. The clarity gate scores the pair (≥9/10).

     What belongs here: HOW, and why this how. Cite the EPIC's DEC-n; never re-explain a settled decision.
     Acceptance criteria live in the spec deltas as WHEN/THEN scenarios, NOT here. -->

> Derives from: <the EPIC this plan derives from>

## Context

<!-- Background, current state, constraints. -->

## Goals / Non-Goals

**Goals:**

**Non-Goals:**

## Decisions

<!-- NEW technical choices made while planning + rationale (why X over Y; alternatives considered).
     For anything already settled in the EPIC, cite its DEC-n — do not re-explain it. -->

## Algorithm / approach

<!-- The shape of the solution; concrete worked examples.
     Idempotency by design: state whether operations are safe to retry/replay (at-least-once) and how
     (idempotency keys, upserts, dedupe) — or why the operation is inherently safe. -->

### Anti-patterns
<!-- Explicit things to avoid in this change. -->
| Don't | Do instead | Why |
|---|---|---|

## Invariants

<!-- What must stay true, whatever path writes the data. Columns: Id (INV-<n>) · Invariant (checkable by a
     property test) · Example (holds; breaks) · Write paths that can break it · Test.
     No invariant: write "None: <why>", never an empty heading. With no invariants answer in inputs/qa.md,
     propose rows from facts the EPIC keeps in more than one place, mark each "proposed, not confirmed", and
     ask the developer before the gate.
     The paths cell addresses all six kinds: create, update, replace, delete, bulk or import, internal, each
     with its paths or "none". The Test cell names one test per path: an example per path, or one property
     over them, never both. `tester` first when no builder test proves it. -->
| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|

## Error matrix

<!-- Failure mode → how it is detected → expected handling. Include retry/replay paths (timeouts, duplicate delivery) and
     the idempotency guarantee that keeps them safe. -->
| Failure mode | How it is detected | Expected handling |
|---|---|---|

## Risks / Trade-offs

<!-- [Risk] → Mitigation -->

## Open Questions

<!-- Unknowns to resolve. HARD questions get parked here, not guessed. -->
