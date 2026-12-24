# EPIC: time and outcome per EPIC and stage

**Parents:** `session-retrospective` (spec)
**Starts after:** none

**Assumed:** the owner has not answered round 1 of `inputs/qa.md`; DEC-1, DEC-4 and the no-gos take its recommendations.

## Why

The owner wants to shorten EPIC time by improving workflows, skills and tools. Today nobody can say
where a delivered EPIC's time went per stage and role, or how each stage ended (`inputs/qa.md`,
*Baseline*).

## Appetite

MEDIUM

## Kind

general: a change to the method's scripts and skills.

## Solution outline

One command reports one EPIC, from the shared Langfuse server and the records git already holds:

- per stage and role: model time, tool time by tool, time waiting for a person, other idle time;
- per stage: its outcome (review verdicts, checks, merge) and, for the EPIC, gate and acceptance;
- the time it could not attribute, as its own line.

Run over a date window, it prints one such summary line per EPIC of the repository.

## Success measure

For the first EPIC delivered after this one, the report answers the baseline question with at least
90% (assumed) of the EPIC's model and tool time under a stage and a role. Inputs: the server's traces
and the change folder. Baseline: unanswerable today. Not allowed: labels typed by hand after the
run, or leaving unattributed time out of the totals.

## Demo

The owner runs the command for one delivered EPIC and names the stage or tool that cost the most time.

## Key decisions

- **DEC-1** EPIC, stage, role and outcome are worked out when reporting, from the branch, the `mark:` lines, the worker briefs and git's records; nothing is written to Langfuse. Because: tags are fixed at session start, and the report alone answers the question. So: no new hook, tag or score; where a session names no stage or role, `epic-delivery` gains the missing line.
- **DEC-2** The shared Langfuse server is the source for time. Because: the work runs on several machines and bots. So: count tool calls by `tool_id`, and count parallel spans once in elapsed time.
- **DEC-3** `session-retrospective` owns the report and reuses `epic_report.py`'s rules for marks and result lines. Because: it already owns this review. So: no new skill.
- **DEC-4** The report holds ids, role names, numbers and verdicts only, and no figure per person. Because: privacy. So: no prompt text and no user id in its output.

## Rabbit-holes

- Joining a worker's trace to its lead's through the plugin's parent-trace variables: untested; do not depend on it.
- A wait for a coordinator or a permission prompt has no span of its own; it stays in "other idle".

## No-gos

- No setup tooling for machines, bots and repositories: install script, session-start check, tag standard (round 1, Q1).
- No tags or scores written to Langfuse, no dashboard, no change to the plugin (round 1, Q2).
- No per-person figures, and no automatic advice: the owner reads the numbers and decides.

---

## What Changes

- `skills/session-retrospective`: the EPIC time and outcome report.
- `skills/epic-delivery`: only if a session cannot be attributed, the line that names stage and role.
- The Langfuse setup page: what the report reads.

## Capabilities

### New Capabilities

### Modified Capabilities

- `session-retrospective`: a per-EPIC time and outcome report from the shared trace server.

## Impact

- `skills/session-retrospective/scripts/`, `CHANGELOG.md`.
