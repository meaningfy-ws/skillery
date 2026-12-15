> Derives from: EPIC `economy-rules` (`proposal.md`). Each task: tests first, at most three files (generated files aside), one behaviour. `· small` marks a task for bundling. Impact (GitNexus, index 64 commits behind, indicative): `test_no_fresh_session_between_stages` UNKNOWN, 0 callers (a test); `_live_text_files` LOW, 1 direct caller (the test module); no other task edits an existing code symbol.

## 1. Stage 1: catalogue, rules, stage-merge cleanup ([DEC-4..9, 13, 15](proposal.md#key-decisions))

- [ ] 1.1 `skills/guardrails/assets/requirements.yaml`, `tests/test_requirements_catalogue.py`: the test's structural cases (fields, sets, one-line statement, four types, note rule) written first; the file with its `types:` block from the handbook's *Skill types: four classes* (l.140) and *What each type adds* (l.251-258) (`design.md#d-1`, `design.md#d-3`, INV-1)
- [ ] 1.2 `skills/guardrails/assets/requirements.yaml`, `tests/test_requirements_catalogue.py`: the duplicate and pattern cases; MP-1..MP-4 (`assigned`, from *The meta principle* l.5-15) and R1, R2 (from *Skillery-wide rules* l.111-119; R1's statement names the escalated model spend, X-12), notes in the D-1 forms (`design.md#d-1`, `design.md#d-2`, INV-1)
- [ ] 1.3 `skills/guardrails/assets/requirements.yaml`: SK-1..SK-12, BU-1..5, CO-1..6, SY-1..6, C1..C6, LI-1..10 from the sections and lines D-1 names, SK-5..8 and BU-1..5 `proposed` (note "proposed by the lead from ..."), SK-12 `assigned` (`design.md#d-1`, `design.md#d-2`, INV-1)
- [ ] 1.4 `skills/guardrails/SKILL.md`, `tests/ownership.yaml`, `tests/test_requirements_catalogue.py`: R1 in §1 with its model-spend clause (lead proposes, owner accepts or rejects, nothing spent until accepted; X-12, X-19), R2 replacing §5's four-eyes bullet, the meta principle and MP-1..MP-4 opening §6, each bullet led by `**<id>.**`, "Enforced by" naming the catalogue, the Quick Start's checker paragraph cut; ownership tags; the anchored MP/R case written first (`design.md#d-3`, `design.md#d-4`, `design.md#d-5`, INV-2)
- [ ] 1.5 `skills/guardrails/SKILL.md`: §6 idle bullet reworded, its rule-learner clause removed, no number in prose (`design.md#d-6`, `design.md#d-11`) · small 1
- [ ] 1.6 `skills/rule-learner/SKILL.md` (L-10, l.80-82), `skills/rule-learner/references/approval-card.md` (Warnings cell l.22; example row 7's warning l.46): removed (`design.md#d-11`) · small 1
- [ ] 1.7 `tests/test_flow_delivery_text.py`, `tests/features/flow-delivery.feature`: `OLD_RULE_PHRASES` inverted to the compaction-at-merge phrases (failing first on the feature), the three stale scenarios removed, the test renamed with GitNexus `rename` (`design.md#d-11`). Impact: `test_no_fresh_session_between_stages` UNKNOWN (0 callers); `_live_text_files` LOW (1 direct caller)
- [ ] 1.8 `skill-budget.yaml`, `CHANGELOG.md`: re-measure `guardrails` after any rebase (D-5); exactly one `guardrails` `over_budget` entry citing this EPIC and `core-lean` if the total exceeds 24,576, none otherwise; the stage's CHANGELOG line; `make bundles` and `make skill-inventory` regenerated (`design.md#d-5`)

## 2. Stage 2: the reader under R1 and R2 ([DEC-10..12](proposal.md#key-decisions))

Each task 2.1-2.6 also clears its own phrase list in `tests/test_reader_criteria_text.py` (`design.md#d-13`).

- [ ] 2.1 `tests/test_reader_criteria_text.py` (new, every task's phrase list, failing first), `skills/guardrails/references/adversarial-reader.md`: its own list cleared; criteria from the owning Review profile, travelling with the draft (§3, l.22); unattended runs read, never send (§4, l.27); several roles per profile (§1); §2-§4 merged; the brief's criteria line (l.42); the guarded lines kept here; size counted in the budget (`design.md#d-5`, `design.md#d-7`, `design.md#d-8`, `design.md#d-9`, INV-3)
- [ ] 2.2 `tests/features/agents/adversarial-reader.feature`: l.9 "the confirmed criteria" becomes criteria stated from the profile; scenarios for a profile with two roles (one batch) and for no reader starting (internal path) (`design.md#d-7`, `design.md#d-9`, INV-3) · small 3
- [ ] 2.3 `skills/proposal-writing/SKILL.md` (l.42), `agents/proposal-writer.md` (l.38, l.40), `tests/features/agents/proposal-writer.feature` (l.15, l.41, l.48, l.56): no criteria question before the draft; the agent drafts with the profile's criteria and returns them with the draft and report; scenarios for the create (attended) and replace (criterion corrected) paths (`design.md#d-7`, INV-3)
- [ ] 2.4 `skills/contract-practice/SKILL.md` (l.85), `agents/lawyer.md`, `tests/features/agents/lawyer.feature` (l.32-36): criteria stated in the intake round and drafted on at once; the owner corrects at hand-over; scenarios for the create (attended) and update (read once more) paths (`design.md#d-7`, INV-3)
- [ ] 2.5 `skills/executive-communication/SKILL.md` (l.51, l.139-142), `agents/sales-agent.md` (l.57-60), `tests/features/agents/sales-agent.feature` (l.193, l.206-212, l.219): drafts on the profile's criteria; a scheduled run starts the reader, pastes its report into *Verification* or marks the draft *unread*; picked-up drafts not re-confirmed; scenarios for the create (unattended), bulk (several drafts) and internal (no reader starts) paths (`design.md#d-7`, `design.md#d-8`, INV-3)
- [ ] 2.6 `skills/meaningfy-voice/references/channels/linkedin.md` (l.18), `skills/test-strategy/references/generic-writing.md` (l.7-10), `skills/test-strategy/references/inventory.md` (l.171-174): the post profile's step line and CHK-159..CHK-162 say "criteria from the profile before drafting; the reader before hand-over, unattended runs included" (`design.md#d-7`, `design.md#d-8`) · small 3
- [ ] 2.7 `skill-budget.yaml`, `CHANGELOG.md`: `tests/test_reader_criteria_text.py` green (every list cleared by 2.1-2.6); `guardrails` re-measured with its one-or-none exception; the stage's line; `make bundles` regenerated (`design.md#d-13`, `design.md#d-5`, `design.md#d-10`)

## 3. Stage 3: the doc and the method ([DEC-14, 17](proposal.md#key-decisions))

- [ ] 3.1 `docs/development/token-economy.md`, `docs/development/README.md`, `tests/test_requirements_catalogue.py`: the doc (why, target shape, mechanics, reasoning; rules by id with links), its §8 register row, and the two doc cases of the data test, written first (`design.md#d-3`, `design.md#d-12`, INV-1, INV-2)
- [ ] 3.2 `docs/development/README.md`: principle 13 "One session, one goal" with the six fields; two §9 DoD lines (iteration contract; scenario evidence where `tests/scenarios/` holds one, a model spend only after the owner accepts the lead's proposal, X-12) (`design.md#d-12`) · small 4
- [ ] 3.3 `docs/development/governance.md`, `docs/development/roadmap.md`, `CHANGELOG.md`: one pointer to the catalogue, the EPIC's roadmap state, the stage's line (`design.md#d-12`) · small 4

## Open todos

- [ ] The owner accepts or rejects the proposed requirement set (SK-5..SK-8, BU-1..BU-5, `source: proposed`; X-13), and confirms that "recruitment rule set" meant the requirement set (RISK-3).
- [ ] The owner confirms whether a reader subagent inside a working session counts as a model spend under X-12 (read here as no: X-12 covers eval and scenario runs, X-7) (RISK-4).
- [ ] The owner confirms that Meaningfy sessions run on a subscription, the assumption behind keeping `idle_reset_minutes` at 60 (DEC-9).
- [ ] The owner validates every DEC marked "(by recommendation)" ([`inputs/qa.md`](inputs/qa.md), [proposal](proposal.md#key-decisions)), DEC-11's reader cost in scheduled sales runs first (RISK-4).
- [ ] Comments in `tests/features/epic-delivery.feature` and `tests/features/team-lead.feature` cite the retired spec name "One session runs an EPIC..."; a direct PR, outside this EPIC's files.
- [ ] Whichever of this EPIC and `evidence-scope` lands second rebases on `guardrails` and re-checks its budget (RISK-2).
- [ ] The spec deltas and this PLAN were written inline at LARGE, since the planning session could not start subagents; the plan attack and gate run 1 were dispatched by the lead (`evidence/clarity-gate.md`).

## Roadmap

Wave 1 of the token-economy initiative (`docs/development/roadmap.md`). Wave 2 (`lint-contract`,
`scenario-runner`) starts after this EPIC is archived; `skill-types`, `workflow-contract`,
`agent-contract`, `dependency-lint` and `commercial-opponents` cite the ids it creates.

## Verification

Each stage: `make validate` and `make validate-spine` green (X-8); `make lint` reports no
`prose_budget` failure for `guardrails` without its recorded exception. Acceptance: the
`#### Scenario:` blocks of the six spec deltas, `tests/test_requirements_catalogue.py` and the
renamed text test pass; `npx --yes @fission-ai/openspec@1.4.1 validate economy-rules --strict` is
green.
