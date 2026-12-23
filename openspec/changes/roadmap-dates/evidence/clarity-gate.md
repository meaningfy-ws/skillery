# Clarity gate: roadmap-dates

Appetite MEDIUM. Runs 1 and 2 are of the PLAN of 2026-12-16, with the attack inline by the planner; runs 3
to 5 are of the PLAN revised on 2026-12-22, 3 and 4 by an independent reader, with an independent attacker;
run 6 is of that PLAN without the forecast.

- EPIC readiness check (lightweight), 2026-12-16, pass: problem and failure case stated, no-gos
  present, every key decision a `DEC-` (DEC-1 to DEC-7).
- Plan attack (inline), 2026-12-16, five counterexamples folded in: task 1.3 removing
  `Initiative.branch` would break `page.py` before task 1.4 (split: 1.3 adds, 1.4 HTML, 1.5 removes);
  the Markdown table read `summary` and `branch` from the yaml entry, not the row (1.2, 1.3 name it);
  a forecast starting at the dependencies' end could precede the EPIC's own gate date (D-4: the later
  of the two); a same-day gate and archive gives a zero-length bar (D-3: at least one day); a target
  before its dependencies end (D-3: drawn with a note, not an error).
- run 1, 2026-12-16, 8.7/10, fail (item 1: task 2.5 was conditional, "if it says the Gantt is
  relative"; item 12: tasks 1.2 and 1.3 impact lines said "paste at stage start", and `impact` finds no
  `tools/roadmap` symbol).
- run 2, 2026-12-16, 9.2/10 on run 1's gaps only (inline), pass. Fixes: task 2.5 names its file, line
  and the grep; impact lines record the unindexed package and the grep callers.
- Plan attack (`plan-attacker`), 2026-12-22, eight counterexamples (A1 to A8, three of them high); each is
  answered in `decisions-log.md`, 2026-12-22.
- run 3, 2026-12-22, 8.8/10, fail (`gate-runner`, independent reader, 7 gaps, G1 to G7).
- Revised after run 3: distinct Gantt ids and named labels (G1: D-5); the shared types
  and both signatures (G2: D-1); when an EPIC is not drawn and when a dependent has no start (G3: D-3,
  D-4); the title in `_log` and in `render`'s table (G4, G6: D-7, 1.2); who gets the two "not recorded"
  notes (G5: D-3, spec); one set of invariant ids (G7).
- run 4, 2026-12-22, 8.8/10, fail (independent reader, 6 gaps): Actionability 9.0, Specificity 8.5,
  Consistency 9.0, Structure 9.5, Disambiguation 8.0, Reference clarity 9.0. G1, G2, G4 to G7 closed; G3
  partly closed.
- Revised after run 4: a roadmap with no dated line (D-3, D-5); a target behind an EPIC with no end, its note
  and INV-4 (D-3, spec); the target note's condition, equal included (D-3); the note order under 3 rated
  EPICs, the single line's place and the bare `not drawn` (D-4, D-5); `log_date_errors` (D-2); the "no"
  branch of OT-3 (`decisions-log.md`).
- run 5, 2026-12-22, 9.1/10, pass (epic-planner, inline by the author of the fixes, reading run 4's gaps and
  the sections changed for them; the independent reader has not seen this text): Actionability 9.0,
  Specificity 9.25, Consistency 9.0, Structure 9.5, Disambiguation 9.0, Reference clarity 9.0 (weighted
  9.125). Held below 10: the forecast rule stands in DEC-3, D-3, D-4 and the spec; the fallback of RISK-4 is
  one clause; some references name a file without an anchor. OT-2 and OT-3 stay with the owner.
- Revised after run 5: the owner dropped the forecast (OT-3, `decisions-log.md`).
- run 6, 2026-12-22, 9.2/10, pass (epic-planner, inline by the author of the cut, after reading the EPIC, the
  PLAN and the spec delta in full; no independent reader has seen the text since run 4): Actionability 9.0,
  Specificity 9.25, Consistency 9.25, Structure 9.5, Disambiguation 9.25, Reference clarity 9.0 (weighted
  9.2). Held below 10: the start rule stands in DEC-2, D-3 and the spec; the fallback of RISK-4 is one
  clause; some references name a file without an anchor. OT-2 stays with the owner.

## The re-shaped PLAN of 2026-12-22 (appetite and stages, one HTML page)

The runs above are of the PLAN with dates and say nothing about this one. An independent reader gates it.

- Plan attack (inline, by the planner), 2026-12-22, four counterexamples folded in: a dependency listed
  after its dependent (1.2); the drift tests failing between 2.5 and 2.6 while two pages are written (2.5);
  a clock read that patching `time.time` misses (2.5); another repository with new skills and an old
  generator (RISK-3).
- run 7, 2026-12-22, 9.1/10, pass (independent reader; 4 gaps, folded)
- run 8, 2026-12-22, 9.2/10, pass (self-scored after the revision and the plan attack)
