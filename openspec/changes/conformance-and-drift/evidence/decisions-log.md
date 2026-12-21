# Decisions log: `conformance-and-drift`

## Shaping and planning

2026-12-19 · EPIC · shaped from the seed's WP 11 (script part) and WP 12 by a planner subagent · owner decisions 1, 7, 8 applied; DEC-8 to DEC-10 proposed
2026-12-19 · EPIC · re-shaped to round 2: the gap rubric moves from `project-setup` to `assurance-profile` as data, DEC-11; questions 1 to 6 adopted, DEC-8 to DEC-10 · owner decisions 10, 11, 13, 15
2026-12-19 · PLAN · derived against `assurance-profile` D-10 (registry, profile, archetype); gated inline, run 2 at 9.1 · owner decision 14
2026-12-21 · DEC-14 · re-shaped: the check half of issue #686 is absorbed (the OpenSpec check pin has one value in the toolkit, is in the manifest and is compared by `check-setup`); PLAN revised in D-3, D-4, INV-6, one error-matrix row, RISK-7, task 2.7 and two spec deltas; re-gated inline, run 3 at 9.0; no edit to `scaffold.sh` or `Makefile.tmpl` for the pin; the install docs, the upgrade notes and `setup-claude.md` step 6 stay in #686 · owner, 2026-12-21: "start planning the open issues into epics, group them into minimal number of epics or merge into already existent ones as they are related. do the shaping and (re)planning in subagents"; the owner approved "#686 into `conformance-and-drift`"

## Delivery decisions

2026-12-21 · D-1 · stage 1 review: no blocker, 2 should-fix (unguarded read of a limits target, unvalidated tier and override levels) fixed test-first in 43e08498, 4 nits rejected under the floor · lead recommendation
2026-12-21 · D-2 · `openspec validate conformance-and-drift --strict` fails on the spec deltas (three long-requirement warnings, one requirement without a Scenario); not part of the merge gate and no stage 1 task edits them; carried to the close, where the lead has the spec deltas fixed before the archive · lead recommendation
2026-12-22 · D-3 · stage 2 builder choices beyond the PLAN: `check_setup.py MANIFEST [root] [--fan] [--rubric]`, the Makefile passes `.`; fan and rubric lines print after the findings and never change the exit; `check-setup` is in no CHECKS or ADVISORY list (INV-3); a missing pin prints `<name> missing`, an unparseable one `<name> <v> is not a version`; `bundle_gen.write` calls the manifest only when the scaffold script exists; `quality/README.md` names the manifest (quality_files lint); `openspec-version.txt` unchanged, all four values already 1.4.1 · lead recommendation
2026-12-22 · D-4 · stage 2 review (correctness) and tester: four Critical, one fix pass in 70aefa91: manifest and PACKAGE_NAME paths kept inside the repo; manifest shape validated, unicode and very long digits and deep nesting exit 2; an unreadable listed script is a one-line finding; an empty file list for the profile key in use is a bad manifest. The reviewer's other should-fix and seven nits and the tester's other four are rejected under the floor and listed in issue 814 · lead recommendation
2026-12-22 · D-5 · task 2.2 was written before its tests (not red-first); its tests followed at once and the fix pass added 22 red-first tests over it · lead recommendation
