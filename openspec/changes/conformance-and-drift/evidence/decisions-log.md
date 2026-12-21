# Decisions log: `conformance-and-drift`

## Shaping and planning

2026-12-19 · EPIC · shaped from the seed's WP 11 (script part) and WP 12 by a planner subagent · owner decisions 1, 7, 8 applied; DEC-8 to DEC-10 proposed
2026-12-19 · EPIC · re-shaped to round 2: the gap rubric moves from `project-setup` to `assurance-profile` as data, DEC-11; questions 1 to 6 adopted, DEC-8 to DEC-10 · owner decisions 10, 11, 13, 15
2026-12-19 · PLAN · derived against `assurance-profile` D-10 (registry, profile, archetype); gated inline, run 2 at 9.1 · owner decision 14
2026-12-21 · DEC-14 · re-shaped: the check half of issue #686 is absorbed (the OpenSpec check pin has one value in the toolkit, is in the manifest and is compared by `check-setup`); PLAN revised in D-3, D-4, INV-6, one error-matrix row, RISK-7, task 2.7 and two spec deltas; re-gated inline, run 3 at 9.0; no edit to `scaffold.sh` or `Makefile.tmpl` for the pin; the install docs, the upgrade notes and `setup-claude.md` step 6 stay in #686 · owner, 2026-12-21: "start planning the open issues into epics, group them into minimal number of epics or merge into already existent ones as they are related. do the shaping and (re)planning in subagents"; the owner approved "#686 into `conformance-and-drift`"

## Delivery decisions

2026-12-21 · D-1 · stage 1 review: no blocker, 2 should-fix (unguarded read of a limits target, unvalidated tier and override levels) fixed test-first in 43e08498, 4 nits rejected under the floor · lead recommendation
2026-12-21 · D-2 · `openspec validate conformance-and-drift --strict` fails on the spec deltas (three long-requirement warnings, one requirement without a Scenario); not part of the merge gate and no stage 1 task edits them; carried to the close, where the lead has the spec deltas fixed before the archive · lead recommendation
