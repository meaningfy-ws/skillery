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

The PLAN is not derived now: it waits for `integrity-guard` to be archived. The icontract spike is
its first task. Spec deltas are written; `openspec validate contracts-in-code --strict` passes.
Scenario sign-off: not asked (R-0033, owner decision 4).
