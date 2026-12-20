# Clarity gate: strict-typing

- EPIC readiness check, 2026-12-19, pass (lightweight, inline): problem stated from G1, appetite
  SMALL, no-gos present, DEC-1 to DEC-10 each decided; DEC-3, DEC-4, DEC-8 and DEC-9 carry an
  owner question (Q1 to Q4) with a recommended answer, taken as the working assumption.
- Plan attack, 2026-12-19, inline (SMALL): six counterexamples, each closed in the PLAN (below).
- run 1, 2026-12-19, 8.8/10, fail (epic-planner, inline; gaps 1 to 3)
- run 2, 2026-12-19, 9.1/10, pass (epic-planner, inline, reading only gaps 1 to 3)
- run 3, 2026-12-19, 9.2/10, pass (epic-planner, inline, round 2 edits only: D-1, D-7, D-8, INV-1, RISK-6/8/9, Open Questions, tasks 2.1, 2.8 to 2.10; Q1, Q2 adopted, Q3, Q4 named open inputs; D4 edit dropped; prose net -7 bytes)
- Scenario sign-off: skipped by R-0033 (brief decision 4); the developer is not asked to sign off
  the scenarios of `features/strict-typing.feature`.

## Plan attack

| Counterexample | Closed by |
|---|---|
| mypy refuses `strict` in a per-module section, so the seed's ratchet cannot be written as such | D-7's flag-by-flag override; anti-pattern row |
| Removing `[tool.pyright]` runs pyright at `standard` for Serena: a second type verdict, the opposite of the seed's aim | DEC-3 (`off`), INV-2, Q1 |
| The plugin fails to import when pydantic is not installed; the template pins none | D-1 note, error-matrix row, RISK-2 |
| A project raising `QUALITY_VERSION` fails on every reasonless `type: ignore[code]` it already has | RISK-8; the changelog line of 2.8 |
| Pyright `off` may also silence undefined names, so Serena loses its use | RISK-9; the editor scenario's second example in the feature |
| The probe ran only `typecheck`, so a skeleton test using `Any` would fail `lint` (`ANN401`) only at acceptance | 2.4 runs after 2.5 and checks `typecheck lint` |

## Run 1: the gaps

1. D-5: `--days <n>` decided nothing. Closed: days since the named EPIC's first session.
2. Task 2.10: the D4 wording was not given. Closed: "mypy strict, the one type checker".
3. Error matrix: no row for a failed `make install` in the probe. Closed: report `blocked`.

Run 2 scores: actionability 9, specificity 9, consistency 9.5, structure 9, disambiguation 9,
reference clarity 8.5 (short ids per `plan-shapes.md`, no slug anchors). Remaining deduction:
stage 1 waits on Q3 and Q4.
