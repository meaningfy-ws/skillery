# The owner's split decision, 2026-12-25

> Secondary input, never groomed. As the coordinator relayed it to the planner, after the blind
> review of the four own-code EPICs (`/var/tmp/own-code-epics-review.md`, sections 3, 5, 6 and 7).

`own-code-repository-tools` held three outcomes that share no file, and is split with all three
outcomes kept:

- `own-code-repository-tools` keeps the cleaning of `tools/` and builds the type check for `tools/`
  only;
- `own-code-tests`: the 135 existing test files leave the Ruff list (stages 7 and 8 of the old PLAN);
- `own-code-scenario-count`: the feature scenarios are counted and sorted into code scenarios and
  agent scenarios, then the BDD decision goes to the owner (stage 9 of the old PLAN; decision DEC-7
  of `own-code-gate`).

The old PLAN and proposal are at commit `076e2187` (branch `feature/own-code-repository-tools`),
folder `openspec/changes/own-code-repository-tools/`. Its owner rounds (`inputs/round1.md`,
`inputs/closing-round.md`) are answered for that material and are not asked again.

From the review, section 3: "Stage 9 can be a change of its own. It edits evidence only and can run
today." Section 6: "tools S9 and anything: yes [same time]; [shared files] none."
