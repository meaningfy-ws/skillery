# Decisions log: test-setup-lanes

## Shaping and planning

2026-12-19 · EPIC · shaped from the seed's WP 5 and WP 7 by a planner subagent, no question round possible · the owner answers the open round in the planner's report
2026-12-19 · DEC-3 · the profile default moves into the conftest, `make test` alone passes a flag · the seed's flags left the narrow check on Hypothesis's random default
2026-12-19 · DEC-7 · the profile prose moves from `testing-setup.md` to the conftest template · `project-setup` has 72 bytes of prose budget left
2026-12-19 · PLAN · derived inline (SMALL), attacked inline, gated inline · `evidence/clarity-gate.md`
2026-12-19 · DEC-7, DEC-8, RISK-6 · revised to the owner's round 2 decisions 10, 12, 13, 15, 16: no exemption, net bytes `project-setup` -16 and `cosmic-python` -1, CHK-5 not edited, answers adopted by the lead · `inputs/qa.md`, `design.md` D-4, D-5

## Delivery decisions

2026-12-20 · D-1 · the pin step of `modernizing-existing-projects.md` says each golden file "becomes a scenario test or is deleted with a decision id" (+15 bytes, inside the 16 of room; "the close" became "close") · the stage check found `design.md` D-4 omits "with a decision id", which the spec scenario requires; the spec wins, the fix is the phrase
