> Derives from: EPIC `flow-delivery` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md).

One stage, one PR into `develop`. Each task changes at most three files, generated files aside, and
carries one outcome of the EPIC (D-2, dogfooded). Tasks that edit the same file run one after
another. The session that delivers the stage also runs the close (DEC-3).

## 1. The flow, in the skills

- [x] 1.1 Stage start: `git fetch`; list what `delivery-economy`, `evidence-scope` and
      `workflow-engine` merged since 2026-12-13; rebase; confirm no sibling delta now modifies a
      requirement this change removes ([D-9](design.md#d-9-deltas-avoid-what-siblings-modify)).
      **Accept:** one line in the PR body.
- [x] 1.2 Features first: `tests/features/flow-delivery.feature` with the EPIC's five scenarios, their
      near-misses and one stop scenario (RISK-5), tagged `@manual`; rewrite the fresh-session
      scenarios of `tests/features/epic-delivery.feature` (lines 113 to 130) and
      `tests/features/agents/team-lead.feature` (*The note is committed before the merge*) to the
      compaction ([D-4](design.md#d-4-one-session-per-epic-in-epic-delivery-dec-3)). **Accept:** every
      scenario of this change's `specs/` maps to one feature scenario or outline row, each citing its
      requirement; no scenario says the session ends at a stage merge.
- [x] 1.3 Text test, red: `tests/test_flow_delivery_text.py` with INV-1 and INV-2
      ([Invariants](design.md#invariants)). **Accept:** both tests fail on today's text for the reason
      the invariant names.
- [x] 1.4 Outcome 1, EPICs wait for EPICs: `epic-planning` `SKILL.md` (*Order*, the hand-over row) and
      the proposal template under `skills/project-setup/assets/openspec-schema/meaningfy/templates/`
      ([D-1](design.md#d-1-the-dependency-rule-in-epic-planning-dec-2)). **Accept:** `make lint`
      green; the template carries `Starts after:`.
- [x] 1.5 Outcome 4, planning side: `epic-planning` `SKILL.md` step 6 and its hand-over row;
      `guardrails/assets/session-thresholds.json`, three keys added, none changed
      ([D-2](design.md#d-2-the-task-size-check-in-epic-planning-dec-6),
      [D-6](design.md#d-6-one-task-per-brief-dec-6)). **Accept:** `make mods` green; INV-2 green.
- [x] 1.6 Outcome 3, planning side: `epic-planning` `SKILL.md` step 8; `agents/epic-planner.md`
      *Glue* 2 ([D-3](design.md#d-3-the-closing-decision-round-in-epic-planning-dec-5),
      [D-8](design.md#d-8-guardrails-rule-learner-agents-docs-dec-3)). **Accept:** step 8 lists the
      five items of the round.
- [x] 1.7 Outcome 2, one session per EPIC: `epic-delivery` `SKILL.md` (*Sessions* paragraph),
      `references/stage-loop.md` (step 6's end, the LARGE example), `assets/templates/handover.md`
      (Prompt comment) ([D-4](design.md#d-4-one-session-per-epic-in-epic-delivery-dec-3)).
      **Accept:** "the session ends, no compaction" is gone from all three.
- [x] 1.8 Outcome 2, hygiene side: `guardrails` `SKILL.md` §6; `docs/development/workflows.md`
      ([D-8](design.md#d-8-guardrails-rule-learner-agents-docs-dec-3)). **Accept:** INV-1 green
      outside `rule-learner`.
- [x] 1.9 Outcome 2, rule side: `rule-learner` `SKILL.md` L-10 and `references/approval-card.md`
      ([D-8](design.md#d-8-guardrails-rule-learner-agents-docs-dec-3)). **Accept:** INV-1 green; L-10
      and the card's example flag the same, inverted, case.
- [x] 1.10 Outcome 3, the lead's authority: `epic-delivery` `SKILL.md` (*Authority*, *Questions to
      the developer*, the Quick Start); `agents/team-lead.md` *Glue* 2
      ([D-5](design.md#d-5-building-asks-nothing-in-epic-delivery-dec-4-dec-5),
      [D-8](design.md#d-8-guardrails-rule-learner-agents-docs-dec-3)). **Accept:** *Authority* says the
      grant is held by default and how it is withdrawn; INV-1 green.
- [x] 1.11 Outcome 3, the stage-loop defaults: `references/stage-loop.md` steps 4 to 6 and
      `references/dependencies.md` (*External library*) per the D-5 table and D-9
      ([D-5](design.md#d-5-building-asks-nothing-in-epic-delivery-dec-4-dec-5),
      [D-9](design.md#d-9-deltas-avoid-what-siblings-modify)). **Accept:** each row of the D-5 table
      has its sentence; no other sentence of the two files asks the developer in building.
- [x] 1.12 Outcome 4, delivery side: `epic-delivery` `SKILL.md` (*The team*, one task per brief);
      `references/stage-loop.md` (Prepare's impact split, the brief-target note in Build)
      ([D-6](design.md#d-6-one-task-per-brief-dec-6)). **Accept:** the impact bullet no longer sends
      HIGH to the developer.
- [x] 1.13 Outcome 5, the Assessment session: `epic-delivery` `SKILL.md` (the row, the team's
      "runs the assessment session"); `references/verification-validation.md`
      ([D-7](design.md#d-7-the-assessment-session-dec-7)). **Accept:** CHK-69 unchanged; the row says
      it routes no work.
- [x] 1.14 The follow-up seed `openspec/changes/session-boundary-navigator/inputs/seed.md`
      ([D-10](design.md#d-10-the-follow-up-seed-dec-9)). **Accept:** it names `Starts after:
      workflow-engine archived`, the key, the doc lines and the test owed.
- [x] 1.15 CHANGELOG (**BREAKING**: the lead no longer asks before commit, push, PR or merge; the
      merge policy still decides; how to withdraw it); `make bundles`, `make skill-inventory`,
      `make validate`, `make validate-spine`. **Accept:** all green.

## Close

Acceptance demo: the lead runs `flow-delivery.feature` by hand and records each scenario's verdict
in `evidence/acceptance.md`; the developer accepts or names what is wrong. Docs owed: none beyond
1.8 and the CHANGELOG, recorded in `evidence/docs-owed.md`. Archive per `spec-stewardship`. The DEC-8
measure is read by the next assessment session, not here.

## Roadmap

- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7 · [x] 1.8 · [x] 1.9 · [x] 1.10 · [x] 1.11 · [x] 1.12 · [x] 1.13 · [x] 1.14 · [x] 1.15

## Verification

`make validate` and `make validate-spine` green; `openspec validate flow-delivery --strict`; the two
text tests green; `evidence/acceptance.md` holds the five scenarios' verdicts.
