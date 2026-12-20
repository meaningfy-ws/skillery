> Derives from: `live-conversation` (proposal.md)

No task edits a code symbol: no impact lines apply (`design.md` Context).

## 1. Stage 1: the failure case and the skill

- [x] 1.1 Run S1 and S2 without the skill and record the failure case · D-4 · DEC-7
  Files: `openspec/changes/live-conversation/inputs/failure-case.md`, `openspec/changes/live-conversation/evidence/baseline.md`
  Steps: run D-4's subagent (spend accepted, C1) per scenario without the skill; tick its checklist.
  Keep: no skill file exists yet. Done when: each run's reply and checklist are in `baseline.md`, each failed item is a dated line in `failure-case.md`, or the stop of the error matrix is reported.
- [ ] 1.2 Write `live-conversation` · D-1 · D-2 · DEC-1 · DEC-8 · DEC-9 · DEC-10 · small 90
  Files: `skills/live-conversation/SKILL.md`
  Steps: write the sections of D-1 with D-2's description and the Algorithm table; `wc -c` the body.
  Keep: no field of the decision card, no diagram rule, no private rule of the owner. Done when: body ≤ 5,120 bytes, `make lint` green.
- [ ] 1.3 Register and probe the skill · D-2 · DEC-1 · small 6
  Files: `bundles.yaml`, `tests/trigger_probes.yaml`, `skills/skill-orchestration/references/meaningfy-core.md`
  Steps: add it to `meaningfy-core`; one positive probe ("interview me about the new system, one round at a time") and one near-miss of `executive-communication` ("write the decision email the client will answer next week"); one routing row; run `make bundles` and `make skill-inventory`.
  Keep: no other bundle changes. Done when: `make validate` green.
- [ ] 1.4 Add the user docs · DEC-1 · small 2
  Files: `README.md`, `CHANGELOG.md`
  Steps: the skill in the README's `meaningfy-core` row; one CHANGELOG line "you can now…".
  Keep: other rows. Done when: `make validate` green.
- [ ] 1.5 Run S1 and S2 with the skill · D-4 · DEC-7
  Files: `openspec/changes/live-conversation/evidence/baseline.md`
  Steps: the same runs with the skill; tick the checklist beside the without-run.
  Keep: the without-runs. Done when: every checklist item passes, or the error matrix's D-n is logged.

## 2. Stage 2: the neighbours cite and cut

- [ ] 2.1 Move the question format out of `epic-delivery` and add the tripwire · D-5 · D-6 · DEC-2 · small 8
  Files: `skills/epic-delivery/SKILL.md`, `tests/ownership.yaml`
  Steps: tag `question-format` per D-6 first (it flags `epic-delivery`); in *Questions to the developer*, replace the format sentences with "Only the lead asks, in the question format of `live-conversation`."; keep "choose what is best"; Boundary: drop "the question format" from Owns, add it to Delegates.
  Keep: when to ask, stops, authority. Done when: D-5 count smaller; `make validate` shows no `question-format` flag (INV-1).
- [ ] 2.2 Cite the skill in `epic-planning` · D-5 · DEC-2 · DEC-11 · small 4
  Files: `skills/epic-planning/SKILL.md`, `skills/epic-planning/references/seed-intake.md`
  Steps: step 2 and `seed-intake.md` keep the round cap and confirm-inside-the-next-round, and cite `live-conversation` for the form; step 8 cites `live-conversation`'s question format.
  Keep: every elicitation question and the cap. Done when: D-5 count smaller; `make validate` green (INV-2).
- [ ] 2.3 Cite the skill in the project-setup interview · D-5 · DEC-5 · small 2
  Files: `skills/project-setup/references/interview.md`
  Steps: "Echo back" keeps what is echoed and cites `live-conversation` for how; drop "write only on an explicit yes; on an adjustment, re-echo".
  Keep: the groups. Done when: D-5 count smaller.
- [ ] 2.4 Preload the skill in `epic-planner` · D-3 · DEC-5 · small 3
  Files: `agents/epic-planner.md`, `tests/features/agents/epic-planner.feature`
  Steps: add to `skills:`, drop glue 1, renumber; Background names the skill; `make bundles` (agent frontmatter changed, also in 2.5 and 2.6).
  Keep: the round scenarios. Done when: `make lint` green.
- [ ] 2.5 Preload the skill in `system-architect` · D-3 · DEC-5 · DEC-9 · small 8
  Files: `agents/system-architect.md`, `tests/features/agents/system-architect.feature`
  Steps: add to `skills:`, glue 2 per D-3; Background names it; two `@manual` scenarios: S1 (a vague goal gets open questions and a proposed picture, no invented options) and S2 (a business owner gets the result first, a numbered confirmation and decision questions with one recommended).
  Keep: the other scenarios. Done when: `make lint` green.
- [ ] 2.6 Preload the skill in `conceptual-modeller` · D-3 · DEC-5 · DEC-8 · small 8
  Files: `agents/conceptual-modeller.md`, `tests/features/agents/conceptual-modeller.feature`
  Steps: as 2.5; one `@manual` scenario: the modeller shows a draft concept table and asks what is wrong in it.
  Keep: the other scenarios. Done when: `make lint` green.

## Roadmap

- [ ] 1.1 → 1.2 → 1.3 → 1.4 → 1.5 (stage 1, one PR)
- [ ] 2.1 → 2.2 → 2.3 → 2.4 → 2.5 → 2.6 (stage 2, one PR, rebased on `shape-kinds` if it landed)

## Verification

`make validate` green; `evidence/baseline.md` shows each checklist item failing or missing without the
skill and passing with it; `openspec validate live-conversation --strict` green.
