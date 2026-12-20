## Closing decision round: `rules-to-checks`

Answered 2026-12-20: the owner accepted every recommendation ("accept all").

1. **Gate gaps** (run 1, 8.9/10): the trial project unnamed, the Semgrep patterns unproven
   locally, no code index. Options: accept below 9; revise. **Recommended: accept** under the 8.8
   rule; the first two close inside tasks 4.1 and 1.2 to 2.5.
2. **Scenario sign-off**: the spec-delta scenarios are the acceptance set; no `.feature` (DEC-20).
   Options: sign off; ask for changes. **Recommended: sign off.**
3. **Risks** RISK-1 to RISK-12 as handled in `proposal.md` and `design.md`. Options: accept;
   change a handling. **Recommended: accept.**
4. **End dates**: 2027-06-30 for `mfy-dict-as-model`, `mfy-free-string-key` and each new rule
   while report-only. Options: that date; another. **Recommended: 2027-06-30.**
5. **Trial project** (DEC-7). Options: the owner names it before task 4.1; skip the trial.
   **Recommended: the owner names it before 4.1**; still open.
6. **Edge ceiling** 5 with `EDGE_MAX_COMPLEXITY` as the ratchet. Options: 5; 7. **Recommended: 5.**
7. **`BP-STRICT-BASE-MODEL`** stays partial (base settings and field reads reviewed), so it stays
   in the region. Options: partial; full. **Recommended: partial.**
8. **G9**: `socket`, `subprocess`, `urllib`, `http` in import-linter; file I/O in Semgrep.
   Options: as planned; all in Semgrep. **Recommended: as planned.**
9. **Merge policy**: each stage PR merges into `develop` once `make validate` is green and review
   has passed; the stage 4 PR carries the owner's approval of the moves. Options: as stated;
   owner merges each. **Recommended: as stated.**
10. **External libraries**: none new; all pinned in the scaffold. **Recommended: confirm.**
