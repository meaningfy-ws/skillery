# Replay — the `test-time-cuts` stage through the new text (DEC-12, task 1.7)

Source: rdf-persistence, change `test-time-cuts`, 2026-11-28 (`inputs/seeds/issue-393.md`).
Four parallel builders in one worktree; task 1.3 edits `tests/conftest.py` and `pytest.ini`.
Fast lane about 11,500 tests, about 13.5 min a run.

| Step | Old text (as it ran) | New text (`stage-loop.md` step 2, ledger) | Test runs |
|---|---|---|---|
| Builders' task gates | each change-based gate falls back to the fast lane after 1.3: 4 queued runs, about 50 min | the brief marks the worktree `shared with …`; each builder runs narrow checks (its edited test file, lint) and the non-test checks only | 4 → 0 |
| Red lint on another builder's file | the builder asks the lead, which costs one decision per report | reported, not fixed, and does not block (`team-and-briefs.md`, *Parallel builders*) | — |
| T2 (two diffs touched `tests/conftest.py`) | re-run the task gate (the fast lane again) | the lead runs only the tests `tests/conftest.py` selects, unqueued | 1 fast lane → 1 narrow run |
| T1 on a one-space formatting fix after a green gate with its log | re-run the task gate (the fast lane) | the outcome is not in doubt, so no test re-runs; lint may re-run | 1 → 0 |
| Challenge | the full gates once | the full gates once (unchanged) | 1 → 1 |
| After the fix pass | T3, the full gates | T3 unchanged (DEC-11) | 1 → 1 |

Result: before the PR, fast-lane-sized runs drop from 5 or 6 (four task gates, plus T1 and T2
re-runs, plus Challenge) to 1 (Challenge), plus one narrow T2 run. No T1 test re-run for the
formatting fix. Both acceptance conditions of task 1.7 hold.

Risk check (RISK-1): had task 1.3 been the stage's riskiest task, it would have had its own
worktree and a normal task gate. Its conftest change would then have been caught at its own report,
and the other three builders would still have run no test gate.
