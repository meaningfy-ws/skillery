# Delivery log: generic-task-test-profiles (EPIC D)

**Secondary record, never groomed.** The history of the PLAN: how it was derived, attacked, gated
and revised. `design.md` holds only the current decisions; its *Revision log* says which entry was
corrected when. The full text of each superseded version is in git history of `design.md`
(last layered version: commit cc7ed6a, 2026-12-05).

## Timeline

| Date | Event | Decisions |
|---|---|---|
| 2026-11-13 | EPIC shaped, readiness-checked, owner rounds 1 and 2 | DEC-1 to DEC-7 |
| 2026-11-14 | PLAN derived from A's gated design; owner round 3 | DEC-8, DEC-9 |
| 2026-11-14 | Attack by a fresh subagent (AT-1 to AT-21); owner round 4 | DEC-10 |
| 2026-11-14 | Gate runs 1 to 5: 8.9, 8.8, 8.9, 8.8, 9.0 PASS | gaps G-1 onward folded |
| 2026-11-14 | Owner round 5 re-shapes the proofs (an assessment, not a test); gate runs 6 (8.9) and 7 (9.1 PASS) | DEC-11 |
| 2026-11-14 | A delivered; PLAN checked against A's files (R-1 to R-12); reconciled with siblings | D-15 to D-26 |
| 2026-11-14 | Owner decision on the reader's tool list and a thin reader agent; not gated | DEC-12, DEC-13, D-27 |
| 2026-11-15 | Owner's settlement of the open EPICs (reassessment S-5, S-9, S-10, order); baseline tallies dropped; not gated | D-28 to D-33 |
| 2026-11-16 | Read against the lean skills of `lean-skills` (7d85edd); sales profile folded into the message profile; not gated | D-34 to D-39 |
| 2026-12-05 | Read against `develop` 5d636db; Invariants and anchors added; inline attack AT-22 to AT-29 | D-40 to D-48 |
| 2026-12-05 | Owner round 6 (Q-16 to Q-19), all recommendations accepted | DEC-14, D-49 |
| 2026-12-05 | Attack by subagent, AT-30 to AT-37 | D-50 |
| 2026-12-05 | Gate run 8: 8.3/10 FAIL (superseded text in design); design rewritten to current decisions only, history moved here; D-38 recorded in the EPIC | DEC-15, D-51 |

## Checked against A as delivered (2026-11-14, commit 48dfc9c)

| # | Assumed from A's design | Found in A's files | Used in |
|---|---|---|---|
| R-1 | The file is `references/generic-writing.md` with the seven columns of A's D-2 | Holds | D-10, D-11 |
| R-2 | A's `gap` rows for `VAL` and `ROB` name D | Holds, and a third row, `ADQ`, names D too | D-10 |
| R-3 | Inventory ids are `CHK-<n>`, unpadded | Holds | D-10 |
| R-4 | `tests/test_test_strategy.py` checks ids and a row per question | Holds; must stay green | D-10, task 3.1 |
| R-5 | The stance is *adversary*; the loop and the definition of a test have headings | Holds | D-1 § 2 |
| R-6 | Which skills carry A's pointer line | All owning skills but `sales-conversations` | D-10 |
| R-7 | The Quick Start quotes the `VAL` gap | Holds in other words | D-10, D-17 |
| R-8 | `recipient-reader` is a `CLR` check of `generic-writing` | Holds: `CHK-95` | D-4 |
| R-9 | A's LinkedIn probe expects `test-strategy` | Holds | D-12 |
| R-10 | The contract and sales workflow files carry `criteria` | Hold; they contradict no profile | Non-Goals |
| R-11 | One `CHK-<n>` per row; two rows may share an id | Holds | D-10 |
| R-12 | *Moment* is "workflow and phase, or any" | Does not hold: short free text | D-10 |

Task 1.1 re-reads this table and the held list of design D-40.

## Attacks

