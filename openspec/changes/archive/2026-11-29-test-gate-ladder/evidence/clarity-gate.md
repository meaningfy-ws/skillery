# Clarity gate: test-gate-ladder

This gate scores the PLAN pair `design.md` + `tasks.md`. Both runs were inline, per P-0006 at
SMALL. Before the PLAN was derived, the EPIC passed the lightweight readiness check: the problem is
stated, there are seven no-gos, every key decision has a `DEC-` id (DEC-1 to DEC-8), and the
golden-thread parents are cited. The attack was also inline; it is in `design.md#attack-inline-p-0006-at-small`.

- run 1, 2026-11-29, 8.6/10, fail
- run 2, 2026-11-29, 9.1/10, pass

## Run 1

| Criterion | Score |
|---|---|
| Actionability | 8.5 |
| Specificity | 8.5 |
| Consistency | 9 |
| Structure | 9 |
| Disambiguation | 8.5 |
| Reference clarity | 8 |

The gaps:
- G1: the tasks cite `design.md#decisions D-n` instead of the `design.md#d-n` form.
- G2: task 1.2's acceptance "no rung restates when a run is skipped" is subjective.
- G3: D-4's trim ("wording that `SKILL.md` step 4 repeats") names no order, no estimate and no stop.
- G4: "set by hand" and "coverage flags only in the Makefile" are undefined.
- G5: task 1.6's GitHub comment is outward-facing and has no consent step.

## Run 2 (reads only G1 to G5)

- G1: closed. Every task cites `design.md#d-n` or `design.md#algorithm--approach`.
- G2: closed. The acceptance says the section has no re-run text of its own, and its intro line
  cites *When a check runs* by name.
- G3: closed. D-4 gives a three-step cut order, a 450-byte estimate, what may never be cut, and the
  stop (error row 4); RISK-6 was added.
- G4: closed. `@pytest.mark.<name>` per test, never by folder. `--cov` only in Makefile recipes,
  never in `addopts`.
- G5: closed. The comment is drafted in the PR body and posted only with the developer's OK.

| Criterion | Score |
|---|---|
| Actionability | 9.25 |
| Specificity | 9 |
| Consistency | 9 |
| Structure | 9 |
| Disambiguation | 9 |
| Reference clarity | 9 |

That gives 9.06, rounded to 9.1.

No gap was accepted, so no `DEC-` was added.

Minimums for SMALL: 4 anti-pattern rows (3 required), 8 error rows (3 required), 1 worked example
(1 required).

Scenario sign-off: the developer signed off all 11 scenarios on 2026-11-29 ("Signed off"):
`specs/test-strategy/spec.md` (7) and `specs/lean-project-templates/spec.md` (4).
