> Derives from: the EPIC `development-styles` in `proposal.md`

Impact: no indexed symbol changes. One PR per stage. Paths are under `skills/` unless they start at
a root folder.

## 1. Stage 1: the baseline and the skill

- [x] 1.1 Commit the three case prompts, then their baseline on 5.1.0 · D-8
  Files: `openspec/changes/development-styles/evidence/{cases,baseline}.md`
  Steps: prompts first, in their own commit; one fresh session each; record the style and gate seen.
  Keep: prompts unchanged afterwards. Done when: three rows, before any skill file exists.
- [x] 1.2 Add the styles and phases data · D-2 · DEC-1 · DEC-4 · small 30
  Files: `development-style/assets/{styles,phases}.tsv`, `tests/test_development_style.py`
  Steps: test first: three styles; `setup` first; one `discovery` block shared; each owner a
  `skills/` folder, `planned`, or `development-style` (made by 1.4).
  Keep: D-2's values. Done when: the tests pass.
- [x] 1.3 Add the questions and gate data · D-2 · DEC-6 · small 15
  Files: `development-style/assets/{questions,gate}.tsv`, `tests/test_development_style.py`
  Steps: test first: all eight answer sets; six gate rows; only `promote` changes a style.
  Keep: DEC-6's wording. Done when: the tests pass.
- [x] 1.4 Write the skill and register it · D-2 · D-6 · DEC-8 · DEC-12
  Files: `development-style/SKILL.md`, `bundles.yaml`, `facets.yaml`
  Steps: body: layers, the data files, the gate (outcomes, approvals, record entry, tier raise,
  low-code moments: second EPIC, first dependant, first deployment), planned phases stop,
  `## Boundary & Related Skills`; `make bundles`, `make skill-inventory`.
  Keep: no phase rule restated; no platform or medium knowledge. Done when: `make bundles` passes.
- [x] 1.5 Add ownership and trigger probes · DEC-8 · small 0
  Files: `tests/ownership.yaml`, `tests/trigger_probes.yaml`
  Steps: capability `development-styles`; one positive probe and near misses for `product-discovery`
  and `assurance-profile`.
  Keep: other entries. Done when: `make lint` and the probe tests pass.

## 2. Stage 2: the scaffold records and checks the style

- [x] 2.1 Write the style check · D-1 · D-5 · DEC-10
  Files: `project-setup/assets/templates/quality/check_style.py`, `tests/test_check_style.py`
  Steps: the Invariants tests first, plus clean record, no record and finding (e); then pure
  functions returning findings, and `main`.
  Keep: stdlib only. Done when: the tests pass.
- [x] 2.2 Add `--style` and the record · D-1 · D-3 · D-4 · DEC-3 · DEC-7
  Files: `project-setup/scripts/scaffold.sh`, `project-setup/assets/templates/root/development-style.toml.tmpl`, `tests/test_project_setup_templates.py`
  Steps: tests first: recorded; `engineered` differs only by record and check; default tier
  per style; D-3's refusals write nothing; record kept under `--force`; `--minimal`; installs
  `check_style.py` and `style-gate.tsv`; a kept `Makefile` without `check-style` is warned about.
  Keep: flags and output of existing runs; `tiers.tsv`. Done when: the tests pass;
  `tools/setup_manifest.py` output is in sync.
- [x] 2.3 Wire the gate and the agent line · D-3 · D-5 · small 10
  Files: `project-setup/assets/templates/root/Makefile.tmpl`, `.../agentic/AGENTS.md.tmpl`, `tests/test_project_setup_templates.py`
  Steps: tests first: `check-all` fails on a finding at every tier; a lighter style renders D-3's
  line.
  Keep: `CHECKS`, `ADVISORY`. Done when: the tests pass.
- [x] 2.4 Run the check in CI · D-5 · small 6
  Files: `project-setup/assets/templates/ci/{ci,ci-doc-only}.yaml.tmpl`
  Steps: one `make check-style` step in the light job of each.
  Keep: other steps. Done when: the template tests pass.
- [x] 2.5 Ask the style in the interview · D-3 · D-4 · DEC-3 · DEC-6 · small 0
  Files: `project-setup/references/interview.md`, `project-setup/SKILL.md`
  Steps: a style group between identity and archetype, citing `development-style`'s data; D-4's
  assurance rule; echo the planned phases; the flag; one Delegates entry.
  Keep: Q2.1, Q2.2. Done when: `make lint`, `make bundles` pass.

## 3. Stage 3: the neighbours, the rule, the docs

- [x] 3.1 Point the default tier at the style · D-4 · DEC-7 · small 0
  Files: `assurance-profile/SKILL.md`
  Keep: tiers, levels, questions. Done when: `make lint` passes.
- [x] 3.2 End discovery in the fate decision · D-6 · DEC-8 · DEC-11 · DEC-12
  Files: `product-discovery/SKILL.md`, `product-discovery/assets/prototype-seed.md`, `tests/test_development_style.py`
  Steps: test first: the seed holds `## Fate decision` with D-6's fields and the body no longer asks
  "delete `prototype/`, or keep it"; then steps 4.1 to 4.6 per D-6.
  Keep: one seed form; the prototype loop. Done when: the tests pass.
- [x] 3.3 Scope P-0013 · D-7 · DEC-9 · small 0
  Files: `docs/rules/P-0013 *.md`
  Steps: `rules.py update`, never a hand edit; `rules.py lint`.
  Keep: `do`, strength. Done when: `load --activity coding` prints it and lint adds no error.
- [x] 3.4 Name layers and styles in the docs · DEC-1 · small 0
  Files: `docs/practice/ai-coding/build-lifecycle.md`, `README.md`, `CHANGELOG.md`
  Steps: one short section pointing to the skill; a README row; a CHANGELOG line.
  Keep: the lifecycle's steps. Done when: `make validate` passes.
- [ ] 3.5 Run the cases again and the demo · D-8 · small 0
  Files: `openspec/changes/development-styles/evidence/trial.md`
  Steps: the prompts unchanged, the branch's `bundles/` as plugins; then ask the `prototype-first` scaffold to build, without and with a `prototype/` folder.
  Done when: each case gives its expected style with its phases and owners; with no prototype the build is held at discovery (asks what the tool is for); with one, the fate decision is asked before any build (D-27).

## Roadmap

- [x] 1.1, 1.2, 1.3, 1.4, 1.5
- [x] 2.1, 2.2, 2.3, 2.4, 2.5
- [x] 3.1, 3.2, 3.3, 3.4
- [ ] 3.5

## Verification

`make validate` and `make validate-spine` green; `evidence/trial.md` against `evidence/baseline.md`.
