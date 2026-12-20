# EPIC: live-conversation

**Parents:** the owner's request, decisions and added seeds of 2026-12-19 (`inputs/seeds/session-brief.md`, `inputs/qa.md`); background only: `inputs/seeds/Skillery modelling and architecture toolkit specifications that drive code.md` (this EPIC is none of its packages).
**Starts after:** none. `shape-kinds` lands first among the EPICs that edit `skills/epic-planning/SKILL.md`; this one rebases on it.

## Why

A lead agent (one that talks with a person: planner, architect, modeller) is told how to ask in four
places, in different ways, and nowhere how to report or which words to use:

| Where | What it says today |
|---|---|
| `epic-planner` glue, `epic-planning` step 2, `seed-intake.md` | One round per message, one concern per question, options and a recommendation |
| `system-architect`, `conceptual-modeller` glue | "State your view and plan in a few lines, ask, then act": no round, no options |
| `project-setup` `interview.md` | Recommended first, echo back, write only on an explicit yes |
| `epic-delivery`, *Questions to the developer* | Explain each term, options, one recommended with its reason, one round |

Nothing says to lead with the result, to show a table or diagram before prose, to propose a picture
and ask on it, when to ask an open "why" instead of offering options, or how to confirm in few
words. The owner asks for language "clean and clear and sharp", "visual communication preferred to
prose", "results oriented", "agent work economy", visuals proposed "as one of the elicitation
method", "why questions … besides confirmations", and confirmations "as maximally dialecticly
efficient" as possible (`inputs/seeds/session-brief.md`). Economy here means fewer turns and less
text per decision.

## Appetite

**MEDIUM.** One new small skill in `meaningfy-core`; seven neighbour files cut their copy and cite it.
Rewriting a neighbour's method (the round cap, the decision card, the interview groups, how to draw a
diagram) or touching another agent is an overrun.

## Kind

general

## Solution outline

1. **One home for the live conversation.** `live-conversation` owns how a lead agent talks with a
   person in a session: what it reports, how it asks, how it confirms, in which words.
2. **Four ways to ask, each with its moment.** A decision question (options, one recommended); an
   open question (who, what, when, where, why, how) while options cannot yet be offered; a proposed
   visual the person corrects; a confirmation in the fewest words.
3. **Neighbours cite, never restate.** Each file in the Why table keeps its own method and replaces
   its copy of the format with a citation; `epic-planning` ends smaller than it starts.
4. **Proven by behaviour.** The same scenarios run without the skill (the failure case) and with it.

**Success measure.** Inputs: the baseline scenarios of the PLAN. Baseline: the same scenarios without
the skill. With the skill, every checklist item of the PLAN's scenarios passes. Must not be reached
by: dropping the context a person needs to decide, or by more turns.

## Key decisions

- **DEC-1** One new skill, `live-conversation`, in `meaningfy-core`, is the single home for how a
  lead agent converses with a person. Because: the owner chose option B and the name. So: no bundle
  is re-cut; the body stays under the 6 KB target.
- **DEC-2** The question format moves from `epic-delivery` to `live-conversation`; `epic-delivery`
  keeps when a lead may ask and when it must stop. Because: one fact, one owner (owner, Q2). So:
  `epic-planning` step 8 cites the new skill; a spec delta records the move.
- **DEC-3** The decision card for a decision taken later and alone stays in
  `executive-communication`; the new skill cites it. Because: already owned. So: no card field is
  restated.
- **DEC-4** Register by purpose stays in `meaningfy-voice`, texture in `explanatory-writing`,
  document form in `technical-writing`, diagram craft in `architecture` and `conceptual-modelling`,
  question content in `epic-planning` and `semantic-consulting-coach`. The new skill adds when and
  how to ask, report and confirm, and the words per role. Because: one owner per fact.
- **DEC-5** The files that cut their copy are those of the Why table: three lead agents,
  `epic-planning`, `project-setup`, `epic-delivery`. No other agent changes (Q3).
- **DEC-6** Method rules stay with their method: the round cap and the test-scenario, invariants and
  risk questions in `epic-planning`; the interview groups in `project-setup`; the question bank in
  `semantic-consulting-coach`. Because: they say what to ask, not how to talk.
- **DEC-7** The failure case is the without-skill run of the baseline scenarios, written before the
  skill. No private rule of the owner is quoted or cited; the skill states the practice in its own
  words (Q4).
- **DEC-8** Proposing a visual and asking on it is one elicitation method of the skill: the person
  corrects a picture instead of answering in the abstract. No rendering tool or script. Because: the
  owner's added seed; a Markdown table or text diagram shows in every CLI.
- **DEC-9** Open questions are for discovery, the decision format for decisions: an agent asks open
  questions while it cannot yet name options, then switches. Because: the owner's added seed; the two
  must not contradict.
- **DEC-10** A confirmation is the agent's understanding as numbered claims, the person marking only
  what is wrong; a claim the agent is unsure of shows its strongest other reading, for the person to
  pick. Writing still needs an explicit yes. Because: the owner chose it (C2).
- **DEC-11** Every byte added to a skill is offset by a cut in the same skill; `epic-planning` ends
  net-negative; no `over_budget` entry is added. Because: `epic-planning` is at its 24 KB budget.

## Rabbit-holes

- Trigger collision with `executive-communication`, `technical-writing`, `explanatory-writing`:
  probes prove the routing (PLAN).
- Audience matching can sprawl into persona profiles: one line per role.
- A preloaded skill is paid in every lead session; the trade is set in the PLAN's Risks.
- `shape-kinds` and the unmerged `coding-contracts` initiative also edit `epic-planning`: PLAN Risks.

## No-gos

- No bundle re-cut; no new agent; no rendering tool, script or hook.
- No change to the round cap, the elicitation questions, the decision card's fields, the interview
  groups or diagram craft; only copies of the conversation format are cut.
- No persona profiles; no edit to agents outside DEC-5; no `over_budget` exemption.

---

## What Changes

- New skill `skills/live-conversation/` in `meaningfy-core`, with probes, ownership entry and baseline.
- `epic-delivery`: *Questions to the developer* keeps when to ask; the format moves out.
- `epic-planning` steps 2 and 8, `references/seed-intake.md`: cite the new skill.
- `project-setup` `references/interview.md`: cites the new skill for the echo back.
- `agents/epic-planner.md`, `agents/system-architect.md`, `agents/conceptual-modeller.md` and their
  `tests/features/agents/*.feature`: preload the new skill; their format lines go.

## Capabilities

### New Capabilities
- `live-conversation`: how a lead agent reports, asks and confirms with a person in a session.

### Modified Capabilities
- `epic-delivery`: the question format is owned by `live-conversation`.
- `epic-shape`: the closing round uses the question format of `live-conversation`.

## Impact

- The files of *What Changes*; the generated files of `make bundles` and `make skill-inventory`.
- Every file by task: `tasks.md`.
