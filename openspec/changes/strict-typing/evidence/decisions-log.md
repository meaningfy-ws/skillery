# Decisions log: strict-typing

## Shaping and planning

- 2026-12-19 · DEC-1 to DEC-10 · shaped by a planner subagent from the seed and the owner's brief decisions · the owner could not be asked; Q1 to Q4 go back as one question round
- 2026-12-19 · DEC-3 · pyright set to `off`, not removed or `strict` as the seed offered · the seed did not know Serena reads the table and the implementer calls it after each edit
- 2026-12-19 · DEC-4 · the type check enters the narrow check through the `AGENTS.md.tmpl` row only · the gate ladder is `test-strategy`'s (core), unchanged by brief decision 2
- 2026-12-19 · DEC-3, DEC-4, DEC-6, DEC-7, D-8 · round 2 (brief decisions 10 to 16): Q1, Q2 (a), Q5, Q6 adopted by the lead for the owner; RISK-6, RISK-8 accepted; ratchet and template notes moved to assets; `config-files.md` *Hooks* line deleted; D4 edit dropped; ratchet clause in *2. Plan* step 6, after `test-setup-lanes`' step 1; no paid scenario run · `project-setup` prose net -7 bytes (+26, +61, -94)
- 2026-12-19 · PLAN · cut to the SMALL budget of 14,336 bytes (from 28,748) · `change_budget` lint

## Delivery decisions

- 2026-12-20 · D-4 · Q3 answered by the owner: the ty spike (task 1.2) runs on skillery and `rdf-persistence` (meaningfy-ws), temporary copies, no commit in either · unblocks task 1.2, open since 2026-12-20 00:16
- 2026-12-20 · D-5 · stage 1 reviewed by the checker only (small stage: 145 added lines outside tests/ and docs/, at most 150; not the last build stage; no recorded risk; no security surface) · ty spike result: mypy 5/5 seeded defects, ty 4/5 with a false positive on each repo, so stage 2 pins mypy as the checker
