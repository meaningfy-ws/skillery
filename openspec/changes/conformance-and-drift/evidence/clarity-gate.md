# Clarity gate: conformance-and-drift

readiness, 2026-12-19, ready with assumptions (lightweight check of the EPIC; DEC-8 to DEC-10 then open, adopted in round 2)
run 1, 2026-12-19, 8.7/10, fail
run 2, 2026-12-19, 9.1/10, pass

## Run 1 (inline; attack folded in)

Actionability 9, specificity 8, consistency 9, structure 9, disambiguation 8, references 9.
Gaps:
1. Task 3.3 "the text tests pass" named no test; fixed with two named tests in
   `tests/test_flow_delivery_text.py`.
2. D-7 did not say how the lead knows the pin changed in a sync; fixed (`git diff` of the sync on
   `Makefile`).
3. Attack: `strict-typing` may not be archived when stage 1 starts, so the `strict-types` floor
   fails every scaffolded tier; fixed as RISK-5 with its mitigation.

Other counterexamples from the inline attack, folded in before scoring: `CHECKS` built from a
variable (error matrix, exit 2); `check-all` not running `CHECKS` (D-2 finding); a lowering
override without a decision id (D-2 finding); a pin ahead of the newest release (quiet, D-4); a
repository without a profile (common files, D-4); Python below 3.11 (exit 2); a moved key
(RISK-6); placeholders in quality templates (none today, so hashes are stable).

## Run 2 (inline, the three gaps only)

All three closed; no new gap. Size: 21,400 of 22,528 bytes (MEDIUM).

Accepted gaps: none. Scenario sign-off: not asked (R-0033, owner decision 4).
