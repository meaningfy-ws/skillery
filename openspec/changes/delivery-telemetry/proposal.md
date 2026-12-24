# EPIC: time and outcome per EPIC and stage

**Parents:** `skillery-performance-improvement`, `session-retrospective` (spec)
**Starts after:** none

**Draft:** round 1 of `inputs/qa.md` is unanswered; DEC-1, DEC-6 and two no-gos rest on its recommendations.

## Why

The owner wants to shorten EPIC and project time by improving workflows, skills and tools. Today
nobody can say where a delivered EPIC's time went per stage and role, or how each stage ended: the
local report splits one EPIC over 9 rows and has no model time, and 60% of recent turns on the
Langfuse server carry no usable branch (`inputs/qa.md`, *Baseline*).

## Appetite

MEDIUM

## Kind

general: a change to the method's scripts and skills.

## Solution outline

One command reports an EPIC from the shared Langfuse server and the records git already holds:

- per stage and role: model time, tool time by tool, time waiting for a person, other idle time, cost;
- per stage and for the EPIC: its outcome (gate, review verdicts, checks, merge, acceptance);
- what it could not attribute, as its own line;
- for a repository and a date window, one summary line per EPIC.

## Success measure

For the first EPIC delivered after this one, the report answers the baseline question, with at least
90% (assumed) of the EPIC's model and tool time under a stage and a role. Inputs: the server's traces
and the change folder. Baseline: today it cannot be answered. Not allowed to reach it: labels typed
by hand after the run, or leaving unattributed time out of the totals.

## Demo

The owner runs the command for one delivered EPIC, reads the per-stage table and outcomes, and names
the stage or tool that cost the most time.

## Key decisions

- **DEC-1** EPIC, stage and role are worked out when reporting, from the branch, the `mark:` lines and the worker briefs; where those are silent, the method's text gains the missing line. Because: tags are fixed at session start and one settings file's tags replace another's. So: no new hook, no repository-level tag, and Langfuse shows the labels only as the report writes them back.
- **DEC-2** The shared Langfuse server is the source for time. Because: the seeds cover several machines and team members, and local transcripts are one machine's. So: count tool calls by `tool_id` (the server repeats some long turns and drops some events) and print the coverage.
- **DEC-3** Outcomes are read from existing records and written to the server as scores. Because: seed 6 accepts outcome scores, and git already holds the facts. So: nobody types an outcome.
- **DEC-4** Time is four parts: model, tools, waiting for a person, other idle; parallel spans count once in elapsed time. Because: seed 2 asks for each. So: the report states summed work time and elapsed time separately.
- **DEC-5** `session-retrospective` owns the report and builds on `epic_report.py`'s rules for marks and result lines. Because: it already owns the review of where time and money went. So: no new skill; `epic-delivery` changes only what a mark or brief must say.
- **DEC-6** Scores and labels hold ids, role names, numbers and verdicts, never text or a person's name. Because: privacy. So: the report has no per-person breakdown.

## Rabbit-holes

- Joining a worker's trace to its lead's through the plugin's parent-trace variables: untested; do not depend on it.
- A wait for a coordinator or a permission prompt has no span of its own; it stays in "other idle" unless the records show it.
- `head-to-tail-flow` and the Langfuse docs change may edit the same files; the later one rebases.

## No-gos

- No install script, session-start check or tag standard for machines and bots (round 1, Q1).
- No dashboard, no new telemetry backend, no change to the plugin's hook.
- No labelling of traces from before the delivery beyond what the same command can derive.
- No per-person figures.
- No automatic advice or optimisation: the owner reads the numbers and decides.

---

## What Changes

- `skills/session-retrospective`: the EPIC time and outcome report.
- `skills/epic-delivery` (and `epic-planning`, if its marks fall short): what a mark or brief names.
- `docs/.../environment/langfuse-setup.adoc`, at its new homes: what a trace and a score carry.

## Capabilities

### New Capabilities

### Modified Capabilities

- `session-retrospective`: a per-EPIC time and outcome report from the shared trace server.
- `epic-delivery`: the lines that let a session be attributed to a stage and a role.

## Impact

- `skills/session-retrospective/scripts/`, `tools/langfuse_route.py` (its client may be reused), `CHANGELOG.md`.
