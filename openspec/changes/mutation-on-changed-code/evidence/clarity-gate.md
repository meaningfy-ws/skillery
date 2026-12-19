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
