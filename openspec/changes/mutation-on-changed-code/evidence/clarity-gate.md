# Clarity gate: mutation-on-changed-code

## EPIC readiness check (lightweight, `epic-planning` step 5)

readiness 1, 2026-12-19, pass with open assumptions

- Problem stated with its evidence (gap G4, the accepted row, owner decision 5): yes.
- Appetite named (`MEDIUM`), no-gos present, golden-thread parents on one line, `Starts after:` set: yes.
- Each key decision has a `DEC-` id with because and so: yes (DEC-1 to DEC-10).
- Success measures name inputs, baseline and what must not be used: yes (SM-1 to SM-4).
- Fixed in this check: "survivor" defined at first use; SM-3's must-not cell filled.
- Open: DEC-2 (fallback), DEC-4, DEC-9 and DEC-10, and SM-2's bound are recommendations marked
  assumed, pending the owner's round (`inputs/qa.md`, *Open round 1*). The PLAN is not derived
  until they are answered and `contracts-in-code` is archived.

readiness 2, 2026-12-19, pass

- Round 2 answered every open point: DEC-2, DEC-4, DEC-10 and SM-2 adopted, DEC-9 rewritten to
  option (b); DEC-11 (scripts over prose) and DEC-12 (proof) added; no "assumed" mark remains.
- Problem, appetite, no-gos, parents, `Starts after:` and success measures still hold; SM-1 now
  names a pytest-checkable output, SM-4 adds 0 bytes of `project-setup` prose.
- Spec deltas written for `epic-delivery` and `test-suite-care`; none for `test-strategy` (decision 12).
- Left to the PLAN, after the spike: the tool, the names of the two optional targets, and whether
  a filter script is needed. Owner's choice: keep or cut the paid scenario run (DEC-12).

Scenario sign-off: not asked (R-0033); the drafted scenarios are in `inputs/qa.md` for the PLAN.

## PLAN gate (full `clarity-gate`, inline at MEDIUM)

Plan attack, inline, before run 1. Fixed in the PLAN:
- Mixed output on a red baseline: buffered (D-2 step 4).
- `fermut` missing from the tests' `PATH`: `sys.executable`'s folder leads it.
- S-3 with CI off: CI on.
- Scenario entry form: corrected.
- `score` expectation: 13 survivors.
- The Standard override of `mutation`: runs nothing (D-4).
- DEC-10 versus an alpha tool: D-1, pending the owner.
`make lint` green before run 1.

run 1, 2026-12-20, 8.7/10, fail

Actionability 9, specificity 9, consistency 9, structure 8, disambiguation 8.5, reference clarity 8.
Gaps:
1. Item 10: INV-3's create, update and delete tests are the scenario `score`, which the owner may cut.
2. INV-5's bulk path (two layers) is not in M-5.
3. The error matrix has no fallback column.
4. Item 12: the spike is cited without an anchor (header, D-3, D-6, anti-patterns).
5. Item 4: "likely" in RISK-7.
6. Structure: the risks are prose, not a table (byte budget).

run 2, 2026-12-20, 9.0/10, pass

This run read only run 1's gaps.
Actionability 9, specificity 9.5, consistency 9, structure 8.5, disambiguation 9, reference clarity 9.5.
- Fixed:
  - Gap 1: INV-3 is tested by T-1 on all four paths, plus `score` if kept.
  - Gap 2: M-5 uses two layers.
  - Gap 3: the matrix has a fallback column, and D-4 covers runner exits 1 and 2.
  - Gap 4: `<S>#invocations`, `#marker`, `#result`.
  - Gap 5: RISK-7 says "in any order".
- Open: gap 6. The risks stay prose: the change sits at 22.5K of 22528 bytes. No `DEC-` needed at 9.0.
Item 10: each invariant row names all six kinds and a test per path.
