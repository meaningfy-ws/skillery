# Seed: lead economy (the owner, from the retro of 2026-12-13)

Created at the owner's approval of the epic consolidation on 2026-12-13. Not yet shaped: the shaping
session writes `proposal.md` from this seed with `epic-planning`.

**Appetite expected:** SMALL.

**Starts after:** nothing. It waits for no other change.

## The problem

The retro of 2026-12-13
([`retro-2026-12-13.md`](../../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md))
reports, over three days of Langfuse logs:

| Measure | Value, as the retro states it |
|---|---|
| Main-thread Opus share of Langfuse cost | about $130 of $174 (75 %) |
| Median main-thread context per call | 131k tokens |
| Fixed context on the first call of a session | about 52k tokens |

Its conclusion 6 reads: "The fixed 52k start-up context and the 131k median context drive the
main-thread cost." The lead runs on Opus for every phase, and its context stays large between phase
boundaries, so each call pays for a long history.

## Two levers

1. **The lead's model per appetite.** Sonnet for SMALL and MEDIUM work; Opus for LARGE planning and
   hard calls.
2. **A context budget for the lead.** Compact at about 100k tokens, against the 131k median, at the
   phase boundaries that the `guardrails` session hygiene already defines (never mid-step).

## Open questions for shaping

These are questions, not decisions. The retro states no cost split by appetite and no effect of
either lever; whatever figure shaping needs beyond the table above is "reported by the coordinator,
to be confirmed in shaping".

- Where does the model rule live: `epic-delivery` (the epic session and the team), `guardrails`
  (*Subagent dispatch*, where a model is already chosen for a worker), or both with one owner and a
  pointer?
- Where does the context budget live: `guardrails` *Session hygiene*, the
  `skills/guardrails/assets/session-thresholds.json` asset that the navigator reads, or both?
- Is a model per appetite advice in the skill, or a setting the navigator or the epic session can
  check?
- Does 100k hold for every appetite, or does a LARGE planning session on Opus need a different line?
- How is the effect measured: the same Langfuse query and the `session-retrospective` digest, on the
  next two delivered EPICs?
- Does the lead's Sonnet run need a guard for the hard calls (when does it hand a decision up to
  Opus)?
