> Derives from: `proposal.md` (EPIC prototype-first-workflow)

## 1. Baseline

- [x] 1.1 Record the case and run the baseline on 5.2.0 · DEC-6
  Files: `openspec/changes/prototype-first-workflow/evidence/case.md`, `openspec/changes/prototype-first-workflow/evidence/baseline.md`
  Steps: write an invented story that names no class or field and states one need about users or access, with the fixed answers, two example cases with a value for every fact the story names, and one correction to the model; commit; run it in a fresh headless session with the released 5.2.0 bundles only (installed plugins off), writing allowed in a scratch repository scaffolded at the Standard tier.
  Keep: no skill file is edited. Done when: the measures of the EPIC are recorded; if 5.2.0 showed a generated diagram for correction, invented no element, recorded the stated need and asked no term one by one, stop and ask the developer to close the EPIC.

## 2. The check

- [x] 2.1 Add the draft trace check, test first · D-2 · D-3 · DEC-3 · small 110
  Files: `skills/product-discovery/scripts/check_draft_trace.py`, `tests/test_draft_trace.py`
  Steps: write the INV-1 property and one example per exit code and per exemption (`id` identifier, a second identifier that fails, `--base`, an added slot use, external import), see them fail; write the script.
  Keep: `prepare_model.py` unchanged. Done when: `tests/test_draft_trace.py` passes in `make test`.

## 3. The step

- [x] 3.1 Add the manual scenarios · DEC-2 · small 40
  Files: `tests/manual/product-discovery.feature`
  Steps: rebase on what `one-session-discovery` and, if landed, `static-page-medium` left; append the scenarios of `evidence/draft.feature`.
  Keep: every existing scenario. Done when: every scenario of the draft is in the file.
- [x] 3.2 Add the drafting step to discovery · D-1 · D-4 · D-5 · DEC-1 · DEC-2 · DEC-4
  Files: `skills/product-discovery/SKILL.md`, `skills/product-discovery/references/draft.md`, `skills/product-discovery/assets/prototype-seed.md`
  Steps: read the skill as it stands; write `references/draft.md` (D-4, D-5); add the pointer and let "No model or no example instances" lead to it; add the seed sections; run `make bundles` and `make skill-inventory`.
  Keep: one question round, nothing written before the go, "The prototype invents nothing", the screen loop, the fate question; `SKILL.md` grows by at most 400 bytes. Done when: `make lint` is green and each requirement of the spec delta has a sentence in the skill or its reference.
- [x] 3.3 State the drafting allowance in the modelling skill · DEC-4 · DEC-5 · small 6
  Files: `skills/conceptual-modelling/SKILL.md`
  Steps: in the elicit step and its hand-over row, say that in product discovery a model may be drafted from the narrative, corrected on its diagram, and stays a draft until the developer confirms its definitions; cite `product-discovery`.
  Keep: the validation section and the modelling shape. Done when: `make lint` is green.
- [x] 3.4 Tell the user · DEC-2
  Files: `docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc`, `CHANGELOG.md`
  Steps: one short paragraph on what the person says, sees and can correct; one line under Unreleased.
  Keep: the page's structure. Done when: `make build-docs` is green.

## 4. Proof

- [x] 4.1 Run the case on the changed skills · DEC-6
  Files: `openspec/changes/prototype-first-workflow/evidence/trial.md`
  Steps: rerun `evidence/case.md` unchanged with the branch's bundles; record the measures beside the baseline; run the check on the drafted model; the owner runs the scenarios of `evidence/draft.feature`, reading the diagram where they work.
  Keep: the case as committed. Done when: no element lacks a source, the stated need is recorded, no term was asked one by one, the diagram showed the correction, and `make validate` is green.

## Roadmap

- [x] 1.1
- [x] 2.1
- [x] 3.1
- [x] 3.2
- [x] 3.3
- [x] 3.4
- [x] 4.1

## Open todos

- After the fact, the owner: run the scenarios of `evidence/draft.feature`, reading the diagram where they work.

## Verification

`make validate` green, and `evidence/trial.md` beside `evidence/baseline.md` on the same case.
