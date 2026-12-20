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
