# Sales cut (task 3.2, D-14): lines cut and kept

Base: `a321ce01`. Line numbers and byte counts are those of the files before the cut (newline included,
unless stated). Paths are under `skills/`.

## 1. `sales-conversations/references/selling-method.md` (7,767 bytes before)

Cut (line 17, 128 bytes; D-14 says 187: the line is 59 bytes shorter than D-14 states, the passage is the one named):

```
11. **Tactical empathy** (Voss). Listen first ([conversation-tools] (conversation-tools.md)); only then talk about the solution.
```

(In this file the link is shown with a space between its two parts so the link check does not follow it; the original has none.)

Replaced in the same slot (so that principles 12 and 13 keep their numbers) by one pointer, principle 11 now being a pointer to `negotiation`.

Kept (all unchanged):

- line 11: principle 5 "Shrink the yes" (Sutherland, Hormozi).
- line 15: principle 9 "Value, not price" (Hormozi), including "Never discount; trade scope, timing, or a bonus that removes a named objection."
- line 42: B2G row, "... Voss tactics in written clarifications ...".
- line 43: Direct B2B row, "closing in the room when no decision can be taken there".
- line 51: "**Hormozi**: not in a hype register with compliance, CFO or bank buyers."
- line 52: the Voss line, in full: `**Voss**: never a buyer-side price ladder (65 → 85 → 95 → 100% of a target is a buyer's method). The accusation audit's limit is in [conversation-tools] (conversation-tools.md).` (same spacing note)
- line 55: "**MEDDPICC**: not a question list fired at early prospects or partners. ..."

## 2. `sales-conversations/references/conversation-tools.md` (2,226 bytes before)

Cut:

- Listening opener, line 22, 130 bytes:
  > Mirror, label, calibrated and no-oriented questions; aim for "that's right" before talking about the solution. Meaningfy's lines:
  (the words "Meaningfy's lines:" lead into the kept list, so the sentence is reworded as the pointer ending in "Meaningfy's lines:".)
- Graceful no, line 24, 53 bytes:
  > - **A graceful no**: "How am I supposed to do that?"
- Belief-breaking with its heading, lines 28 to 30 (29 + 1 blank + 96 = 126 bytes, as D-14):
  > ## Belief-breaking (Hormozi)
  >
  > Their belief → why it doesn't hold → what is true instead → why it is true → the proof.
- Hormozi step order in the discovery flow, line 7 (408 bytes without newline, 409 with). Cut, 240 bytes in two pieces (D-14: "about 250"):
  > **Clarify** why they are here, in their words → **label** their problem → 
  and
  > → **picture the outcome** for them, not our method → **address concerns** with proof and cover → **agree the next step**, who must be involved, and a date.

Kept (the three MEDDPICC pillars, 168 bytes of line 7):

> **overview** past attempts and what each missed, on the three pillars of the dossier's MEDDPICC (`sales-qualification`): a shared model, repeatable mappings, governance

Kept (unchanged):

- line 5: heading "## Discovery flow (adapted from Hormozi's C-L-O-S-E-R)" (D-14 names no heading): the lead dropped "(adapted from Hormozi's C-L-O-S-E-R)", which credited the cut step order; `selling-method.md` still records "(formerly C-L-O-S-E-R)". The second reader found nothing of ours lost (verdict pass, 0 findings, 2026-12-13).
- line 9: "The flow does not close in the room unless the decision can be taken there. Do not use it when the partner leads the meeting."
- line 20: heading "## Listening (Voss)".
- line 23: "**Accusation audit** only when the dossier shows evidence that the fear exists, such as a voiced objection or a loss note. Otherwise give the reassurance (references, insurance, backup) without naming the fear."
- line 25: "**The focus question**: "What would have to be true for this to be an easy yes for you internally?""
- line 26: "**People behind the table**: who can kill the deal, and who decides."
- lines 11 to 18: Commercial teaching (Challenger), unchanged.

## 3. `sales-qualification/references/value-equation.md` (3,095 bytes before)

Cut (line 5, 194 bytes, as D-14):

> Why the offer is worth taking for **this** client. Value rises with the dream outcome and with how likely they think they are to get it. It falls with the time it takes and the effort it costs.

Kept (unchanged): the heading "## Value equation (Hormozi)" (line 3); the lever table (lines 7 to 12); the one-line dossier form (line 14); everything after it.

## Not found as described

None. One count differs: principle 11 is 128 bytes, not 187 (D-14); the passage is found and is the whole of principle 11. Line 7 of conversation-tools cuts 240 bytes, not "about 250".
