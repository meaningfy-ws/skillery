# Q&A record: stage-sessions

Secondary, preserved, never groomed. Inputs read before asking: the seed (`seeds/seed.md`);
`openspec/changes/context-economy/` (proposal, evidence); the archived parents `delivery-economy` and
`lead-economy` (proposals); `openspec/specs/merge-policy/spec.md`; `skills/epic-delivery/SKILL.md`;
`skills/guardrails/SKILL.md` §6 and `assets/session-thresholds.json` and `role-inventory.json`;
`skills/epic-delivery/scripts/merge-ready.sh`; the navigator's `lib/hygiene.ts`; the five agent files;
rule P-0009.

## Round 1 (2026-12-14)

## Q: Does a red CI run that ran and failed block the merge under local-gates?
- Asked because: DEC-4 says CI is advisory, but `merge-policy` spec and `merge-ready.sh` (line 36) refuse on a check that ran and failed, with a "secret scanner red" scenario.
- Answer: CI fully advisory. No CI state blocks under local-gates.
- → DEC-4 (the spec scenario and the script's refusal are rewritten; a secret scan must then live in the local gates, checked at planning)

## Q: What does the no-go "test scenarios" exclude?
- Asked because: AGENTS.md requires a Gherkin scenario under `tests/features/` for each behavioural agent change, and this EPIC changes five agents.
- Answer: no new scenario kind; each changed agent keeps its normal Gherkin scenario.
- → No-gos wording

## Q: Appetite, LARGE or VERY LARGE?
- Asked because: the seed says LARGE yet "delivered in stages" and "many artifacts migrate".
- Answer: LARGE.
- → Appetite

## Q: Which facts must stay true (invariants)?
- Asked because: the method needs each stated so a property test could check it.
- Answer: all four proposed.
  - I1 Merge guard: under local-gates the merge refuses if any file other than the note changed since the gated commit.
  - I2 Verdict on head: no stage merges without a pasted green full-gates verdict naming the head commit or its parent.
  - I3 Handover is enough: a fresh session from `handover.md` plus the PLAN runs the next stage with no question about the previous one.
  - I4 Quiet output: every gate or test wrapper prints one verdict line plus failure details, never the full log.
- → PLAN `## Invariants` (design.md), each with a test per write path

## Round 2 (2026-12-14)

## Q: Risk: a local-green change breaks in a clean environment. Mitigate, accept or cut scope?
- Asked because: with CI advisory, environment drift is found only later (likelihood medium, impact a broken develop for a day).
- Answer: scheduled clean run (a nightly clean-environment run of the full gates on develop, issue on red).
- → DEC-12, RISK-1

## Q: Risk: many tiny stages pay the start-up cost (about 47k tokens) each.
- Asked because: one session per stage makes start-up cost per stage.
- Answer: plan-time stage size: epic-planning merges adjacent small stages; the re-measure after stage 1 checks the saving.
- → DEC-13, RISK-2

## Closing-round questions (the seed's own five), taken at their recommendation, none contradicted
1. Stages: 1 = DEC-1, 2, 3, 4, 11, 12; 2 = DEC-5, 6, 8, 9; 3 = DEC-7, 10.
2. CI after a local-green merge: a red run opens a follow-up issue (now DEC-12's nightly run).
3. Branch protection: allow the owner's `--admin` merge.
4. Success targets: keep the three figures; re-measure one week after stage 1 merges.
5. Delivering this EPIC: stage 1 the old way with a fresh session forced by hand; own rules from stage 2.
