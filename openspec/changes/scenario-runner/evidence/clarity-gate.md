# Clarity gate: scenario-runner

- run 1, 2026-12-15, 8.4/10, fail (gate-runner, independent reader; item 10 invariants clause; gaps 1 to 7)
- run 2, 2026-12-15, 9.1/10, pass (epic-planner, inline, reading only gaps 1 to 7; R-0005)

## Run 2: the gaps

1. Invariant "none" cells: INV-2 update and replace, INV-3 bulk, INV-4 internal each name the reason
   and the test that holds it. Closed.
2. D-12 task numbers: 1.9 to 1.11 and 3.7 to 3.10 match `tasks.md`; the contents live only there. Closed.
3. DEC-14 and DEC-15 point to `design.md#d-2` and `#d-5`; the header says DEC-1 to DEC-15 in the
   EPIC, DEC-16 to DEC-20 in the design. Closed.
4. The `stopped` and login-expiry signals: OQ-6 in the design, OQ-9 in `tasks.md`, task 2.2 names
   them; until then a budget stop counts as `error`. Closed as an open question with an owner task.
5. `INSUFFICIENT`: `compare` only reports; `run --rerun` reruns `infra` runs up to `max_reruns`. Closed.
6. Links: the design header links DEC-n, X-n, SY-6, `evidence-scope` and RISK-n. Closed.
7. Budget: `design.md` is 15,997 bytes, under 16,384. Closed.

Remaining deduction: item 4's signals are deferred to the spike (OQ-6), not designed.

## Scenario sign-off

Skipped under R-0033; recorded in `inputs/qa.md` and `tasks.md` OQ-8.
