# Clarity gate: model-behaviour

Run inline by the planner (SMALL; the planner ran as a subagent and could not dispatch
`plan-attacker` or `gate-runner`). Change budget: SMALL 14,336 bytes; proposal, design and tasks
total 14,331.

- run 1, 2026-12-19, 8.78/10, fail
  Actionability 9, Specificity 8.5, Consistency 9, Structure 9, Disambiguation 8.5, Reference 8.5.
  Gaps: (1) item 10: INV-1's update paths missed task 1.4 (writes `linkml-engineering/SKILL.md`)
  and INV-2's missed task 1.3 (writes `authoring-mechanics.md`); (2) S-2 check (a) read as a
  demand that the agent pick `Order`, not ask; (3) the CHANGELOG line had no content rule;
  (4) whether task 1.8's tripwire note is printed by `make lint` was unchecked.
- run 2, 2026-12-19, 8.95/10, pass (owner's standing rule: 8.8 or more is good enough)
  Read only the four gaps: (1) both paths added; (2) "names or asks for the root"; (3) "one
  user-language line naming the ladder and the annotations"; (4) checked: the ownership tripwire
  runs in `make lint` (`ADVISORY_CHECKS`, `tools/repo_lint/contract.py`).
  Left open, minor: a baseline subagent that loads an installed skill despite its brief is not
  detected by any check; the stage check's re-judging of the excerpts is the only guard.

Accepted gaps: none needing a `DEC-`.

Scenario sign-off: not asked, by the owner's standing rule for this planning (main session,
2026-12-19). Recorded as a skip.
