# Clarity gate: contracts-in-code

## EPIC readiness check (lightweight, `epic-planning` step 5)

2026-12-19 · `proposal.md` · pass, with open questions · no score (lightweight variant)

2026-12-19 · `proposal.md` after the round 2 re-shape (own skill `design-by-contract`, split of
the trace check) · pass, one open question (Q10) · no score

| Check | Result |
|---|---|
| Problem concrete | Pass: G3, `CC-LSP` review only, invariants only in PLAN rows and tests, no budget left in `cosmic-python` |
| Appetite named, scope held | Pass: stated plainly that the full scope is LARGE; MEDIUM kept by splitting the trace check off (DEC-11), pending Q10 |
| No-gos | Pass: EPIC-specific and the initiative's |
| Key decisions as `DEC-` | Pass: DEC-1 to DEC-12; round 1 answers adopted by the lead for the owner; owner decisions 10, 11, 13, 16 cited |
| Undecided at bet level | Q10 (the split) only |
| Planned against present | Pass: the spike's outcome is marked unknown, with its kill criterion (DEC-2) |
| Single source | Pass: the eight rules and the literature ideas are cited from the seed; neighbours' rules cited by owner |
| Success measures name input, baseline, what must not be used | Pass |
| New-skill obligations named | Pass: DEC-3 lists them from `docs/development/creating-skills.md` |

## PLAN gate (full, `design.md` + `tasks.md`, inline at MEDIUM)

Threshold used: 8.8, the owner's standing rule as relayed by the lead on 2026-12-20 (the
checklist's 8.8 band); the owner confirms it in the closing round.

run 1, 2026-12-20, 8.6/10, fail
run 2, 2026-12-20, 8.9/10, pass (threshold 8.8; below the skill's 9)

| Criterion | Run 1 | Run 2 | Gap left after run 2 |
|---|---|---|---|
| Actionability (0.25) | 8.5 | 9 | task 3.5 waits on open question 1 (brief line against the fixer-card no-go) |
| Specificity (0.20) | 9 | 9 | the skill's description text is left to the builder, bounded by the S7 probes and the 1,024-character cap |
| Consistency (0.15) | 9 | 9 | `inputs/qa.md` Q10 still reads open while DEC-11 is applied |
| Structure (0.15) | 8.5 | 8.5 | anti-patterns are one prose line, not a table (change budget: 3 bytes left) |
| Disambiguation (0.15) | 8.5 | 9 | the error matrix has no separate fallback column |
| Reference clarity (0.10) | 8 | 9 | seed rules cited without an anchor |

Run 1 gaps, fixed before run 2: INV-2's delete path named a path with no test (now `none`); the
switch, the trigger method and the Roadmap cited without anchors; no row for a lens run scoring 0;
task 2.3 named no scaffold command. Item 10 (invariants clause) passes in both runs. No accepted-gap
`DEC-` yet: the gaps above go to the closing round.

The PLAN was derived on 2026-12-20, after the spike (`evidence/spike-report.md`). The icontract spike is
its first task. Spec deltas are written; `openspec validate contracts-in-code --strict` passes.
Scenario sign-off: not asked (R-0033, owner decision 4).
