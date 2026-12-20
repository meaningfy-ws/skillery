# Decisions log: `assurance-profile`

## Shaping and planning

2026-12-19 · EPIC · shaped from the seed's WP 10 by a planner subagent · owner decisions 1, 3 and 9 applied; other DECs proposed
2026-12-19 · D-10 · the lead's six interface points from EPICs 4, 6, 8 and 9 folded into the PLAN · they build on this EPIC's registry and profile
2026-12-19 · D-11 · task 3.3 exceeds the three-file limit · the scenario loader needs the whole folder
2026-12-19 · DEC-2, DEC-3, DEC-7, DEC-8, DEC-12 · adopted as recommended · round 2, decision 15
2026-12-19 · DEC-13 · now "deletes at least as many bytes as it adds", 198 ≥ 187 · round 2, decision 10
2026-12-19 · DEC-14 · baseline run is task 3.3, shown to the owner before starting · round 2, decision 13
2026-12-19 · DEC-15 · questions to `assets/questions.tsv`; rubric named as a later arrival · round 2, decisions 10 and 11
2026-12-19 · DEC-11, INV-2, D-1 · widened: an install line in `scaffold.sh` when a check ships a script; lists and order derived from the registry · lead's cross-check
cross-check 2026-12-19: 5 clashes; fixed in assurance-profile, rules-to-checks
2026-12-19 · PLAN · compacted from 40,178 to 22,409 bytes, ids renumbered · `change_budget` C4 for MEDIUM is 22,528

## Delivery decisions

2026-12-20 · D-12 · stage 1 review findings rejected, no fix pass · correctness and design lenses found 0 Critical and 3 Minor, all under the floor: (a) SKILL.md refers to the stage 2 quality-profile template and flag; (b) the roadmap row says stage 2 of 3 while this is stage 1; (c) the Makefile-target regex in tests/test_assurance_profile.py is loose; no follow-up issue line exists, so they are listed here · checker verdict pass, unmet=0; merge policy local-gates, CI advisory
2026-12-20 · D-13 · stage 2 review findings rejected, no fix pass · reviewer found 0 Critical and 3 other, all under the floor: (a) scaffold.sh ~l.577 kept-Makefile warning also runs for --minimal; (b) Script-tier AGENTS.md keeps the cosmic-python routing line, which D-7 allows; (c) Script test-unit/test-fast lanes with no tests/unit not exercised; (d) Script Done-steps footer still mentions openspec and make check-all (builder); no follow-up issue line exists, so they are listed here · merge policy local-gates, CI advisory

2026-12-20 · D-14 · Stage 3 review: floor applied · correctness and design epic-end runs critical=0; the minor findings (wrapped long lines in project-setup SKILL.md, wording of the Pillars row, test_refusals name, expected.md note) are rejected under the floor; checker unmet=0; task 3.3 paid baseline deferred to the owner's approval, an Open todo in tasks.md, not a blocker

2026-12-20 · D-15 · criterion 3.3 failed once, then passed; no fix made · run 391616e7d42f (A-1) scored 0.5 (0.09 USD): one of the two `score` checks (tier = script; no `openspec/`) failed, but the run kept no work folder or transcript (`kept: null`), so which check and why is not established. Re-run d1123e4f61ef (A-2, 0.14 USD, kept) scored 1.0: the lead read `interview.md`, ran `scaffold.sh --assurance script`, the profile says script, no `openspec/`. The scenario's expectation and `score` are correct (a Script skeleton has no spine) and the skill text routes to `--assurance`; with no evidence of a defect, a change would be a guess, so none was made. Result: 1 pass in 2 runs, a pass rate of 0.5 for one scenario; A-2 allows no further run (the runner estimates 1.00 USD a run against the 1.00 ceiling) · owner instruction "run it, then accept if it passes", A-2 relayed by the coordinator
