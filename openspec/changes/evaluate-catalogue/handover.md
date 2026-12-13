# Hand-over: evaluate-catalogue, after stage 0

## Done
Stage 0 complete: 0.1 (drift table re-dated 2026-12-14, folded into the PLAN), 0.2, 0.3 (README and
`plugin-eval.yml` on one route), 0.4. No model ran.

## Decided since the PLAN
DD-4 to DD-7 (design.md, Delivery decisions). The one that matters: batch A's list is empty by
D-7's rule, because `agent-runtime` already sized the descriptions and `make lint` enforces the caps.
#445 is not covered by batch A; `agent-runtime` delivered it.

## Open
- **Q-1 (owner):** keep batch A, redefined as "skills whose trigger set misses" (recommended), or
  drop stage 3. Ask it with the stage 1 estimate.
- Stage 1 needs the owner's amounts (tasks 1.1, 1.3), as dated rows in `inputs/approvals.md`.
- Held files (DD-5): `test-strategy` and the others while `review-restructure` and `role-rules` run.
- Task 1.2 confirms that `claude plugin eval` honours a grader's `max: 0` (DD-3, L2-3).
- Issue #445 is still open on GitHub; the owner may close it with a pointer to `agent-runtime`.

## Next
Stage 1: present the calibration estimate (2 runs) as one question and wait. Read first: tasks.md §1,
design.md D-2, D-5, D-9, DD-4, DD-5.

## Prompt
Act as the team lead. Stage 0 of openspec/changes/evaluate-catalogue is merged; start stage 1 from
handover.md: present the calibration estimate and Q-1 to the owner, and wait.
