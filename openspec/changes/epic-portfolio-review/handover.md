# Hand-over: epic-portfolio-review, after stage 1

## Done
Stage 1 (tasks 1.1 to 1.3, ticked) on `feature/epic-portfolio-review`: the fixture `history.json` and
`replay.py`, the scenario score and `expected.md`, `scenario.yaml` and `limits.yaml`, the tests
`tests/test_portfolio_facts.py` and the new cases of `tests/test_scenario_scores.py`. No PR was opened
and nothing was merged in this session (owner's instruction): the owner or the next session opens the
PR and merges it. No model ran.

## Decided since the PLAN
D-12, D-13, D-14 (evidence/decisions-log.md, Delivery decisions): the three PLAN files were cut by
4.2 KB to meet the LARGE budget and sit 33 bytes under it.

## Open
- Stage 1 is not merged: open its PR before stage 2 starts (`merge-on: local-gates`).
- `tasks.md` + `design.md` + `proposal.md` hold no more room (32,735 of 32,768 bytes): stage 2 and 3
  must not grow them; cut or raise the budget first.
- Owner items stay in `tasks.md` *Open todos* (OQ-1 to OQ-4).

## Next
Stage 2, task 2.1. Read first: `tasks.md` stage 2, `design.md` decisions on the skill, the layers (rule P-0013) and the report.

## Prompt
On feature/epic-portfolio-review: start on opus (guardrails §5). Act as the team-lead of stage 2 of
openspec/changes/epic-portfolio-review: read handover.md and tasks.md, load epic-delivery, and follow
its stage loop from task 2.1. No model runs. Each task: test first, at most three files, one behaviour;
`make validate` and `openspec validate epic-portfolio-review --strict` stay green after every task.
Short names are in the first paragraph of tasks.md.
