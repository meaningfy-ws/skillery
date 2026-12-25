<!-- PLAN (design half); PLAN = this file + tasks.md, scored by the clarity gate. HOW, and why this how.
     Cite the EPIC's DEC-n, never restate it. Current state only: history and delivery decisions go to
     evidence/decisions-log.md. Skeletons: skills/epic-planning/references/plan-shapes.md. -->

> Derives from: <the EPIC this plan derives from>

## Records touched

<!-- The identifiers this work reads (use cases, ADRs, model classes, contracts, specs), cited, never restated; or none. -->

## Context

<!-- Current state and constraints. -->

## Decisions

<!-- One entry per new technical choice; tasks cite the id. A trap of this change (what not to do,
     what to do instead) goes in its decision, or in the Keep line of its task. -->
### D-1 <title>
<problem: what it solves and why it matters>. <decision, alone>. Because: <reason>. So: <what the builder does>.

## Algorithm / approach

<!-- The shape of the solution, with worked examples. State whether operations are safe to retry. -->

## Invariants

<!-- What must stay true whatever path writes the data; `None: <why>` if nothing. Columns: Id (INV-n) ·
     Invariant (a property test can check it) · Kind (`state` or `history`) · Example (holds; breaks) ·
     Write paths that can break it · Home (model or service) · Test. The paths cell covers create,
     update, replace, delete, bulk or import, internal; a path that cannot break it is `none`. The Test
     cell names one test per path, or one property over them. -->
| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|

## Error matrix

<!-- Failure mode, how it is detected, expected handling; include retry and replay paths. -->
| Failure mode | How it is detected | Expected handling |
|---|---|---|

## Risks / Trade-offs

<!-- RISK-n: likelihood, impact, mitigation or acceptance. Scope traps (rabbit-holes) are risks here. -->

## Open Questions

<!-- Unknowns to resolve; HARD questions are parked here, not guessed. -->
