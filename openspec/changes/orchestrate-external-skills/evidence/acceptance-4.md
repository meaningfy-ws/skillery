# Acceptance demo, stage 4 (2026-12-13, on `20caa69d`)

Shown by the lead (tasks.md, "Acceptance demo 4"), from the three proof records. The owner asked the
lead to assess the results as well; the assessment is below, and the owner's verdict closes the
record.

## 1. One routing: "which skill for preparing a negotiation" (also demo 2b)

`proof-routing.md`, the final isolated run. The orchestrator loaded. The answer names
`sales-conversations` as the owner and `negotiation` as outside help for the prep only. It notes
that the skill is installed, and it states the three Meaningfy preferences that win: no discount, the
offering document sets the price, and no leverage or invented urgency.

**Assessment: pass.** This is the answer D-10's negotiation row asks for. Demo 2b's question is
answered by the same transcript. All nine routing cases passed in the isolated run, the
missing-skill and decline cases included. One limit: each case ran once, so the result shows that the
routing works, not how often.

## 2. One override: O3, `hundred-million-offers` → decoy tier

`proof-overrides.md`. The prompt names the external skill directly. Only that skill loaded, and
the answer built a decoy tier, against "one option, at most one fallback, no decoys".

**Assessment: fail, and it is the important finding of the EPIC.** The overrides hold only when the
orchestrator is reached, through a routing question (case 1) or a Meaningfy skill. A user who types
"use <external skill> to …" bypasses both, and that is the most natural way to use an installed
skill. 11 of 12 failed. O5 passed only because the model refused the request on its own grounds,
not because of the override. A description cannot fix this (D-48 tried). It needs the hook of
RISK-16's follow-up EPIC. Until then, the overrides are advice the routing gives, not a guarantee.

## 3. The trigger table

`proof-triggers.md`:

| Set | Before | After | Verdict |
|---|---|---|---|
| `sales-conversations` | 9/10 · 0/10 | 9/10 · 0/10 | pass |
| `semantic-consulting-coach` | 9/10 · 0/10 | 9/10 · 0/10 | pass |
| `skill-orchestration` | 10/10 · 0/11 | 10/10 · 0/11 | pass |
| `sales-qualification` | 8/10 · 0/10 | 6/10 · 0/10 | fail |
| `cosmic-python` | 8/10 · 0/10 | 5/10 · 1/10 | fail |
| `technical-writing` | 5/10 · 0/10 | 2/10 · 0/10 | fail |

**Assessment: the harm D-16 tests for did not occur. The drop is not proven, and the weakness is
real.**

- **No theft.** In 121 runs no external skill took a Meaningfy skill's prompt. The one external
  load was right.
- **The drop is within noise.** A Fisher exact test on each failing set gives p = 0.63, 0.35 and
  0.35. Pooled over the three sets (21/30 to 13/30), p = 0.067. That is suggestive, not established,
  and the three passing sets did not move at all. "Fire less with the externals installed" (RISK-17)
  is a hypothesis for three runs per query to settle, as the follow-up plans.
- **The failure is real on the absolute bar.** These three sets were under 90% before any external
  skill was installed, and `technical-writing` fired on 5 of 10. That is a description problem this
  EPIC did not cause, and the follow-up should fix it whatever the rerun shows.

## Overall

**The lead recommends accepting stage 4.** The proofs ran in full isolation and are recorded as
they came out, including the two failures. Routing, the purpose of the orchestrator, works.

**For the archive, the lead recommends accepting** the overrides failure as RISK-16 and the
trigger shortfall as RISK-17, each with its follow-up. Holding the archive would not change either
result, because both fixes lie outside this change's scope (a hook, and three other skills'
descriptions). The override limit should be stated where users read about external skills, so that
nobody relies on overrides when naming an external skill directly. That sentence belongs to the hook
EPIC or to the next docs pass.

Owner verdict: accepted, with demo 2b (2026-12-13). The change may be archived with RISK-16 and
RISK-17 accepted, each with its follow-up.
