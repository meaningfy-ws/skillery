# Hand-over: epic-portfolio-review, after stage 2

## Done
Stage 2 (tasks 2.1 to 2.15, ticked) on `feature/epic-portfolio-review`: the skill `epic-portfolio-review`
(SKILL.md, bundle, probes, use case, catalogue rows) and the facts script `portfolio_facts.py` with its
layered package `scripts/portfolio/` (models, ports, spine, git and roadmap adapters, services for PF-1
to PF-8, render, `Unavailable` to skip), and the pinned flags on the fixture in
`tests/test_portfolio_facts.py`. The lead built every task itself, no helper workers (D-16). Full gates
(`make validate`, `make validate-spine`, `openspec validate --strict`) passed once on the head commit.
No model ran.

## Decided since the PLAN
D-16 to D-25 (evidence/decisions-log.md, Delivery decisions): no helper workers (D-16); 2.1 touched
extra files the lint demanded (D-17); header returns lines, `mod_names` and two models added (D-18);
fixture hashes differ from the source hashes (D-19); PF-4 gives 40, not the prototype's 41 (D-20);
2.11 wires the roadmap adapter (D-21); lettered task ids keep their letter, six PF-3 extras (D-22);
PF-7 skips a name announced as new on any line (D-23); tester and reviewer critical=0, five findings
under the floor (D-24); the tests lay `skillery_roadmap` out themselves, as CI installs no wheel (D-25).
The three PLAN files still sit 33 bytes under the LARGE budget: stage 3 adds no text to them (D-15).

## Open
none

## Next
Stage 3, task 3.1. Read first: `tasks.md` stage 3, `design.md` decisions on the assets and the agent, and the overlap kinds of `inputs/session-2026-12-16.md`.

## Prompt
On feature/epic-portfolio-review: start on opus (guardrails §5). Act as the team-lead of stage 3 of
openspec/changes/epic-portfolio-review: read handover.md and tasks.md, load epic-delivery, and follow
its stage loop from task 3.1. No model runs. Each task: test first, at most three files, one behaviour;
`make validate` and `openspec validate epic-portfolio-review --strict` stay green after every task.
Short names are in the first paragraph of tasks.md.
