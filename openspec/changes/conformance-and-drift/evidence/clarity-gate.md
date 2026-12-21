# Clarity gate: conformance-and-drift

readiness, 2026-12-19, ready with assumptions (lightweight check of the EPIC; DEC-8 to DEC-10 then open, adopted in round 2)
run 1, 2026-12-19, 8.7/10, fail
run 2, 2026-12-19, 9.1/10, pass
run 3, 2026-12-21, 9.0/10, pass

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

## Run 3 (inline, re-gate after the merge of issue #686; the revised part only)

Read: DEC-14; D-3 (the `openspec_version` key and its source); D-4 (the `OPENSPEC_VERSION` line);
INV-6; the error-matrix row "Manifest malformed or lacks a key it reads"; RISK-7; task 2.7; the
deltas of `assurance-profile` (one pin, one scenario) and `quality-checks` (one field, one test,
one scenario).

Actionability 9, specificity 9, consistency 9, structure 9, disambiguation 9, references 9.
Item 10: INV-6 addresses the six write-path kinds and names a test per breaking path
(`test_openspec_pin_has_one_value` for update, `test_manifest_is_fresh` for replace); it is drawn
from the issue's own words ("no single source to follow"), recorded in `inputs/qa.md`.

Inline attack, folded in before scoring:
1. A project that raised its pin on purpose (the issue's 1.13.2 against 1.4.1): quiet, by D-4's
   "a pin ahead is none"; the scenario of the `assurance-profile` delta proves both directions.
2. A project whose `Makefile` has no `OPENSPEC_VERSION`: one `missing` line, by D-4;
   `test_openspec_pin_line[missing]`.
3. A manifest without `openspec_version`: exit 2, the reworded error-matrix row.
4. The pin raised in one of the three toolkit places only: INV-6, `test_openspec_pin_has_one_value`.
5. The toolkit pin raised to a major version before the upgrade notes of #686 exist, so every
   project reads "behind": RISK-7, accepted because the check never gates (INV-3, DEC-10).
6. A clash with `scaffold-fixes` on `scaffold.sh` and `Makefile.tmpl`: task 2.7 keeps both
   unchanged; tasks 1.5 and 2.6 edit them as before.

Minor, not scored down below 9: the design names `OPENSPEC_PIN` without its file
(`scaffold.sh`), which the `quality-checks` delta and `inputs/qa.md` name. Cuts made for the size
cap, meaning kept: "megabytes for one small file" to "megabytes" in D-3; "lacks the key" to
"lacks a key it reads".

Size: 22,526 of 22,528 bytes (MEDIUM). Any further addition needs a cut of equal size.
Accepted gaps: none.
