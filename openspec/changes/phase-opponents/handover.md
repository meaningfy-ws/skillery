# Hand-over: phase-opponents, after stage 1

## Done
Stage 1 (tasks 1.1 to 1.7), PR #655: four `@manual` scenarios and six fixtures; §7 of
`skills/guardrails/references/adversarial-reader.md` and the agent's description and input; two
reader scenarios and two probes; `tests/test_phase_opponents.py` (`FILLED = ()`). Full gates
(`make validate`, `make validate-spine`) green on 10c7d977; review skipped (small stage, about 22
added lines); verifier pass, 0 findings. Roadmap pages regenerated. Merge: `merge-on: local-gates`.

## Decided since the PLAN
D-11 (the §3 brief keeps its Review-profile criteria wording and adds the phase-read variant) and
D-12 (`make worktree-setup` for the venv), in `evidence/decisions-log.md`.

## Open
None.

## Next
Stage 2, task 2.1: fill the five workflows and add each D-3 line, then docs and the acceptance run
(2.6, 2.7). Read first: `tasks.md` §2, `design.md` D-1 to D-3, D-10, RISK-1. Run `make worktree-setup`
in a fresh worktree.

## Prompt
Start on sonnet (guardrails §5). Act as the team lead. Deliver stage 2 of
openspec/changes/phase-opponents from handover.md; it is the last stage, so accept, docs and archive
follow in the same session.
