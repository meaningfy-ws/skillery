# Clarity gate: test-setup-lanes

Readiness check (lightweight, on the EPIC), 2026-12-19: pass, after success measures with baseline
and "not reached by" were added. Open: the owner's round in `inputs/qa.md` (proposed answers).

Plan attack (inline, SMALL), 2026-12-19: 4 findings, folded into the PLAN before run 1: L-1 read
every lane's dry run, but `make -n test-changed` runs its recipe (L-1 now reads the template
texts); P-4 collected all of `tests/` and would import the pytest-bdd example (P-4 names two
files); a doc-only modernisation has nothing to pin, and `PYTEST_DISABLE_PLUGIN_AUTOLOAD` makes
the flag unknown (two error-matrix rows).

run 1, 2026-12-19, 8.5/10, fail
- Gaps (inline):
  1. Task 1.2's acceptance cites L-2, which needs the lane task 1.6 adds.
  2. Task 1.6 names "the queue lane-check test", not the test.

run 2, 2026-12-19, 9.2/10, pass
- Inline, on run 1's gaps only:
  1. Fixed: 1.2 is accepted by P-2, L-1 and `test_every_lane_without_test_control_is_unchanged`.
  2. Fixed: 1.6 names `test_the_queue_profile_writes_the_lane_check_and_it_passes`.

re-check 2026-12-19, round 2 decisions 10, 12, 13, 15, 16, 9.2/10, pass
- Items touched (scope, acceptance, risks, open questions) re-read on DEC-7, DEC-8, D-4, D-5,
  RISK-1, RISK-2, RISK-6, tasks 1.3 and 1.7: both byte sums stated and measured (`project-setup`
  -16, `cosmic-python` -1), each Done when checkable, no open question left. No new gap.

Scenario sign-off: not asked of the developer (R-0033; brief, decision 4). The spec delta's six
scenarios map to probes P-1 to P-4, L-1 and L-2 (`design.md` D-6).
