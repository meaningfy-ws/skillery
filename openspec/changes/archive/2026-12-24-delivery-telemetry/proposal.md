# EPIC: time per EPIC, stage and role

**Parents:** `session-retrospective` (spec)
**Starts after:** none

## Why

The owner wants to shorten EPIC time. Today nobody can say where a delivered EPIC's time went per
stage and role: the local report sums only Bash and question time, and splits one EPIC over 9 rows
(`inputs/qa.md#baseline-the-recorded-failure`).

## Appetite

TINY

## Kind

general: a change to one script of the method.

## Solution outline

`epic_report.py` writes one more table, `time.tsv`: per EPIC, phase with role, and stage, the hours
of model time, tool time, waiting on a question, and idle before a prompt.

## Success measure

For `architecture-as-docs`, `time.tsv` holds the EPIC under one id, with a row per stage and role.
Input: this machine's digest. Baseline: 9 rows and no model time. Not allowed: editing the table by hand.

## Demo

The owner opens `time.tsv` and names the stage and role that took the most time in `architecture-as-docs`.

## Key decisions

- **DEC-1** The source is the local digest; nothing is read from or written to Langfuse. Because: the digest already holds every duration, for the bots' sessions too. So: the builder changes `epic_report.py` only.
- **DEC-2** One table with rows for every EPIC of the digest, an EPIC being one id whatever its folder or archive date. Because: that removes the 9-row split and gives project time for free. So: the existing tables stay as they are.
- **DEC-3** Outcomes are not joined. Because: review rounds are in `rounds.tsv`, the gate and acceptance in the change folder. So: no outcome column.

## Rabbit-holes

- Calls that overlap are summed, so hours can exceed elapsed time.

## No-gos

- No setup tooling for machines, bots and repositories; no tags or scores in Langfuse; no figure per person.
- No sessions of other machines, no time between sessions, no better guess for a session without a mark.

---

## What Changes

- `skills/session-retrospective/scripts/epic_report.py`: the `time.tsv` table.
- `skills/session-retrospective/SKILL.md`, `CHANGELOG.md`: one line each.

## Capabilities

### New Capabilities

### Modified Capabilities

- `session-retrospective`: the report writes a time table.

## Impact

- `tests/test_session_retrospective.py`.
