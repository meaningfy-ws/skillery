# Cold read: living-specification

Reader: `adversarial-reader`, role "a planner new to the project" (D-4). Scored against D-4's key, one point per answer matching it in substance.

## Before

Date: 2026-12-20. File set: `spec-stewardship`, `architecture`, `technical-writing`, `epic-planning` (SKILL.md) and `seed-intake.md`. No skill `living-specification` existed.

Reply:

- Q-1 Required behaviour lives in `openspec/specs/<capability>/spec.md`, cared for by `spec-stewardship` (archives, merges, grooms).
- Q-2 Not stated in these files; `architecture` says the domain model is `conceptual-modelling`'s, so that skill owns the model; where a term's meaning is written down is not stated.
- Q-3 Not stated; the files say seeds and Q&A are kept in `inputs/` as secondary and that C4 containers trace to confirmed drivers.
- Q-4 Only the size is stated (`SMALL`: one capability, few places); where `loyaltyTier` is declared is not stated.
- Q-5 Drivers come first, then use cases and contracts, an ADR, the views; technology last; the broker stays abstract until then.
- Q-6 Not stated for "story"; the shape freezes once shaped, a change lives until archived; no explicit lifespans.

| Q | Key | Score |
|---|---|---|
| Q-1 | rows 1 and 2 (specs, use cases) | 0 (specs only; use cases and `architecture` missing) |
| Q-2 | the model, `conceptual-modelling` | 0 (owner inferred, answer hedged "not stated"; borderline) |
| Q-3 | no, not before a `read-back:` line | 0 |
| Q-4 | development ride-along under What Changes, no BREAKING | 0 |
| Q-5 | an architecture shape as its own EPIC | 0 |
| Q-6 | kept and never the truth, one cycle, until archived | 0 |

Before score: 0 of 6 (not 6 of 6, so the stage continues).

## After

Date: 2026-12-20. File set: only `skills/living-specification/SKILL.md`, same six questions, a fresh reader each time.

First read: 5 of 6. Q-1 named `openspec/specs/` and `spec-stewardship` but not the use cases or `architecture` (key rows 1 and 2). Fix per the error matrix: the two table rows now open "Required behaviour as ...". Re-read once.

Re-read reply:

- Q-1 Two homes: SHALL statements and scenarios in `openspec/specs/` (`spec-stewardship`); use cases in the architecture records (`architecture`).
- Q-2 The model, owned by `conceptual-modelling`.
- Q-3 No; draft until a `read-back:` line is in the deriving change's `inputs/qa.md`; a PLAN cites no draft under Records touched.
- Q-4 Question 3: a development shape with a ride-along (SMALL), declared under What Changes in `proposal.md`, marked ride-along, no BREAKING.
- Q-5 An architecture shape first (question 1), its own EPIC, named in `Starts after:`.
- Q-6 Story kept in `inputs/`, never the truth; shape one cycle; change until archived.

| Q | Score |
|---|---|
| Q-1 | 1 |
| Q-2 | 1 |
| Q-3 | 1 |
| Q-4 | 1 |
| Q-5 | 1 |
| Q-6 | 1 |

After score: 6 of 6 (before: 0 of 6).
