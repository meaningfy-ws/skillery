# Deviations: agent-runtime

Where what was delivered differs from the EPIC and PLAN, with the reason. Each one follows a decision
of the owner of 2026-12-13, recorded in `proposal.md` (re-shape log), `tasks.md` (§5) and
`evidence/acceptance.md`.

- **DV-1: tasks 4.5 to 4.10 and the switch to deny moved to the EPIC `role-rules`.** At the re-plan
  (owner: "yes, re-plan AR and DE now"), no stage may wait for another EPIC's stage (`flow-delivery`);
  these tasks waited for `workflow-engine`. The spec deltas they alone implement moved with them
  (task 5.1): in `role-inventory`, the repository file, denied commands for subagents only, and the
  spawn, bypass and kill rules; in `subagent-dispatch`, the `fork-reason:` line. Proofs 5, 6 and 7
  and the `@manual` scenarios of `role-inventory.feature` are `role-rules` task 4.10's.
- **DV-2: proof 2 is not met with superpowers on (task 2.11).** 16 entry skills still show a name
  only with the same other plugins as in 2.2; with superpowers off, as `setup-claude.md` advises,
  every skill shows its description. The owner did not accept it as met and closed 2.11 on the
  record; the further cut of descriptions is a follow-up EPIC. #445 stays open.
- **DV-3: `catalogue-architecture` and `drift-detection` are not modified.** The EPIC listed them for
  the strict rules of stage 4, which went to `role-rules` (DV-1), and the archive guard went with
  stage 1 to `workflow-engine`.
