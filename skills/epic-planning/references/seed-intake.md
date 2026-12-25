# Seed intake & the Q&A record

## Seed sources (read all before asking)

- **Human seed files** — the brief, the rough notes, the "what I want" dump.
- **Architecture & ADRs** — the system context the EPIC must fit (see the `architecture` skill).
- **Sample / test data** — concrete examples that pin down ambiguous requirements.
- **Free notes** — Slack threads, meeting notes, whiteboard photos transcribed.
- **Existing-codebase analysis** (brownfield) — what already exists and constrains the change;
  optionally gathered with GitNexus (`gitnexus_query`, `gitnexus_context`).

List what you read, so the human can correct the input set, then run the fit test of
`living-specification` and write its `fit:` line to `inputs/qa.md`; then elicit.

## Elicitation discipline

- Surface **every** ambiguity, conflict, and unstated assumption — and get a decision on each.
- Confirm what you understood inside the next round, never in a turn of its own (the form and the
  round caps: `SKILL.md`, step 2).
- Make **no silent assumptions** (Human Sovereignty). If something cannot be decided now, park it as
  an Open Question in the PLAN's `design.md`, not a guess.

## Archiving the seeds

Write to `changes/<id>/inputs/`:

- `inputs/seeds/` — the original seed files, verbatim.
- `inputs/qa.md` — the Q&A record, in the format below.

The EPIC **supersedes** the seeds (`SKILL.md`, step 3): when they conflict, the EPIC wins and
records why.

## The Q&A record format

```
## Q: <the question, one concern>
- Asked because: <which ambiguity/assumption it resolves>
- Answer: <the human's decision>
- → DEC-<n> (if it became a key decision in the EPIC)
```
