# Clarity gate log: retire-opencode-distribution (PLAN = design.md + tasks.md)

Run before the gate: one adversarial attack (subagent, P-0006 at LARGE). Its 10 findings were folded
in: D-2 keeps the alias check, D-3 widens the pattern and allow-list, D-4b adds the eight specs, D-6
hashes the files on disk, and task 1.3 stops breaking on a live marker. It also added test-table
rows, error-matrix rows and the extra files in 1.5 and 2.2.

- run 1, 2026-11-29, 8.4/10, fail (subagent). Gaps: 1 symlinks/directories crash P3; 2 Purpose
  route contradictory; 3 grep pattern inconsistent; 4 task anchors missing; 5 task 1.3 vague; 6 D-6
  evidence path; 7 no Fallback column; 8 fewer than 3 worked examples; 9 manual checks without
  `@manual` Gherkin; 10 `lint.py` leftovers unnamed; 11 legend lacks `A`; 12 D-5 choices left open.
- run 2, 2026-11-29, 9.2/10, pass (inline, read only the 12 gaps). Each is closed: 1 D-3 + error
  matrix; 2 D-4 + Open Questions; 3 D-4b, 2.0, 2.6; 4 explicit anchors, every task cites one; 5
  task 1.3; 6 D-6; 7 Fallback column; 8 D-3, D-4b and D-6 examples; 9
  `tests/features/claude-only-distribution.feature`; 10 task 1.2; 11 D-4 legend; 12 D-5 table.

No gap accepted below 9, so there is no `DEC-` to record.
