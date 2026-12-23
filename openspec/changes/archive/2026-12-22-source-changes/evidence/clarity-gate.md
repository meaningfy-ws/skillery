# Clarity gate: source-changes

## EPIC readiness check (lightweight), 2026-12-20: pass

Problem stated; appetite LARGE; kind general; DEC-1 to DEC-13 decided (Q-1 to Q-10, main session
defaults shown to the owner, 2026-12-20); no-gos present; parents and starts-after on their lines;
success measure with input, baseline, target and what must not reach it.

## Plan attack (`plan-attacker`), 2026-12-20

11 counterexamples, all folded in; the list is in `decisions-log.md`.

## Runs

- run 1, 2026-12-20, 8.7/10, fail (`gate-runner`; 7 gaps, INV-1 path cell blocking; revised)
- run 2, 2026-12-20, 9.1/10, pass (inline; Actionability 9.2, Specificity 9.0, Consistency 9.0,
  Structure 9.5, Disambiguation 9.0, Reference clarity 9.0)

- after run 2, 2026-12-20: proposal (Starts after, outline, DEC-1, DEC-4, DEC-6, No-gos), design
  (D-6, new D-10, error matrix, RISK-4), tasks (new 1.4, 3.1, Roadmap) and the spec changed after
  the cross-check (F2, F4, F6, F8, F9; `decisions-log.md`). No new gate run was made; the run 2
  score does not cover these edits.
- after run 2, 2026-12-20: the PLAN was revised on the round 2 decisions (R-A to R-E, R-G, R-H;
  `decisions-log.md`); an independent gate run follows. No score is claimed for the revision.
- run 3, 2026-12-20, 9.0/10 (weighted 8.98), fail by gaps (`gate-runner`, independent; 5 gaps, 2
  watch items; `/tmp/claude-1000/single-source-gate-3.md`).
  Fixed: DEC-6 cut to its first clause and "rules: design D-6"; DEC-4 cut to D-3, the decision-line
  duty and fix PR #767; D-8 ceilings "at most +540" and "+620" and the named cut (drop the ADR and
  `wording only` clauses), RISK-5 mitigated, no longer open; the Precondition names its evidence
  (the owner records the project in `decisions-log.md` before stage 1); D-1 names `findings()` in
  `S/check_test_integrity.py`, the Parents line says what LS n and MA n are, the round 2 tags point
  to `decisions-log.md`, R-0033 replaced by "retired by `integrity-guard`" (the rule lives in the
  owner's vault, not under `docs/rules/`). Watch: D-5 "empty names none"; the stale counts in
  `decisions-log.md` corrected (11 requirements, 13 tasks). Left: nothing.
- run 4, 2026-12-20, 9.15/10, pass (inline after revision; Actionability 9.2, Specificity 9.2,
  Consistency 9.1, Structure 9.3, Disambiguation 9.1, Reference clarity 9.0).

Runs 1 to 4 scored the PLAN dropped on 2026-12-21; the runs below score the PLAN derived on 2026-12-22.

- run 5, 2026-12-22, 8.8/10, fail (independent reader; Actionability 9.0, Specificity 8.8,
  Consistency 8.9, Structure 9.3, Disambiguation 8.3, Reference clarity 8.5; 10 gaps, G1 blocking).
  Plan attack, same day, independent: 12 findings, 4 high (A1 to A4), one surplus.

| Gap | Answer |
|---|---|
| G1 | fixed: the owner's words in `inputs/qa.md` Q-11, cited above the invariants table |
| G2, G3 | fixed: D-2 rewritten (text, reading, rewrite, void); 33 cases in the spec outline; a table with no `status` column |
| G4 | fixed: one printed reason per finding, in the spec |
| G5 | fixed: a ride-along line starts with `` `<file>`: ride-along ``; three outline rows on it |
| G6 | fixed: a non-UTF-8 table in `test_flip_refuses`, and a spec scenario |
| G7, G8 | fixed: task 3.3 names both files per project; DEC-13 and worked example step 4 corrected |
| G9 | fixed: line numbers of the private original removed, the one-folder rule restated |
| G10 | fixed: one pointer line before What Changes |

| Finding | Answer |
|---|---|
| A1, A3 | fixed in D-2; outline rows and a scenario |
| A2 | fixed for demotion and hand promotion; rejected for a deleted row outside `decisions.csv` (`decisions-log.md`) |
| A4, A8, A10 | fixed in D-6 |
| A5 | RISK-7; the three `Makefile` edits in task 4.7 |
| A6 | fixed in D-3: only added lines are the branch's own |
| A7 | fixed: the id as a whole token |
| A9 | fixed: `read()` passes `pages` |
| A11 | fixed in D-4 step 4; INV-1 unchanged |
| A12 | fixed: task 4.1 |
| Surplus D-11 | removed; its one rule is in D-5 |

- run 6, 2026-12-22, 9.1/10, pass (inline, by the planner that wrote the revision, so not an
  independent score): Actionability 9.3, Specificity 9.2, Consistency 9.1, Structure 9.0,
  Disambiguation 9.0, Reference clarity 8.6; weighted 9.09. The invariants clause passes: owner's
  word in Q-11, all six write paths, a kind, a home and a test on each row. What costs points: the
  Rewrite and Void rules of D-2 are dense prose, read with the outline beside them; references name
  a file and a quoted heading or an id, seldom an anchor; the ride-along element is not checked
  (RISK-3); an existing repository edits its `Makefile` by hand (RISK-7).
- run 7, 2026-12-22, 9.1/10, pass, self-scored by the planner, amendment round 2026-12-22 (not an
  independent run; no plan attack on the amended text): Actionability 9.2, Specificity 9.2,
  Consistency 9.0, Structure 9.0, Disambiguation 9.0, Reference clarity 8.6; weighted 9.05. The
  invariants clause passes: INV-1 to INV-3 are word for word those of Q-11, and each row still names
  its paths, kind, home and tests. What costs points, besides run 6: tasks 3.4 and 4.9 and parts of
  4.3 and 4.5 depend on whether `artefact-governance` lands first, and cite files that are planned,
  not on `develop`.

## Open gaps

- RISK-1 to RISK-3 are main session defaults, RISK-4 to RISK-7 the planner's; none is confirmed by the owner.
- `design.md`, Open Questions: four, for the owner.
- Three assumptions of the amendment round (`decisions-log.md`, last entry), not confirmed by the owner.
