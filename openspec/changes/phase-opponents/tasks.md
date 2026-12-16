> Derives from: EPIC `phase-opponents` (`proposal.md`, DEC-1 to DEC-21). Each task: test first, at most three files (generated files aside: after an agent edit run `make bundles` and commit the `bundles/` copy), one behaviour. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: no task edits a symbol of the GitNexus index (`tools/`, `tests/`, skill `scripts/`): one new test file, the rest data and prose (`design.md#context`). `make validate` and `openspec validate phase-opponents --strict` stay green after every task.
>
> Ids: DEC-n `proposal.md#key-decisions`; D-n is the bullet headed **D-n** under `design.md#decisions` (bullets carry no anchors of their own); A-n, INV-n, RISK-n are the rows of `design.md#assumptions`, `#invariants`, `#risks--trade-offs`; FC-n `proposal.md#why`. Starts after `workflow-contract` is archived; the builder reads each workflow file as it stands then (A-1, A-2).

## 1. Stage 1: the acceptance tests and the reader's phase trigger (DEC-4, DEC-5, DEC-11, DEC-15 to DEC-17, DEC-19)

Order: 1.1 to 1.4 (the tests and their fixtures) before 1.5 and 1.6 (the trigger); 1.7 last. 1.6 is the riskiest task of the EPIC (RISK-4).

- [ ] 1.1 `tests/features/phase-opponents.feature`: the four `@manual` scenarios of `design.md#decisions` D-9, each naming its fixture paths and the quotation that must appear; header `# Traces to:` this EPIC, DEC-11, DEC-19 and the spec scenarios "A false changelog highlight", "A stale passage in a page the inventory lists", "An ADR with one option" (`specs/subagent-dispatch/spec.md`); acceptance: no lint check parses top-level features, so the checker reads it: every scenario tagged `@manual`, each with Given, When and Then, each fixture path it names listed in D-8; `make validate` green · small 0 (test)
- [ ] 1.2 `tests/fixtures/phase-opponents/fc2-changelog-4.1.0.txt`, `fc2-merged-decisions.txt`: frozen per D-8, each headed by its source command; acceptance: the first holds "Highlights: delivery runs one session per EPIC" and the "one fresh session per stage" line; the second holds stage-sessions DEC-1 and DEC-2 · small 0 (fixtures)
- [ ] 1.3 `tests/fixtures/phase-opponents/fc3-navigator.txt`, `fc3-docs-owed.txt`: frozen per D-8 from 0618da7b; acceptance: the first holds "offers no fresh session", the second "`docs/environment/navigator.md` was updated with D-39" · small 0 (fixtures)
- [ ] 1.4 `tests/fixtures/phase-opponents/design-adr.txt`, `design-generate.txt`: fabricated per D-8 (`bdd-gherkin`: fabricate test data); acceptance: each planted defect breaks exactly one covered phase's `fails` line (`decide`; `generate`) and the sound ADR breaks none · small 0 (fixtures)
- [ ] 1.5 `tests/features/agents/adversarial-reader.feature`, `tests/trigger_probes.yaml`: a scenario "A phase read opens only its draft and inputs" (the brief names inputs; the reader opens those and no other file; each finding names a covered phase's criterion) and "A phase brief with no inputs" (spec scenario "A brief that names no inputs"); the two probes of D-6; the existing Scenario Outline, Examples and Background stay (the agent-feature check); acceptance: `make lint` (`probe_coverage`, the agent-feature check) green · small 0 (tests)
- [ ] 1.6 `skills/guardrails/references/adversarial-reader.md` (§7 and the opening line, D-4), `agents/adversarial-reader.md` (description and *Input*, D-5); then `make bundles`; acceptance: `make lint` (`description_too_long` included) and `pytest tests/test_reader_criteria_text.py` green; §1 to §6 byte-identical except the opening line; the 1.5 scenarios trace to §7 · small 30
- [ ] 1.7 `tests/test_phase_opponents.py`: D-7 with `FILLED = ()`; `test_opponent_is_not_proponent` (INV-2) and `test_opponent_is_read_only` (INV-3) over the nine default files, each with a planted-failure unit case built in `tmp_path` (`{role: lead}`; `{role: builder}`; a role without `tools`) and one passing case (`{human: developer}` passes both, D-7); `test_no_placeholder` (INV-1) and `test_read_is_placed` (INV-4) over `FILLED`, each with a planted case (a `none_yet`; no line; two lines; a line at a phase not naming `cold-reader`); acceptance: `pytest tests/test_phase_opponents.py` green on the catalogue, each planted case red (spec scenarios "The proponent opposes itself", "An opponent that can write", "A paper opponent") · small 0 (test)

## 2. Stage 2: the five workflows, docs and acceptance (DEC-6, DEC-12 to DEC-14, DEC-18, DEC-20)

Each of 2.1 to 2.5, test first: add the workflow's name to `FILLED` in `tests/test_phase_opponents.py` and see INV-1 (and INV-4 where a read is placed) fail; then set each phase's `opponent` from the task's list (the D-1 rule), copied with its source into the stage report, and add the D-3 line. Acceptance per task: `pytest tests/test_phase_opponents.py`, `make lint` (`workflow_criteria`, `workflow_phase_roles`, `workflow_refs_resolve`) and `make mods` (the file's `*-workflow.test.ts`) green. 2.4 and 2.5 are the first scope cut, on the trigger of `design.md#risks--trade-offs` RISK-1.

