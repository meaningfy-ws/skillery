# Clarity gate: `rules-to-checks`

## EPIC readiness check (lightweight, `epic-planning` step 5)

2026-12-19 · readiness 1 · pass with open decisions (DEC-5, DEC-7 to DEC-10, DEC-12, DEC-15,
DEC-16 open; returned to the owner as one round).

2026-12-19 · readiness 2 · pass. The round 2 decisions of the owner (10 to 16) settle every open
DEC. Problem specific (G8, G9, counted baseline); appetite named; no-gos present; every key
decision has a `DEC-` id; each success measure names its inputs, baseline and what may not be
used; spec deltas validate under the pinned OpenSpec. Open inputs, named and not invented: the real
project for the report-only trial (DEC-7) and the end dates of `mfy-dict-as-model` and
`mfy-free-string-key` (DEC-8). No PLAN yet: it is derived when `contracts-in-code` and
`port-contract-tests` are archived.

2026-12-19 · readiness 3 (touched parts: DEC-10, DEC-21, DEC-22, the `quality-checks` and
`pr-review-modes` deltas) · pass. The owner of `AP-CONTRACT-WEAKENED` is named
(`design-by-contract`); the overlap with `contracts-in-code` on two living specs is named and the
deltas build on its two-owner catalogue without contradicting it; no open decision added.

## PLAN gate (inline, MEDIUM; owner's standing rule: 8.8 or more is good enough)

run 1, 2026-12-20, 8.9/10, pass

Scored after the inline attack (counterexamples in `decisions-log.md`). Decisions traced to DEC
ids, invariants with six write-path kinds, error matrix, tasks of at most three files with tests
and done-when: full marks. Open gaps, none fixable by the planner: the trial project of task 4.1
is an owner input still unnamed (-0.5); no Semgrep rule was run in the spike, Semgrep being absent
locally, so the D-1 patterns are unproven until each task's `semgrep scan --test` (-0.4); impact
checked by grep, no code index (-0.2).
