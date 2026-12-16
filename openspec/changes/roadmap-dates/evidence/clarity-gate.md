# Clarity gate: roadmap-dates

Appetite MEDIUM: attack and both gate runs inline by the planner. `design.md` is 10.6 KB of its
12,288-byte budget.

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
