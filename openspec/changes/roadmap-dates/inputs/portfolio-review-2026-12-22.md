# Portfolio review, 2026-12-22: roadmap-dates

Secondary, never groomed or deleted. Facts report of the review: run of 2026-12-22, flags PF-2 and PF-4.

## Decision

The owner, 2026-12-22: "look at all existent epics, and using subagents start re-shaping and
re-planning get them ready for implementation"; for the deferred EPICs: "All three: refresh and
re-gate roadmap-dates, mutation-on-changed-code and the remaining stages of commercial-portfolio".
The EPIC stays deferred (owner, 2026-12-17) until the owner lifts it. Nothing is merged or absorbed.

## What was already built

Nothing. `3e99285c` and `43696367` (PF-2) only pinned this EPIC's order and appetite in
`tests/test_roadmap.py`. The tool, the schema and the page have no `target`, title, derived branch,
stage log or dated bar.

## Changes

| What | Why | Fact it rests on |
|---|---|---|
| DEC-1, D-8, task 1.7 and the `epic-delivery` delta: the stage line goes in the commit of the stage's last task, not with the hand-over note (assumed) | The planned commit would make every `local-gates` merge fail | `merge-ready.sh` accepts only the note and the two roadmap pages after the gate commit |
| DEC-3, D-1, D-4: the rate reads every archive folder, not the yaml's entries (assumed) | The sample would shrink as entries leave | `openspec/roadmap.yaml`: an archived EPIC leaves the file; 6 of its entries have both dates, 47 folders do |
| D-4, RISK-6: an EPIC without a readable appetite is left out of the rate (assumed) | Its 1 unit is a display default, not a size | `appetite` reads bold text only; 15 of the 47 have no readable size |
| RISK-2, OT-3: the forecast is flat | The owner should know before lifting the deferral | 30 days over 140 units (32 folders): 1 day up to LARGE, 2 for VERY LARGE, 3 for HUGE |
| DEC-3: the start is the later of the two dates | The EPIC and its PLAN disagreed | D-4 of the gated PLAN |
| D-3: bars defined with no gate date, for a target with no dated line, and for a target before the start | The PLAN left these undefined | `architecture-records` is built and its last gate run is a fail with no accepted gap read |
| D-6, task 1.1: `load` keeps dates as text | An unquoted `target` would fail the schema, `2027-02-30` would crash | PyYAML returns a `date`, and raises `ValueError`, which `load` does not catch |
| D-7, task 1.2: the missing-title check sits in `_source_errors`; `_log` reads the title too | `validate` sees no folder; `_log` would raise `KeyError` | `tools/roadmap/derive.py` |
| D-7, task 1.2: deferral reasons move from `summary` to `notes` | The title replaces the summary on the page | The `roadmap-dates` and `mutation-on-changed-code` entries |
| D-9: rewritten tests named with a decision id | The guard fails an unlifted weakened test | `test-integrity-guard` (`integrity-guard`, archived 2026-12-20) |
| Tasks: 12 become 13. The two regenerate-only tasks go; typed `branch` removal and its schema rejection split; schedule, forecast, chart and wiring split | Each task leaves `make test` green and changes at most three files | `test_real_repo_generation_is_noop`; the Gantt half of a test in `tests/test_roadmap_page.py` |
| Task 2.6: names the section, not a line; no `make skill-inventory` | The line moved; no description changes | `skills/spec-stewardship/SKILL.md`; `AGENTS.md`, *Maintain* |
| `## Invariants` gains *Kind* and *Home*; `## Records touched`, the anti-pattern table and the task form are added | The gate checks them | `contracts-in-code` (archived 2026-12-21); the `meaningfy` templates |
| Success measure and Demo added (assumed, from the outline) | The readiness check requires both | `epic-shape` spec (`shape-kinds`, archived 2026-12-20) |
| The clause on `skills/spec-stewardship/assets/roadmap.schema.yaml` and the note on sharing files with `roadmap-lead` are removed | Both are past | No such file; `roadmap-lead` archived 2026-12-17 |
| `roadmap` delta names `repository`, `groups` and `issues` | It says no other key is allowed | `openspec/schemas/roadmap-schema.yaml` |

Of the archived changes checked, `conformance-and-drift`, `integrity-guard`, `roadmap-lead` and
`epic-portfolio-review` also name files this PLAN edits. The anchors it uses (step 2 of
`stage-loop.md`, *The roadmap* in `spec-stewardship`) were read as they stand today. The open
`mutation-on-changed-code` names one of these files too: the second to land rebases.

## After gate run 3 (same day)

The table above is of the first revision. The second (`evidence/decisions-log.md`, A1 to A8) replaces three
of its rows: a size is read without bold (task 2.3), so the rate is 40 days over 197 units in 49 folders and
RISK-6 is gone; 13 tasks become 14; of the anti-pattern rows one new one is left.

Later the same day the owner dropped the forecast (`evidence/decisions-log.md`, OT-3): the rows on DEC-3,
D-4, RISK-2 and RISK-6 no longer apply, and 14 tasks become 12.

## Left open

`openspec/roadmap.yaml` says this EPIC absorbs `roadmap-projection` (2026-12-17). No file of this
change shapes it, so it is not in scope (assumed); the owner decides where it goes.
