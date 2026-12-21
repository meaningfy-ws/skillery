> Derives from: `contracts-in-code` (EPIC, `proposal.md`)

Impact (2026-12-20, gitnexus, 88 commits behind): `CATALOGUE_SOURCES` 0 direct, UNKNOWN; rest: prose,
assets, tests. No HIGH or CRITICAL. Tests first. S = `skills/design-by-contract/`,
T = `tests/test_design_by_contract.py`, M = `tests/scenarios/meaningfy-building/meaningfy-code-review/misplaced-contract/`.

## 1. The skill

- [x] 1.1 Spike · D-2 · DEC-2. Done: `evidence/spike-report.md`.
- [x] 1.2 Skill, bundle row, probes · D-1 · D-2 · DEC-3 · DEC-9 · small 70
  Files: S`SKILL.md`, `bundles.yaml`, `tests/trigger_probes.yaml`; then `make bundles skill-inventory`.
  Done when: `make lint` reports only the README and orchestration gaps of the skill.
- [x] 1.3 Registration · DEC-3 · small 4
  Files: `README.md` (cell, 47 skills, code-rules pointer), the orchestration row file, `CHANGELOG.md`.
  Done when: `make lint` green.
- [x] 1.4 Assets, caps · D-1 · DEC-7 · small 60
  Files: S`assets/contract-forms.md`, S`assets/examples.md`, T (`test_design_by_contract_caps`).
  Done when: T passes; examples match the spike report.

## 2. Catalogue and scaffold

- [x] 2.1 Cross-check reads the skill · DEC-4 · small 0
  Files: `tests/test_quality.py`: S`SKILL.md` joins `CATALOGUE_SOURCES`; `test_no_id_has_two_owners`.
  Lane: `make test`, still proving every `cosmic-python` entry. Done when: both pass.
- [x] 2.2 Pin · D-3 · DEC-6 · small 1
  Files: `pyproject.toml.tmpl`, `tests/test_project_setup_templates.py`.
  Done when: `test_icontract_pinned_without_hypothesis_plugin` passes.
- [x] 2.3 Scaffold probe, by the lead · D-3 · small 0
  Files: `evidence/scaffold-probe.md`: `scaffold.sh --target $(mktemp -d)`, `make install check-all`.
  Done when: exit 0 recorded (S6).
- [x] 2.4 Guard on a port contract · DEC-1 · small 0
  Files: `tests/test_check_test_integrity.py`: S5, `@ensure` over `@abc.abstractmethod` in `adapters/`.
  Lane: `make test`, still proving K5. Done when: exit 1, and 0 with a decision line.

## 3. Neighbours

- [x] 3.1 `cosmic-python` pointer · D-4 · DEC-3 · small 1
  Files: its `SKILL.md`. Done when: prose 67 bytes lower.
- [x] 3.2 `invariants.md` · D-4 · DEC-8 · small 6
  Done when: `epic-planning` prose not higher.
- [x] 3.3 Template, item 10 · D-5 · DEC-8 · small 4
  Files: `project-setup`'s `templates/design.md`, `clarity-gate-checklist.md`, T (`test_invariants_columns`); `make bundles`.
  Done when: T and `make lint` pass.
- [x] 3.4 Review regions · D-4 · DEC-10 · small 4
  Files: `meaningfy-code-review/SKILL.md`, `tests/features/agents/code-reviewer.feature` (S8, S9 first).
  Done when: growth ≤ 400 bytes; `make lint` green.
- [x] 3.5 Brief line · D-6 · DEC-3 · small 1
  Files: `builder-brief.md`. Done when: `make test` green.

## 4. Paid runs

- [ ] 4.1 Trigger set and run · D-7 · small 0 · show the owner before starting
  Files: `tests/evals/triggers/design-by-contract.json`, `evidence/trigger-run.md`.
  Done when: no query names the skill; the pass line of `tests/evals/README.md` holds.
- [ ] 4.2 Lens scenario · D-7 · small 0
  Files: M`scenario.yaml`, M`limits.yaml`, M`score`. Done when: the loader accepts M; the prompt names no defect.
- [ ] 4.3 Lens input · D-7 · small 0
  Files: M`expected.md`, M`input/orders/models/order.py`, M`input/AGENTS.md`.
  Done when: `score` gives 0 on the bare input.
- [ ] 4.4 Lens run · D-7 · small 0 · show the owner before starting
  Done when: score 1 in `evidence/scenario-runs.jsonl`.

## Roadmap

Stage 1: 1.2 to 1.4 (riskiest: 1.2). Stage 2: 2.1 to 2.4. Stage 3: 3.1 to 3.5, merged into
stage 2 when the count allows. Stage 4: 4.1 to 4.4. Rebase: `pyproject.toml.tmpl` with `strict-typing`,
whichever lands second; `test_quality.py` after `integrity-guard`; `rules-to-checks` follows us.

## Verification

`make validate` green; `openspec validate contracts-in-code --strict`; 4.1 and 4.4 pass.
