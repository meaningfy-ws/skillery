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

## Open gaps after run 2

- INV-1 to INV-3 and RISK-1 to RISK-4 are confirmed by main session defaults, not by the owner.
- RISK-5 and RISK-6 wait for the closing round (`design.md`, Open Questions).
