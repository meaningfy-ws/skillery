> Derives from: `model-behaviour` (proposal.md)

No code symbol changes: no impact lines.

## 1. Stage 1

- [ ] 1.1 Measure and run the baselines without the change · D-6 · D-7 · DEC-5 · DEC-8 · small 0
  Files: `evidence/baseline.md`
  Steps: after the rebase, record the four start counts; run S-1, S-2 once each (Sonnet).
  Keep: skills untouched. Done when: recorded; a run failing no check drops its tasks (S-1:
  1.2-1.4; S-2: 1.5, 1.6).

- [ ] 1.2 Cut in `linkml-engineering`'s references · D-6 · DEC-5 · small 0
  Files: `linkml-engineering/references/generation-and-templates.md`, `…/authoring-mechanics.md`
  Steps: cut per D-6 rows 1 and 2; re-measure.
  Keep: rules, pointers, `--profile community`, neomodel reserved names. Done when: count at least
  1,000 B under start; `make lint` passes.

- [ ] 1.3 Write the annotations and generation statement · D-1 · D-2 · DEC-3 · DEC-6 · small 12
  Files: `linkml-engineering/references/authoring-mechanics.md`
  Steps: red case is S-1 without; add a section with D-1's forms, one YAML example, DEC-6's line,
  D-2's paragraph.
  Keep: no claim beyond `evidence/spike.md`. Done when: INV-1 grep finds only this file.

- [ ] 1.4 Write the ladder · D-3 · DEC-2 · small 10
  Files: `linkml-engineering/SKILL.md`
  Steps: add D-3; delete its row; compress *Workflow* lists (D-6 row 3); re-measure.
  Keep: other mistakes rows. Done when: skill count ≤ start; `make lint` passes; INV-2 grep holds.

- [ ] 1.5 Write rule 3 in `modelling-conventions` · D-4 · DEC-5 · small 5
  Files: `modelling-conventions/SKILL.md`
  Steps: add D-4's rule; cut per D-6; re-measure.
  Keep: rules 1, 2, pointers. Done when: count ≤ start; INV-3 grep holds.

- [ ] 1.6 Elicit aggregates in `conceptual-modelling` · D-4 · DEC-5 · DEC-7 · small 3
  Files: `conceptual-modelling/SKILL.md`
  Steps: add D-4's sentence; cut per D-6; re-measure.
  Keep: banner, workflow pointer. Done when: count ≤ start; INV-1 and INV-3 greps hold.

- [ ] 1.7 Add the citing line · D-5 · DEC-4 · DEC-5 · small 1
  Files: `epic-planning/references/invariants.md`
  Steps: add D-5; cut per D-6; re-measure.
  Keep: kinds table, worked example. Done when: count ≤ start; `make lint` passes.

- [ ] 1.8 Tag owners, add the changelog line · INV-1 · INV-2 · INV-3 · small 12
  Files: `tests/ownership.yaml`, `CHANGELOG.md`
  Steps: tags `model-annotations` (`linkml-engineering`, `invariant_INV-|aggregate_root:`),
  `constraint-ladder` (`linkml-engineering`, `one rung higher`), `consistency-principle`
  (`modelling-conventions`, `where consistency lives`); under `## [Unreleased]` one user-language
  line naming the ladder and the annotations.
  Keep: existing tags. Done when: `make lint` prints no tripwire note for them.

- [ ] 1.9 Run the baselines with the change · D-7 · DEC-8 · small 0
  Files: `evidence/baseline.md`
  Steps: run the kept scenarios once each (Sonnet) on the edited files.
  Keep: the "without" entries. Done when: both pass all checks, or the error-matrix path is logged.

## Roadmap

- [ ] 1.1
- [ ] 1.2
- [ ] 1.3
- [ ] 1.4
- [ ] 1.5
- [ ] 1.6
- [ ] 1.7
- [ ] 1.8
- [ ] 1.9

## Verification

`make validate`; pinned `openspec validate --strict`; the INV greps; each scenario fails without,
passes with.
