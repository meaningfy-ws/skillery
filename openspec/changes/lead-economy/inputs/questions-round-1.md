# Questions, round 1 (2026-12-13)

Secondary record: never deleted or groomed. The EPIC (`proposal.md`) is the shaped truth.

## Read before the round

- `inputs/seed.md`; the retro `archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md`.
- `skills/guardrails/SKILL.md` §5 and §6; `skills/guardrails/assets/session-thresholds.json`
  (`compact_offer_tokens` was 150000); `skills/guardrails/assets/role-inventory.json` (role `lead`
  on `opus`, played by seven lead agents, all declaring `model: opus`; the lint
  `agent_model_matrix` keeps agent and role equal).
- `skills/epic-delivery/SKILL.md` (*The team*), `references/team-and-briefs.md` (roles and models),
  `assets/templates/handover.md`.
- `mods/navigator/lib/hygiene.ts` (reads `compact_offer_tokens`, offers at a safe point).
- Specs naming 150000: `subagent-dispatch`, `session-navigation`.

## Stated by the owner in the session brief (not asked)

- A session cannot switch its own model mid-way; the person picks it at start.
- Workers' models are already chosen by guardrails §5 and enforced by the PreToolUse hook.
- Measuring the effect: assumed, uncorrected: the retro's Langfuse query and the
  `session-retrospective` digest on the next two delivered EPICs, left as a todo for the assessment
  session.

## Questions and answers

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 1 | Where does the lead-model-per-appetite rule live, and how does it reach the person? | `epic-delivery` owns, guardrails §6 points, hand-over names the model, no navigator check | **guardrails §5 owns**, epic-delivery points to it |
| 2 | The `team-lead` agent and the `lead` role are `opus`: what changes? | Both to `sonnet` (the other lead agents follow) | **As recommended** |
| 3 | Compaction offer at about 100k? | `compact_offer_tokens` 100000, every appetite, safe points only | **As recommended** |
| 4 | What does a Sonnet lead do on a hard call? | One opus subagent with a fresh brief; the lead records the D-n | **As recommended** |

## Risk (proposed, uncorrected)

A Sonnet lead makes a worse judgement on a hard call and the miss shows only at merge or later.
Mitigation: DEC-4 (an opus subagent for the hard call) and the stage checker.
