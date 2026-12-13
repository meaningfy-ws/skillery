# Clarity gate runs (evaluate-catalogue PLAN)

run 1, 2026-12-05, 8.5/10, fail
run 2, 2026-12-05, 9.25/10, pass
run 3, 2026-12-12, 9.2/10, pass (inline, the change only: D-9, the held-out half; scored by its author)

Run 3 read D-9 against the spec delta, tasks 1.4 and 3.2, INV-5, the anti-pattern row and the run
counts of D-5: they agree. One limit: rerunning "before" for a replaced held-out query costs runs that
D-5's table does not list; they count against the stage's approval.