- [ ] 2.1 `skills/meaningfy-release/assets/workflows/release.workflow.json` (`bump`'s `fails` per D-2), `skills/meaningfy-release/SKILL.md` (D-3 line ending step 2), `tests/test_phase_opponents.py`; also: spec scenarios "A placeholder is left", "A false highlight fails the bump" · small 12
  - opponent: `bump` → `{role: cold-reader}`, the read (FC-2; D-3); `branch` → `{human: developer}` (`meaningfy-release` Workflow step 4: four-eyes on the release PR, which shows its base); `validate` → `{human: developer}` (step 3's saved gate output, reviewed at step 4); `merge` → `{human: developer}` (`approved` gate); `publish` → `{human: developer}` (`decisions.escalate` "publishing"); `back-merge` → `{human: developer}` (`docs/development/releasing.md` step 6, "by PR"; A-3)
- [ ] 2.2 `skills/technical-writing/assets/workflows/documentation.workflow.json` (`write`'s `fails` per D-2), `skills/technical-writing/SKILL.md` (D-3 line directly after the phase table), `tests/test_phase_opponents.py`; also: "A phase covered by a later read", "A stale passage in a listed page fails the write" · small 10
  - opponent: `write` → `{role: cold-reader}`, the read (FC-3; D-3); `inventory` → `{role: cold-reader}`, covered (the `write` read takes `inventory`'s criteria); `verify` → `{human: developer}` (`publish` `succeeds`: the docs gate output in the PR description); `publish` → `{human: developer}` (`decisions.escalate` "publishing"); `cold-read` untouched
- [ ] 2.3 `skills/infrastructure-operations/assets/workflows/devops.workflow.json`, `tests/test_phase_opponents.py`; no skill line (DEC-14); acceptance also: INV-4 holds with no line · small 7
  - opponent, all `{human: developer}`: `read` (`references/safe-change-protocol.md` step 1: an unread fact is graded unknown on the consent card); `dry-run` (step 4: the raw plan under *Evidence* on the card); `card` (`consent` gate shows `^DECIDE:`); `triage` (`references/interventions.md` *Notification*: every opening goes to `#infra-alerts`); `verify` (`skills/service-reliability/SKILL.md` Quick Start step 5: the result goes to `#infra-alerts`); `record` (`interventions.md`: the PR or issue, notified in `#infra-alerts` and `#operations`); `check` (`interventions.md`: the pinned `Daily check-up log`; A-4); `plan`, `apply` untouched
- [ ] 2.4 `skills/architecture/assets/workflows/architecting.workflow.json`, `skills/architecture/SKILL.md` (D-3 line ending step 6, with "or at the exit of the last phase the run reaches"), `tests/test_phase_opponents.py` · small 6
  - opponent: `domain` → `{role: cold-reader}`, the read (D-3); `use-cases`, `c4`, `decide` → `{role: cold-reader}`, covered (audit F-2: "an attack on each ADR"); `drivers` untouched
- [ ] 2.5 `skills/conceptual-modelling/assets/workflows/modelling.workflow.json`, `skills/conceptual-modelling/SKILL.md` (D-3 line ending step 3), `tests/test_phase_opponents.py` (`FILLED` now equals the five names; assert it); acceptance also: "A paper opponent" planted case still red · small 4
  - opponent: `generate` → `{role: cold-reader}`, the read, before `validate`'s domain expert (audit: "an agent opponent before the domain expert's time is spent"); `model` → `{role: cold-reader}`, covered; `elicit`, `validate` untouched
- [ ] 2.6 `docs/development/workflows.md` (D-10 paragraph), `CHANGELOG.md` (one Unreleased line: every phase of the release, documentation, devops, architecting and modelling workflows names a real opponent; the adversarial reader also runs where a methodology skill places a phase read); then `make bundles` and `make skill-inventory`, commit any diff; acceptance: `make validate` green · small 0 (docs)
- [ ] 2.7 Acceptance run (the lead, by hand, no file but evidence): run the four `@manual` scenarios of `tests/features/phase-opponents.feature`, each by one fresh `adversarial-reader` briefed per §7 from the fixtures; record each brief, quotation and verdict in `openspec/changes/phase-opponents/evidence/acceptance.md`; acceptance: FC-2's and FC-3's quotations found, no finding on the sound ADR; a miss follows the error matrix row (RISK-5) · small 0

## Open todos

- [ ] OQ-1 Owner validates DEC-1 to DEC-21, A-1 to A-4 and signs off the scenarios (`specs/`, `tests/features/phase-opponents.feature` once written); why: decided by recommendation while away (`inputs/qa.md`).
- [ ] OQ-2 `workflow-contract`'s lead: documentation `cold-read` names `cold-reader` while the skill's cold read is a carry-out agent (`design.md#open-questions` OQ-2).
- [ ] OQ-3 The lead closes `navigator-doc-stage-merge` in `openspec/roadmap.yaml` (fixed in 201ac9a5) and renames or keeps the four old `none_yet` ids (A-1, RISK-2).
- [ ] OQ-4 Owner confirms A-4: who reads the devops `Daily check-up log`, and whether a missing report should notify (`proposal.md#rabbit-holes`).

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 1.5 · 1.6 · 1.7
- [ ] 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6 · 2.7

Stage sizes against `small_stage.max_added_lines` (150, tests and docs excluded): stage 1 about 30 lines and holds the riskiest task (1.6), so it merges with nothing; stage 2 about 39. Stage order 1, 2.

## Verification

`make validate` and `make validate-spine` green on each stage's head commit; `openspec validate
phase-opponents --strict`; the clarity gate in `evidence/clarity-gate.md`; the acceptance run in
`evidence/acceptance.md`. No task spends on models during the build; the four `@manual` reads of
task 2.7 are the only model runs, at acceptance (proposal no-go).
