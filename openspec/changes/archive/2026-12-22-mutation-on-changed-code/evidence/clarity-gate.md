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

### The PLAN revised on 2026-12-22

Runs 1 and 2 above scored the earlier PLAN; the count starts again.

run 1, 2026-12-22, 9.2/10, pass

Independent reader. Actionability 9.5, specificity 9, consistency 9, structure 9.5, disambiguation
8.5, reference clarity 9.5. Nine gaps, closed after the run:
1. INV-1's update test proved nothing: S-3 now covers it.
2. The stream of the failure lines: stderr (D-2).
3. The CrossHair target's base and command: cut with the target.
4. Uncommitted source edits: they stop the run (D-2 step 1).
5. Where `mutation: no` goes, and `make`'s exit code: the tester's report, on any failure (D-4).
6. The brief cites `measuring.md` (D-4).
7. What a cut removes: *Open Questions*.
8. S-3 cannot be seen red: 1.6 adds it.
9. The scenario's tools: 2.7 adds the edit tools and pytest.

Plan attack, 2026-12-22, independent, on the same text: four High, five Medium, one Low-Medium. Fixed
after the run:
- A1, no test killed a mutant: a second changed function whose test does (SM-1, M-1).
- A2, the real target never ran: M-6 runs it through `uv`; tried by hand first (`<S>#run-with-a-kill`).
- A3, a run that checked nothing read as clean: the count line, `--no-fail`, M-7, M-8, D-4.
- A4, the brief lacked the moment: D-4, T-1, INV-4, a spec scenario.
- A5, the rows file hid incomplete rows: the lead reads it; it sits in `.gates/`.
- A6, no head: `HEAD`, and a stop when the source differs from it (M-12).
- A7, the pin re-check: 1.1 covers each criterion.
- A8, CI's Python 3.11: tried locally; 1.3 must pass in CI.
- A9, A10, CrossHair: cut (DEC-7); beartype is whole in 1.7.

run 2, 2026-12-22, 9.1/10, pass

A second independent run. The gate runner's contract normally allows one; the lead asked for this
one because the revision was large. Actionability 9.5, specificity 9, consistency 8.5, structure 9.5,
disambiguation 8.5, reference clarity 9.5. A1 to A4 are closed in the text; the invariants clause
holds. Nine small gaps, closed after the run and not scored again:
1. The doubled `mutation:` prefix, and "always" against a failed run: D-4, D-2 step 5.
2. fermut mutates a copy, not the working tree: D-2 step 1.
3. Which tests run: only the changed layer's own unit tests (`test-suite-care` spec).
4. INV-1's update path had no case: S-3 now has a changed row.
5. A change with nothing to mutate: M-13, D-4, task 1.1, both specs; tried on both versions.
6. The fixture's exact text: `inputs/fixture.md`.
7. The scenario's keys, limits and tools: 2.7 copies them from `small-plan-one-task`.
8. The beartype brief line's parts (D-3) and a length limit (D-4).
9. M-5's signals: sent once the first mutant runs.
