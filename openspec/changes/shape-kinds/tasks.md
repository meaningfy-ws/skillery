> Derives from: the EPIC `shape-kinds` in proposal.md. Each task: test first where there is code, at most three files (generated files aside), one behaviour. Impact, task 2.3: UNKNOWN (index stale after re-index, 2026-12-20); text search: `tools/repo_lint/lint.py`, `registry.yaml`, `tests/test_plan_shape.py`; new symbols only. The lead re-runs `impact` once the index is current. Riskiest task: 2.3.

## 1. Stage 1: the method and the templates (DEC-1, 2, 4, 5, 6)

- [ ] 1.1 Add the kinds table and the readiness rule to `epic-planning` · D-1 · D-3 · DEC-1 · DEC-6 · small 20
  Files: `skills/epic-planning/references/plan-shapes.md`, `skills/epic-planning/SKILL.md`, `skills/epic-planning/references/golden-thread.md`.
  Steps: record the skill's body-plus-references bytes; write `## Kinds` per D-1; step 4 asks for the kind, citing the table; step 5 fails a shape with no kind, a success measure without inputs, baseline or what must not be used, or a demo nobody can see; cut per D-3's `epic-planning` list until the size is at most the recorded one.
  Keep: steps 2 and 8 and `seed-intake.md` (`live-conversation` edits them); `invariants.md` (`model-behaviour`).
  Done when: `make lint` green, `prose_budget` silent, and the size after is at most the size before.
- [ ] 1.2 Add Kind, Success measure, Demo and Records touched to the templates · D-4 · DEC-2 · DEC-5 · small 25
  Files: `skills/project-setup/assets/openspec-schema/meaningfy/templates/proposal.md`, `.../templates/design.md`, `.../schema.yaml`.
  Steps: edit per D-4; run `make bundles` (writes `openspec/schemas/meaningfy/`); run `npx @fission-ai/openspec@1.4.1 schema validate meaningfy`.
  Keep: every other heading and comment; no kind name in any comment (INV-1).
  Done when: `diff -r` of the two copies is empty, `schema validate` passes, `make lint` green.
- [ ] 1.3 Add the architecture shape to `architecture` · D-2 · D-3 · DEC-4 · DEC-6 · small 6
  Files: `skills/architecture/SKILL.md`.
  Steps: record the bytes; add D-2's paragraph; cut per D-3's `architecture` list.
  Keep: the workflow steps and the ADR rules.
  Done when: size after at most size before; `make lint` green.
- [ ] 1.4 Add the modelling shape to `conceptual-modelling` · D-2 · D-3 · DEC-4 · DEC-6 · small 6
  Files: `skills/conceptual-modelling/SKILL.md`.
  Steps: as 1.3, with D-3's `conceptual-modelling` list.
  Keep: the elicit step and the provisional banner (`model-behaviour`).
  Done when: size after at most size before; `make lint` green.

## 2. Stage 2: the kind check (DEC-3)

- [ ] 2.1 Give `commercial-portfolio` and `roadmap-dates` their kind · D-6 · DEC-3 · small 4
  Files: `openspec/changes/commercial-portfolio/proposal.md`, `openspec/changes/roadmap-dates/proposal.md`.
  Steps: add `## Kind` after `## Appetite` with D-6's bare kind; in `roadmap-dates` cut the clause D-6 names.
  Keep: every other line.
  Done when: `make lint` green (`change_budget` within budget).
- [ ] 2.2 Check the other changes' kinds; add the changelog line · D-6 · DEC-3 · small 2
  Files: `CHANGELOG.md`.
  Steps: confirm `live-conversation` and `model-behaviour` carry `general`; any other active change without a kind per D-6 (a new task if past three files); one `### Changed` line under Unreleased naming the four sections and the check.
  Keep: every other line.
  Done when: `make lint` green.
- [ ] 2.3 Add the `shape_kind` check · D-5 · DEC-3 · INV-1 · INV-2 · small 45
  Files: `tests/test_shape_kind.py`, `tools/repo_lint/checks/plan_shape.py`, `tools/repo_lint/registry.yaml`.
  Steps: write the tests first (the spec's lint scenarios and the INV-1, INV-2 tests named in the design, on a tmp repo; `test_kind_rows_cite_their_skill` on the real files), see them fail; write `shape_kind` per D-5; register it.
  Keep: `change_budget` and `plan_lint` unchanged; standard library only.
  Done when: the new tests pass; `make validate` green on the branch, so every active change names a kind.

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4
- [ ] 2.1 · 2.2 · 2.3

## Verification

`make validate` green on each stage's head; `openspec validate shape-kinds --strict`; the demo: a
sample proposal without `## Kind` fails `make lint`, with `modelling` passes. No `make roadmap` by
the builders.
