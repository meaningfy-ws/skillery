run 1, 2026-12-11, 7.35/10, fail (independent attacker and scorer; `attack-gate-run1.md`, gaps G1 to G18)
run 2, 2026-12-12, 9.1/10, pass (inline, gaps only, scored by the author of the fixes, as P-0006 sets for run 2)

Scenarios (`specs/`, and T-2 of `plan-tables.md`) signed off by the owner, 2026-12-12.

After run 2, not re-scored: Q-14, answered by the owner, went into D-3, task 2.4 and one new scenario
(*A hand-over note after the check*). The owner signed off that scenario on 2026-12-12.

## Run 2: the gaps of run 1

| Gap | Closed by |
|---|---|
| G1 per-action gates | D-5 `guards`, T-1, T-2; spec scenario "Publishing does not wait for itself" |
| G2 check gate | D-3 (advance, `inline` against `timeout`, tree key, placeholders, names, runner path) |
| G3 replay | D-2, T-3, INV-3, error matrix |
| G4 fail closed | D-7, DEC-16, error matrix |
| G5 human acts | D-4: the prompt hook's log, not a transcript; the `approve` verb is dropped |
| G6 protected paths | D-8; loose lifts it; the mode is safe because the path is protected in every worktree |
| G7 recognition | D-5 normaliser, T-1 (`gh api`, MCP, `Skill`, pull request head) |
| G8 report | D-12 |
| G9 phase limits | D-9, with the re-gate case |
| G10 spawn rule | DEC-13, D-1 |
| G11 gates across sessions | D-5 (a guarding file gate checks existence); no skill gate guards an action |
| G12 error rows | 14 rows |
| G13 risks | RISK-1 widened, RISK-7; the push of work in progress is settled by DEC-15 |
| G14 worked examples | three |
| G15 budget | 16,331 of 16,384 bytes; tables moved to `plan-tables.md` |
| G16 EPIC outline 3 | narrowing logged in `proposal.md` and D-10 |
| G17 tasks | anchors, test lanes (2.1), launcher (3.1), rule and `hooks.yaml` together, T-2 tests, `@manual` feature (4.4), spikes with fallbacks |
| G18 regex | D-3, task 2.6 |

| Criterion | Weight | Run 1 | Run 2 |
|---|---|---|---|
| Actionability | 0.25 | 7.0 | 9.0 |
| Specificity | 0.20 | 7.5 | 9.25 |
| Consistency | 0.15 | 7.0 | 9.0 |
| Structure | 0.15 | 8.5 | 9.0 |
| Disambiguation | 0.15 | 6.5 | 9.0 |
| Reference clarity | 0.10 | 8.0 | 9.5 |

Found while fixing, not in run 1: in strict mode a lead could not commit work whose skill the
implementer had loaded (`missingExpect` counts only the lead's). Fixed in D-2 and task 2.8.

Known limits, stated and not hidden: the hook facts are unverified until spikes 1.1 to 1.3; the
workflows architecting, contract and sales guard no result, so their tests prove only protected
paths and unchanged phases.
