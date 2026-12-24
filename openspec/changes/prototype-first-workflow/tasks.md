> Derives from: `proposal.md` (EPIC prototype-first-workflow)

## 1. Baseline

- [ ] 1.1 Record the case and run the baseline · DEC-6
  Files: `evidence/case.md`, `evidence/baseline.md`
  Steps: write an invented story that names no class or field and states one need about users or access, with the fixed answers and two example cases with a value for every fact the story names; commit; run it in a fresh headless session on the catalogue of `develop` as delivery starts, as `development-styles`' `evidence/baseline.md` did, with writing allowed in a scratch repository scaffolded at the Standard tier.
  Keep: no skill file is edited. Done when: the three measures of the EPIC are recorded; if no element lacks a source, the stated need is recorded and no term was asked one by one, stop and ask the developer to close the EPIC.

## 2. The check

- [ ] 2.1 Add the draft trace check, test first · D-2 · D-3 · DEC-3 · small 110
  Files: `skills/product-discovery/scripts/check_draft_trace.py`, `tests/test_draft_trace.py`
  Steps: write the INV-1 property and one example per exit code and per exemption (`id` identifier, a second identifier that fails, `--base`, an added slot use, external import), see them fail; write the script.
  Keep: `prepare_model.py` unchanged. Done when: `tests/test_draft_trace.py` passes in `make test`.

## 3. The step

- [ ] 3.1 Add the drafting step to discovery · D-1 · D-4 · DEC-1 · DEC-2 · DEC-4
  Files: `skills/product-discovery/SKILL.md`, `skills/product-discovery/assets/prototype-seed.md`, `tests/manual/product-discovery.feature`
  Steps: append the scenarios of `evidence/draft.feature`; read the skill as `one-session-discovery` left it; add the step, keeping its one round; let "No model or no example instances" point to the step; add the seed sections; run `make bundles` and `make skill-inventory`.
  Keep: "The prototype invents nothing", the screen loop, the fate question. Done when: `make lint` is green and each requirement of the spec delta has a sentence in the skill.
- [ ] 3.2 State the drafting allowance in the modelling skill · DEC-4 · DEC-5 · small 6
  Files: `skills/conceptual-modelling/SKILL.md`
  Steps: in the elicit step and its hand-over row, say that in product discovery a model may be drafted from the narrative and stays a draft until the developer confirms its definitions; cite `product-discovery`.
  Keep: the validation section and the modelling shape. Done when: `make lint` is green.
- [ ] 3.3 Tell the user · DEC-2
  Files: `docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc`, `CHANGELOG.md`
  Steps: one short paragraph on what the person says and sees; one line under Unreleased.
  Keep: the page's structure. Done when: `make build-docs` is green.

## 4. Proof

- [ ] 4.1 Run the case on the changed skills · DEC-6
  Files: `evidence/trial.md`
  Steps: rerun `evidence/case.md` unchanged with the branch's plugins; record the three measures beside the baseline; run the draft trace check on the drafted model; the owner runs the manual scenarios of `evidence/draft.feature`.
  Keep: the case as committed. Done when: no element lacks a source, the stated need is recorded, no term was asked one by one, and `make validate` is green.

## Roadmap

- [ ] 1.1
- [ ] 2.1
- [ ] 3.1
- [ ] 3.2
- [ ] 3.3
- [ ] 4.1

## Verification

`make validate` green, and `evidence/trial.md` beside `evidence/baseline.md` on the same case.
