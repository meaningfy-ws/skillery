# Clarity gate: product-discovery

## Runs

- run 1, 2026-12-22, 8.5/10, fail (independent reader; Actionability 8.0, Specificity 8.5,
  Consistency 9.0, Structure 9.5, Disambiguation 7.5, Reference clarity 8.5; items 1, 10 and 12
  failed; gaps G1 to G9)
- run 2, 2026-12-22, 9.0/10, pass (inline, by the planner who wrote the revision; Actionability 9.0,
  Specificity 9.0, Consistency 9.0, Structure 9.5, Disambiguation 8.5, Reference clarity 9.0). The
  score reaches the bar with no margin. Item 10's invariants clause failed when the run was scored and
  holds since the owner confirmed INV-1 to INV-3 the same day (`inputs/qa.md#invariants`).
- run 3, 2026-12-22, 9.0/10, pass: self-scored by the planner, amendment round 2026-12-22, not an
  independent run (Actionability 9.0, Specificity 9.0, Consistency 9.0, Structure 9.5, Disambiguation
  8.5, Reference clarity 9.0; no margin). The 14 items hold. Item 10: INV-1 to INV-3 are unchanged in
  wording, so the owner's confirmation stands.

What holds run 3 down: D-12 is assumed (discovery merged before shaping, the log line's numbers, the
page reading on the user's word); three of its checks are read from PLANs, not from built code; tasks 1.6
and the last part of 3.4 depend on which change lands first.

What holds run 2 down: rows typed in `mock.ts` are seen by no gate (RISK-9); several states of the
skill are assumed and not the owner's (D-2, D-4, D-11); the CI job has not run on a runner.

### Gaps of run 1

| Gap | Answer |
|---|---|
| G1 invariants never confirmed | Closed: the owner confirmed all three, 2026-12-22 (`inputs/qa.md#invariants`) |
| G2 order of topics | Fixed: D-11 step 1, assumed |
| G3 starting states | Fixed: D-11 steps 2 to 5 and the error matrix |
| G4 CI job | Fixed on paper: D-9. Not run on a CI runner |
| G5 task order | Fixed: 1.3 and 1.4 swapped. `KeyError: 'screens.csv'` reproduced; the reader was right and the attacker's note that no render test breaks was wrong |
| G6 baseline cannot be scored | Fixed: `evidence/baseline-protocol.md` |
| G7 two scenarios without a check | Fixed: two `@manual` scenarios |
| G8 task 3.5 | Fixed: the existing probe gains `near_miss_of`; tag and pattern given |
| G9 references | Fixed: path and anchor for each |

### Plan attack

2026-12-22, 11 findings. "Run" means seeded in scratch; results in
`evidence/spike.md#escapes-after-the-plan-attack`.

1. A1 switch bypassed: fixed. The model step writes the switch; `test_missing_live_adapter_fails`,
   `test_live_is_mock_fails`, `test_live_build_reads_live`. Run.
2. A2 dropped parameter compiles: confirmed under `strict`, fixed by `adapter<Port>()` and
   property-style members; `test_dropped_parameter_fails`. Run.
3. A3 `test.fail`: fixed, banned with `skip`, `fixme`, `only`; `test_skipped_test_fails`. Run.
4. A4 hand-written data: the file and import escapes are banned, one case each in
   `test_hand_json_fails`. Run. Deferred: rows typed in `mock.ts` still pass (RISK-9); INV-2 is narrowed
   to JSON files.
5. A5 stale build: fixed, `e2e` builds first and reuses no server. The clean run
   passes; a stale build was not seeded.
6. A6 one-prompt baseline: fixed with G6.
7. A7 a subagent cannot brainstorm: fixed, it runs only the prototype loop on an approved seed.
8. A8 data change not shown: confirmed, fixed by a rerun of the model step and a page reload;
   `test_model_edit_shows_after_model_step`. Run.
9. A9 CI job: as G4.
10. A10 Node version: the gates pass on Node 22.24.0. Run. CI uses Node 22.
11. A11 seed without records: fixed, D-4 says what both sections hold.