| Id | Finding | Folded into (current decision) |
|---|---|---|
| AT-1 | The "leaves the company" pattern matched a `sales-operations` prompt | D-11: the question form |
| AT-2 | The test stayed red until stage 3 | D-11, D-13: assertions per stage |
| AT-3 | `Agent` lets scheduled sales runs start the reviewers | DEC-10, D-5, RISK-2 |
| AT-4 | Feature Backgrounds must name every agent skill | D-5, error matrix |
| AT-5 | The brief's guard pattern was not in the brief | D-11 |
| AT-6 | "Back to the draft" contradicted "Tolic changes no term" | D-6 |
| AT-7 | The post's two steps had no home | D-2, D-3 |
| AT-8 | Baseline runs could load installed skills | D-11: isolated runs |
| AT-9 | The baseline bar could not fail | D-11: O-5; RISK-10 |
| AT-10 | The planted flaws were named by the attack lists | D-18 (returned as AT-33) |
| AT-11 | A's probe as a near-miss; blog explainers | D-12; RISK-11 |
| AT-12 | RISK-1 assumed no nesting on Claude Code | RISK-1, D-7 |
| AT-13 | A skill may not link into another skill | D-2, anti-patterns |
| AT-14 | Pasted drafts and a "top model" broke live requirements | D-9 |
| AT-15 | A row with two check ids, and a role in a row | D-10 |
| AT-16 | The headline requirement restated `test-strategy` | spec `test-strategy` |
| AT-17 | Skip-when-missing hid a renamed file | D-11 |
| AT-18 | Role patterns missed the hyphen form | D-11 |
| AT-19 | A proposal email had two candidate profiles | D-3 |
| AT-20 | Where trigger results are recorded | D-12 |
| AT-21 | `guardrails`' description before and after; UC-W7 | D-1, D-12, D-14 |
| AT-22 | The lawyer's scoped `Agent` cannot start the reader | D-5, DEC-14 |
| AT-23 | The growth ceiling passed the budget; `wc -c` counts frontmatter | D-41 |
| AT-24 | A new agent needs role, matrix model, persona, Scenario Outline | D-44, RISK-12 |
| AT-25 | An agent body pointing to the reference breaks D-9 | D-44 |
| AT-26 | The installed dispatch name is namespaced | D-5, D-44 |
| AT-27 | Assertions still named `sales-conversations` | D-11 |
| AT-28 | `generic-writing.md` closes with no test holding it closed | D-10, INV-4 |
| AT-29 | A delegated `proposal-writer` may not nest at default depth | RISK-13 |
| AT-30 | `use_case_coverage` fails a new agent in no use case | D-14, task 1.5 |
| AT-31 | Static probes prove nothing about firing | D-12, RISK-17 |
| AT-32 | The tool-table lint passes an added `Bash` | D-11, INV-5 |
| AT-33 | The planted flaw is named by the brief | D-18, RISK-14 |
| AT-34 | A plugin named `baseline` renames the reader | D-11 |
| AT-35 | `sales-agent` does not load `executive-communication` | D-5 |
| AT-36 | `commercial-portfolio` rewrites `proposal-writing` | RISK-15 |
| AT-37 | R2's rows may name a role | RISK-16 |

## Gate runs

| Run | Date | Commit | Score | Result |
|---|---|---|---|---|
| 1 | 2026-11-14 | f579064 | 8.9 | fail, 7 gaps folded |
| 2 | 2026-11-14 | 0a8a1a0 | 8.8 | fail, 6 gaps folded |
| 3 | 2026-11-14 | 3a3f2a9 | 8.9 | fail, 9 gaps folded |
| 4 | 2026-11-14 | c97c17a | 8.8 | fail, 4 gaps folded |
| 5 | 2026-11-14 | d144b6c | 9.0 | pass |
| 6 | 2026-11-14 | 1262314 | 8.9 | fail (after DEC-11), gaps folded |
| 7 | 2026-11-14 | e2ddaf1 | 9.1 | pass |
| 8 | 2026-12-05 | worktree | 8.3 | fail: superseded text in design; fixed by D-51 |

The authoritative gate record is `clarity-gate.md` in this folder.
