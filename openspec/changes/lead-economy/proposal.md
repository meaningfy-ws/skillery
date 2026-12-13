# EPIC: Lead economy

**Starts after:** none

## Appetite

SMALL. One capability (the lead's running cost) touched in a few places: two guardrails rules, one
data key, one role's model, one template line. Existing structure reused as is.

## Why

The lead is the main thread, and on Opus it accounts for about 75 % of the logged cost (about $130
of $174 over three days). Its median context per call is 131k tokens, with 52k of fixed start-up
context. The retro of 2026-12-13 (conclusion 6) names these as the main-thread cost drivers. Every
phase runs on Opus, and the context grows to 150k before a compaction is offered.

Golden-thread parents: the retro
[`retro-2026-12-13.md`](../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md)
(conclusion 6, the recorded failure case) and the seed [`inputs/seed.md`](inputs/seed.md).

## Solution outline

Two levers, both through existing homes:

1. **The lead's model per appetite.** The lead of a SMALL or MEDIUM EPIC runs on Sonnet. Opus is
   kept for LARGE-and-up planning and for hard calls. The person picks the model when the session
   starts, so the rule is applied there, through the hand-over note's Prompt. A Sonnet lead
   that meets a hard call hands that one judgement to an opus subagent.
2. **A context budget for the lead.** A compaction is offered from 100k tokens instead of 150k,
   still only at the safe points of guardrails' *Session hygiene*.

Outcome: a lower main-thread share of the logged cost, and a lower median main-thread context. Both
are measured on the next two delivered EPICs with the retro's own method.

## Key decisions

- **DEC-1**: guardrails §5 (*Subagent dispatch*, the model bullet) owns the lead's model per
  appetite. `epic-delivery` *The team* points to it. Reason: every model choice sits in one
  place; rejected: `epic-delivery` as owner (owner's answer, round 1, Q1).
- **DEC-2**: the role inventory's `lead` role moves from `opus` to `sonnet`. Every agent playing it
  (`team-lead`, `system-architect`, `conceptual-modeller`, `devops-engineer`, `lawyer`,
  `release-manager`, `technical-writer`) declares `sonnet`. The `planner` role (`epic-planner`)
  stays `opus` for LARGE planning. A LARGE delivery or other hard lead work runs as a main
  session started on Opus. Reason: most EPICs are SMALL or MEDIUM, so the default should be the
  cheap case; rejected: a new team-lead-only role (one more inventory row), and leaving the agents
  on opus, which misses every team-lead session (round 1, Q2).
- **DEC-3**: `compact_offer_tokens` becomes 100000 in `session-thresholds.json`, the one home the
  navigator reads, for every appetite. `fresh_offer_min_tokens` (90000) and `context_warn_tokens`
  (250000) are unchanged. Reason: it acts on the 131k median while compaction stays at safe points;
  rejected: a per-appetite key (new code), and 80k (more re-reads) (round 1, Q3).
- **DEC-4**: on a hard call, a Sonnet lead spawns one opus subagent with a fresh brief for that
  judgement, then records the `D-n` itself. A hard call is a decision the PLAN gives no
  recommendation for, a possible re-shape, or a HIGH or CRITICAL impact result. Reason: this reuses §5's
  "opus for judgement", needs no new mechanism and keeps P-0010; rejected: stopping for an Opus
  session (a wait, against P-0010), and no guard (round 1, Q4).
- **DEC-5**: the hand-over template's *Prompt* names the model to start the next session on,
  per DEC-1. Reason: the person picks the model only at session start, and the Prompt is where that
  session starts; rejected: a navigator check (a new mechanism, beyond SMALL).
- **DEC-6**: the effect is measured on the next two delivered EPICs with the retro's Langfuse query
  (main-thread share of cost, median main-thread context) and the `session-retrospective` digest.
  It is recorded as a todo for the assessment session; nothing is built for it. Reason: the effect
  can only be seen after delivery; rejected: an archive that waits for the measure.

## Rabbit-holes

- Detecting the session's model in a hook or the navigator: no CLI field is relied on here; leave
  it for a later EPIC if the measure shows the advice is ignored.
- Rewording the whole of §6: only the one number changes; the safe-point rules stay as they are.
- The 52k start-up context: its own cause (bindings, skill listings, tool schemas) is a separate
  EPIC, not this one.

## No-gos

- No navigator or hook code change, and no new data key.
- No change to how workers' models are chosen (guardrails §5 for spawns, the PreToolUse hook).
- No per-appetite context threshold.
- No mid-session model switch, and no instruction to the lead to switch itself.
- No change to the `planner` role or to `epic-planner`'s model.

---

## What Changes

- `skills/guardrails/SKILL.md` §5: the lead's model per appetite and the hard-call rule (DEC-1,
  DEC-4).
- `skills/guardrails/assets/session-thresholds.json`: `compact_offer_tokens` 100000 (DEC-3).
- `skills/guardrails/assets/role-inventory.json`: role `lead` on `sonnet`. The seven lead agents'
  frontmatter becomes `model: sonnet` (DEC-2).
- `skills/epic-delivery/SKILL.md` *The team* and `references/team-and-briefs.md` (roles and
  models): a pointer to §5 and the Architect row (DEC-1, DEC-2).
- `skills/epic-delivery/assets/templates/handover.md`: the Prompt names the model (DEC-5).
- Specs `subagent-dispatch` and `session-navigation`: 150000 becomes 100000, plus the lead-model
  requirement.
- A text test for the invariants; CHANGELOG line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `subagent-dispatch`: the lead's model per appetite and the hard-call subagent; the compaction
  threshold value.
- `session-navigation`: the compaction threshold value the navigator reads.

## Impact

Seven agent wrappers change model (a behavioural change for every lead session started from them).
The navigator reads the new value without code changes. No API or dependency change.
