# Clarity gate

Plan attack, 2026-12-23, inline (MEDIUM, P-0006): four breaks, each fixed before run 1: a brownfield
repository could take a lighter style with no gate (D-3); a promotion kept the old `AGENTS.md` line
(D-6); findings (e) and (h) were ambiguous (D-5); "scaffolds as before" ignored the check (D-3).

run 1, 2026-12-23, 8.9/10, fail: the `AGENTS.md` style line of finding (f) had no fixed form; task 2.3
could take a fourth file.
run 2, 2026-12-23, 9.2/10, pass: both gaps closed (D-3; the warning moved to task 2.2). Invariant rows
INV-1..3 name all six write paths, a kind, a home and a test per path.

Accepted gaps: none.
