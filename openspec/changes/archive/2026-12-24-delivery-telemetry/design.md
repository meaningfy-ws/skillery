> Derives from: `delivery-telemetry` (`proposal.md`)

## Records touched

`openspec/specs/session-retrospective/spec.md#requirement-phase-and-stage-come-from-the-latest-mark`.

## Context

In `skills/session-retrospective/scripts/epic_report.py`, `aggregate` files every event under an epic, a phase and a stage, and sums only Bash and question seconds per (repo, epic). The digest's events carry `dur_s` (and `idle_s` on a prompt).

## Goals / Non-Goals

**Goals:** `time.tsv`. **Non-Goals:** any change to the digest or to the existing tables.

## Decisions

### D-1 Sum inside `aggregate`
Each event adds its seconds to `x["time"][(who, stage)][part]`, a new key of the per-epic dict. `who` is the phase, plus `/<role>` (`agent_role`, else `other`) for every event of a subagent. Because: `aggregate` holds the attribution. So: its return value and the `phases.tsv` lines stay unchanged.

### D-2 Parts
| Event kind | Part | Seconds |
|---|---|---|
| `llm` | `model` | `dur_s` |
| `bash`, `tool`, `file`, `skill` | `tool` | `dur_s` |
| `ask` | `ask` | `dur_s` |
| `prompt` | `idle` | `idle_s` |
| any other, `dispatch` included | none | the subagent's own events carry it |

A missing or negative value adds 0.

### D-3 `write_time(D, rows)`
Called from `main` after `write_tables`; written with `fresh`. It sums over repos and strips `^\d{4}-\d{2}-\d{2}-` from the epic. Columns: `epic, phase, stage, model_h, tool_h, ask_h, idle_h`, hours to 2 decimals; one row per key with any second; sorted as text by epic, stage, phase.

### D-4 Impact
GitNexus rates `aggregate` CRITICAL by process count, on an index 400 commits behind; its callers are `main` and `cli` only. So: one builder, no signature change, and the file's existing tests pass unedited.

## Algorithm / approach

Example: lead marked `change=x phase=deliver stage=2` has an `llm` of 1800 s and a `bash` of 3600 s; its `implementer` has an `llm` of 5400 s, filed in another repo under `2026-12-24-x`. Rows: `x deliver 2 0.50 1.00 0.00 0.00` and `x deliver/build 2 1.50 0.00 0.00 0.00`. A rerun rewrites the file: safe to retry.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Count `dispatch` seconds | Leave them out | the subagent's calls would count twice |
| Key the table by repo | Key by epic | a removed worktree gives a wrong repo name |

Two rows: the change is one table.

## Invariants

None: `time.tsv` is derived afresh on every run and nothing else writes it.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An event has no `dur_s`, or a negative one | value test in D-2 | adds 0, no warning |
| A digest file is missing | `load_inputs` | exit 2 as today, no `time.tsv` |

## Risks / Trade-offs

- RISK-1 Overlapping calls sum above elapsed time, and a permission prompt's wait counts as its tool's time: likely, low; accepted, the SKILL line says so.
- RISK-2 Unmarked sessions give `guessed:` phases and stage `-`: likely, medium; accepted (no-go).
- RISK-3 `idle_h` holds nights: certain, low; accepted, the column is named idle.
- RISK-4 Two repositories with the same change id merge: unlikely, medium; accepted.

## Open Questions

None.
