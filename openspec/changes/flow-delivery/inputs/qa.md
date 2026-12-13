# Q&A record: flow-delivery shaping (2026-12-13)

Secondary input, never groomed. One round; the owner answered "resolve conflicts; as recommended".
The seed's six accepted recommendations (`seed.md`) were not asked again.

## Conflicts raised before the round

- Seed item 2 (one session per EPIC) contradicts `guardrails` §6 ("between stages, a fresh session,
  not a compaction"), the spec requirements *A stage ends with a hand-over note and a fresh session*
  (`epic-delivery`) and *A stage boundary is a fresh session* (`subagent-dispatch`), and
  `rule-learner` L-10. Resolved by Q2: the EPIC changes all of them. → DEC-3
- `guardrails/assets/session-thresholds.json` names `pr-merged` a task boundary, so the navigator
  offers a fresh session at every stage merge. Resolved by Q8. → DEC-9

## Q1: Appetite
- Asked because: the size sets the round cap and who runs the attack and gate (P-0006).
- Answer: MEDIUM; skill text, spec deltas and features, no code, agent or skill; planning inline.
- → DEC-1

## Q2: How one session carries an EPIC across stages
- Asked because: seed item 2 against session hygiene.
- Answer: after each merge the session compacts with the hand-over note as the focus line and goes
  on to the next stage. The note stays the PR's last commit, as the resume point when the session
  dies or idles past `idle_reset_minutes`.
- → DEC-3

## Q3: The default authority in `epic-delivery`
- Asked because: the skill commits only on consent unless a grant is given; P-0010 says the reverse.
- Answer: flip it. Building asks nothing; the lead commits, pushes, opens and merges as the merge
  policy allows (`merge-on: ci` stays the default). Questions remain only for a scope change or a
  breaking change to a public interface. A developer can withdraw it for one EPIC.
- → DEC-4

## Q4: Open EPICs and the dependency rule
- Asked because: other open EPICs may still name another EPIC's stage.
- Answer: no sweep. The rule applies from the next shaping. A proposal names `Starts after:` an
  archived EPIC or `none`; no task names another EPIC's stage; shared files: the second to land
  rebases.
- → DEC-2

## Q5: What the decisions batched at the end of planning cover
- Asked because: "batched" had no defined content.
- Answer: one closing round of planning: gate gaps, scenario sign-off, each risk to accept, the
  merge policy if the repository names none, external-library choices already known. After it, a
  choice in building takes the PLAN's recommendation as a `D-n` with its undo.
- → DEC-5

## Q6: How a planner detects an oversized task
- Asked because: minutes cannot be measured at planning time.
- Answer: split a task that changes more than 3 files, carries more than one behaviour, or has a
  HIGH or CRITICAL impact; the lead splits one whose stage-start impact is HIGH, as a `D-n`. One
  task per brief. Numbers in `session-thresholds.json` (3 files; 10 min and 60 tool calls as the
  target, noted in the hand-over note when exceeded). No stop mid-run.
- → DEC-6

## Q7: Where the assessment session lives
- Asked because: the coordinator has no home in the skills.
- Answer: the *Validation review (provisional)* row of the Sessions table becomes the **Assessment
  session**: occasional, started by the owner; roadmap and order, clean-up, retrospective,
  validation review; writes seeds; never routes work, relays prompts or starts an EPIC session.
- → DEC-7

## Q8: The navigator's `pr-merged` boundary
- Asked because: it contradicts Q2 and the navigator is `workflow-engine`'s.
- Answer: leave `task_boundary` unchanged while `workflow-engine` is open; the skill text governs;
  a follow-up seed fixes it after that EPIC is archived.
- → DEC-9

## Q9: What the EPIC must prove
- Asked because: test-scenario interview.
- Answer: five scenarios with near-misses (`.feature`), plus the next EPIC delivered under the new
  text, measured against the retro.
- → DEC-8

## Q10: Risks
- Asked because: risk question (R-0002).
- Answer: as recommended: R1 long session cost (mitigate: compaction, measured); R2 a wrong
  decision seen only after the merge (accept: `D-n` with undo); R3 rebase conflicts with sibling
  EPICs (accept: second rebases); R4 other repositories now merge without asking (mitigate:
  `merge-on: ci` default, CHANGELOG).
- → RISK-1 to RISK-4
