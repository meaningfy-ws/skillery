> Derives from: EPIC `initiative-flow` (`proposal.md`, DEC-1 to DEC-14; `design.md` D-1 to D-8). Each task: test or scenario first, at most three files, one behaviour. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: GitNexus scope is `tools/`, `tests/`, `scripts/`; every task edits Markdown or adds new test symbols, so each reads "none (docs)" or "new symbols only". `make lint` and `make test` stay green after every task (`design.md#d-7`: each task adds its own `REQUIRED` row with its text).

## 1. Stage 1: the method in the skills, docs and scenarios (DEC-1 to DEC-13)

- [ ] 1.1 `tests/test_initiative_flow_text.py` (new: `test_branch_patterns_single_owner`, an empty `REQUIRED` and `test_required_phrases`), `skills/meaningfy-git-workflow/SKILL.md`: the test first, red on the missing patterns; then the *Spine work* paragraph, at most 450 bytes; acceptance: the test green, `make lint` green (`design.md#d-1`, `design.md#d-7`, INV-1). Impact: new symbols only · small 0
- [ ] 1.2 `tests/test_initiative_flow_text.py` (`REQUIRED` row for `epic-planning`), `skills/epic-planning/SKILL.md` (*The shaping session*): the row first, red; then the *Branch and checks* paragraph, the closing paragraph offset; acceptance: the row green, `make lint` `prose_budget` green, net growth at most 1,000 bytes measured as `_prose_size` measures (`design.md#d-2`, `design.md#d-3`). Impact: none (docs) · small 0
- [ ] 1.3 `tests/test_initiative_flow_text.py` (`REQUIRED` rows for `epic-delivery/SKILL.md` and the template), `skills/epic-delivery/SKILL.md` (*Sessions*: the two paragraphs, at most 700 bytes; the Assessment row's cleanup limited to archived EPICs), `skills/epic-delivery/assets/templates/handover.md` (Prompt opens `On <branch>:`): the row first; no branch pattern written (INV-1); acceptance: rows and INV-1 test green (`design.md#d-4`). Impact: none (docs) · small 0
- [ ] 1.4 `tests/test_initiative_flow_text.py` (`test_no_branch_deleting_merge`, `REQUIRED` row for `stage-loop.md`), `skills/epic-delivery/references/stage-loop.md`, `docs/development/workflows.md` (merge example only): the test first, red on three commands; then the Prepare *Branch* bullet with the stage 1 re-read and the squash case, both merge commands and the example without `--delete-branch`, the keep-the-branch sentence; acceptance: the three tests green (`design.md#d-5`, INV-2). Impact: new symbols only (test); none (docs)
- [ ] 1.5 `docs/development/workflows.md` (*Work shaping*, four lines), `docs/development/spine.md` (*Conventions*, one bullet): narrate and point, no rule text (`design.md#d-6`). Impact: none (docs) · small 0
- [ ] 1.6 `tests/features/initiative-flow.feature` (new, `@manual`): the eight scenarios of `design.md#d-6`, each tagged with its DEC and spec requirement; the two Outlines carry one row per write path of INV-3 and INV-4 (`design.md#invariants`; `specs/epic-shape/spec.md`, `specs/epic-delivery/spec.md`). Impact: none (feature)
- [ ] 1.7 `CHANGELOG.md` under `[Unreleased]`: one line, "Changed: an initiative is shaped and planned on one branch, each EPIC delivered on its own; stage merges keep the branch; notes live in files" (`design.md#d-8`). Impact: none (docs) · small 0

## Open todos

- [ ] OQ-1 Owner: validate DEC-3 to DEC-13, decided by recommendation; why: R-0027 (`design.md#open-questions`).
- [ ] OQ-2 Lead: tell `roadmap-spine` that `docs/development/roadmap.md` *How the initiative runs* ("PLANs are derived just in time") contradicts X-16; why: its generated page replaces the text (`design.md#open-questions`, DEC-10).
- [ ] OQ-3 Later: an automated cross-check if a clash slips past `design.md#d-3`.
- [ ] OQ-4 Lead: before `orca-binding`, `workflow-contract` or `roadmap-spine` lands after this EPIC, its rebase keeps `--delete-branch` out (`design.md#risks--trade-offs`, RISK-1, RISK-2).

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 1.5 · 1.6 · 1.7

## Verification

`make validate` and `make validate-spine` green on the stage's head commit (X-8, local gates);
`npx --yes @fission-ai/openspec@$(cat openspec/openspec-version.txt) validate initiative-flow --strict`;
the clarity gate in `evidence/clarity-gate.md`.
