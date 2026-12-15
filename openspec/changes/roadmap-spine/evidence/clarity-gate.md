# Clarity gate: roadmap-spine

Appetite MEDIUM: attack and both gate runs inline by the planner (P-0006). `design.md` size in
`handover.md` (budget 12,288 bytes).

- EPIC readiness check (lightweight), 2026-12-15, pass: problem stated with its failure case (F-1),
  no-gos present, every key decision a `DEC-` (DEC-1 to DEC-10, by recommendation).
- Plan attack (inline), 2026-12-15, five counterexamples folded in: a proposal without
  `## Appetite` (`context-economy`) would have failed the check or forced an invented size (D-4:
  `—`, 1-unit bar); a Mermaid bar line without a comma after the tag (D-6 form fixed); a gate line
  whose words after the score hold both `pass` and `fail` (D-3: the first word after the score); a
  `tasks.md` with no task line read as `delivered` (D-3: at least one task); generated links failing
  `broken_links` (D-6: links relative to the page).
- run 1, 2026-12-15, 8.8/10, fail (item 10: the owner's render check was not a `@manual` scenario;
  item 12: tasks 2.4 and 2.5 had no `design.md#d-n` anchor, X-n and A-1 had no path; item 4: "should"
  in DEC-7; INV-6's test cell named one test for five paths).
- run 2, 2026-12-15, 9.0/10 on run 1's gaps only (inline), pass. Fixes: `@manual` scenario in
  `specs/roadmap/spec.md` and OT-2 points to it; anchors on 2.4 and 2.5; paths for X-n, A-n, F-n in
  the `tasks.md` header; DEC-7 states a recommendation; INV-6 runs after each INV-2 mutation.

Scenario sign-off by the owner: open (`tasks.md` OT-5).
Accepted gaps: none.
