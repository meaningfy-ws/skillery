# Clarity gate: port-contract-tests

readiness, 2026-12-19, pass with open confirmations (answered the same day, brief decision 15)
run 1, 2026-12-19, 9.1/10, pass

## Run 1 (inline, SMALL)

Scored `design.md` + `tasks.md` after the inline attack. Actionability 9.5, specificity 9,
consistency 9, structure 9.5, disambiguation 9, reference clarity 8.5. Items 1 to 14 hold; item 10:
INV-1 and INV-2 address all six write-path kinds, each with a named test. Residual, not a gap:
short cross-change ids (`assurance-profile` D-2) instead of file anchors, per `plan-shapes.md`.

Attack counterexamples folded in before run 1: a port declared with `metaclass=ABCMeta` (D-2.1,
row abcmeta-port); a fake defined under `tests/` (error matrix); duplicate class names (sorted-path
rule, RISK-2); Standard's `ADVISORY` no longer empty (RISK-5, task 2.1); `scaffold.sh` edited
against `assurance-profile` DEC-11 (RISK-6); numpy-style `Raises` (RISK-4).

Scenario sign-off: not asked of the developer (R-0033, owner decision 4).
