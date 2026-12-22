> Derives from: the EPIC `commercial-portfolio` (`proposal.md`), DEC-1 to DEC-15; the how is in `design.md`. Four stages, each one pull request into develop; stage 0 is the owner's, no PR. The stage 1 drift note and the delivery decisions are in `evidence/decisions-log.md`.

## 0. Owner inputs (no PR)

- [x] 0.1 The owner answered Q-1 to Q-6 on 2026-12-05 (`inputs/planning-2026-12-05.md`); re-shapes logged as DEC-12 to DEC-14.
- [ ] 0.2 The owner supplies the Luxembourg SME package or says when: `<LUX-SME PACKAGE: OPEN, owner supplies>` (D-9). Blocks stage 4 only.

## 1. Rules, template, protocol (PR 1)

- [x] 1.1 The failure case of `proposal-writing` on "a proposal for a life-sciences client, package <name>", in `evidence/failure-case.md`; the acceptance test of 2.2 (D-4).
- [x] 1.2 `semantic-consulting-coach/assets/offering-template.md`, twelve fields, placeholders only (D-1). Spec: "one light template".
- [x] 1.3 `semantic-consulting-coach/references/commercial-offerings.md`: the seven steps, the reader's error rows, the citing rule, ≤ 3 KB (D-1, Algorithm). Spec: "work from a package document", "names its source".
- [x] 1.4 `tests/test_no_package_facts.py` test-first (D-8, INV-1, INV-2), with regression cases and one allowed case; `xfail` "commercial-portfolio, until 3.1" (D-11 #1, #6); the INV-2 half passes at once.
- [x] 1.5 Document 1 `offering-current.md` drafted in the scratchpad from the D-2 "package" passages, MISSING for unsourced fields (D-7), handed to the owner on 2026-12-14; never committed.
- [x] 1.6 Checkpoint C-1 (the D-2 split, Q-4): document 1 placed; recorded in `inputs/c1-document-1-placed-2026-12-14.md` (D-12).
- [x] 1.7 `tests/features/commercial-portfolio.feature`: `@manual` scenarios for INV-3, the three Algorithm examples and the stage 4 runs (D-9); the owner signs off the scenarios before stage 4.

## 2. The three skills read a package (PR 2; starts after C-1; no order with R2, DEC-12)

- [x] 2.1 Coach: `engagement-lifecycle.md` keeps only the general side of D-2; `engagement-model.md` rewritten for "the paid decision stage of the package in hand"; `SKILL.md` pointers to `commercial-offerings.md` and the template (D-1). Spec: engagement-model req 5.
- [x] 2.2 `proposal-writing` per D-3, D-4: description, body, Quick Start, both templates, `scope-boundary-checklist.md`; names `semantic-consulting-coach`, no link (D-1); CHK-91 follows (RISK-7). Spec: "A proposal for a named package", "A package without a price".
- [x] 2.3 `decision-package`: description, R6, boundary per D-5; names the coach, no link (D-1).
- [x] 2.4 Probes per D-8 and `inputs/attack-2026-12-05.md` #9: line 9 retargeted; a positive and a near-miss for each of 2.2 and 2.3.
- [x] 2.5 `agents/proposal-writer.md`: the coach in Skills, the package document in Input, refuse "a price other than the package document's" (DEC-14); `proposal-writer.feature` follows (D-11 #3).
- [x] 2.6 The `xfail` of 1.4 kept; the `offer-ladder` tag retired (D-8); `skill-budget.yaml` reason; `make skill-inventory`, `make bundles`, `make lint` green.

## 3. Citers, specs, docs (PR 3)

- [x] 3.1 The citers of `engagement-lifecycle.md` and the Proof of Value mentions under `skills/`, `docs/`, `use-cases/`, `agents/`: each restated package fact a pointer; `pipelines.yaml` loses its durations (D-7); the `xfail` of 1.4 removed; regression strings synthetic; R2's files only ladder-pointer lines (DEC-12); `prose_budget` offset in the same PR.
- [x] 3.2 `docs/practice/ai-sales/` services index, `semantic-layer-services.md`, runbook: point to the general rules and the template (D-1).
- [x] 3.3 The spec deltas `engagement-model` and `sales-method-ownership` (D-6) re-checked against the swept files (DEC-12); `openspec validate commercial-portfolio --strict` green; follow-up for `openspec/specs/build-lifecycle/spec.md:34` (D-11).
- [x] 3.4 Offer catalogue to portfolio index (D-10, DEC-13): `offer-catalogue.example.md`, `configuration.md`, `docs/environment/sales-agent.md` and every other reader of the ranges; unattended runs raise a decision card (D-11 #4, #10); `selling-method.md` is R2's, not edited (RISK-8). Spec: "The offer catalogue indexes the portfolio".
- [x] 3.5 CHANGELOG line for the installer; Quick Start worked example in `commercial-offerings.md` (D-1).
- [x] 3.6 Reword what the shallow depth feeds · D-6 · #603 · small 0
  Files: `docs/practice/ai-coding/build-lifecycle.md`: the first item of the PROJECT tier.
  Steps: use the delta's words, "the paid decision stage of the package in hand", for what the shallow depth feeds and what the deep depth is handed off from.
  Keep: the diagram's `REQ` node (it names no package's stage); the `engagement-lifecycle.md` citation; `openspec/specs/` (changes at archive, which closes #603).
  Done when: that item does not contain "Proof of Value".
- [x] 3.7 Take the price from the package document in the selling method and the `offer` phase (assumed) · D-10 · DEC-13 · DEC-14 · small 8
  Files: `skills/sales-conversations/references/selling-method.md`; `skills/sales-operations/assets/workflows/sales.workflow.json`.
  Steps: replace passages 1 to 6 of `inputs/price-texts-2026-12-22.md`; `make bundles`.
  Keep: "never discount"; the phase's `enter`, `loads` and SoW criterion; the prose budget.
  Done when: the texts are in; "approved ranges", "approved price ranges" and "no estimate behind it" are gone; the navigator tests pass.
- [x] 3.8 Name the package's paid stage, not the Proof of Value, as what the coach proposes (assumed) · D-6 · DEC-6 · small 6
  Files: `presales-discovery.md`, `question-bank.md`, `semantic-consulting-domain.md` in `skills/semantic-consulting-coach/references/`.
  Steps: replace passages 24 to 27 of `inputs/price-texts-2026-12-22.md`; `make bundles`.
  Keep: the free→paid boundary and the questions' intent.
  Done when: none of the three contains "Proof of Value" or "Decision Package". Spec: "A file presents one package as the offer".
- [x] 3.9 Correct who owns the price and the ladder in `sales-qualification` (assumed) · D-6 · D-10 · small 6
  Files: `SKILL.md`, `references/value-equation.md`, `references/five-ps.md` in `skills/sales-qualification/`.
  Steps: replace passages 7 to 12 of `inputs/price-texts-2026-12-22.md`; `make bundles`.
  Keep: guarantees and bonuses *ask first*.
  Done when: the texts are in, and none of the three contains "discovery workshop".
- [x] 3.12 The same in the other sales skills (assumed) · D-6 · D-10 · small 4
  Files: `skills/sales-conversations/SKILL.md`, `skills/sales-pipeline-custody/SKILL.md`, `skills/sales-accounts/references/customer-success.md`.
  Steps: replace passages 13 to 16 of the same file; `make bundles`.
  Keep: the Odoo tags and pipeline stages (No-go); the prose budget of `sales-conversations`.
  Done when: no file under `skills/sales-*` gives the price to `estimation`, or the ladder to `engagement-lifecycle` or `sales-pipeline-custody`.
- [x] 3.10 Let the proposal writer and the lifecycle follow the document's price (assumed) · D-3 · D-10 · DEC-6 · small 8
  Files: `agents/proposal-writer.md`, `tests/features/agents/proposal-writer.feature`, `skills/semantic-consulting-coach/references/engagement-lifecycle.md`.
  Steps: feature first, then passages 17 to 23 of `inputs/price-texts-2026-12-22.md`: an estimate comes back only in D-3's three cases, and no price is refused for being below it; `make bundles`.
  Keep: the agent's other refusals; the safeguards.
  Done when: the texts are in, and the feature quotes a document price below our estimate as the document states it.
- [ ] 3.11 Record the failure case, then the CHANGELOG line · D-8 · D-10 · small 0
  Files: `tests/features/commercial-portfolio.feature`; `evidence/failure-case-price-source.md`; `CHANGELOG.md`.
  Steps: add the two `@manual` scenarios of `inputs/price-texts-2026-12-22.md`; before 3.7, run the first with `proposal-writer` and `selling-method.md` as they are; record the prompt, the output and the expected output; repeat after 3.12; add the installer's line.
  Done when: the file holds both runs and the second ends as the scenario is written. If the first run does not fail, record that and cite the contradicting texts.

## 4. Two packages hold (PR 4; waits on 0.2)

- [ ] 4.1 Run `proposal-writing` with document 1, then with the Luxembourg SME package · D-9 · INV-3
  Files: `evidence/acceptance.md`.
  Steps: check that both documents state price, what is included and terms; one missing: ask the owner and stop, the task stays open (RISK-9). Run both; then the four refusal scenarios of `tests/features/commercial-portfolio.feature` (terms, price, free deliverable, unknown place) on a placeholder package.
  Keep: D-9's record rule: "document 1" and "document 2", never a package's name, date or content; drafts stay in the scratchpad.
  Done when: both packages gave a full draft with every commercial fact cited, and each refusal scenario ended as it is written: six passes recorded. A refusal of a real package, or any fail, leaves the task open.
- [ ] 4.2 Run `decision-package` with and without a decision deliverable · D-5 · D-9
  Files: `evidence/acceptance.md`.
  Steps: run document 1 (it names a deliverable); then document 2 if it names none, else a placeholder package.
  Done when: the first run produces the deliverable, the second declines, both recorded as passes under D-9's rule.
- [ ] 4.3 Propose template field changes from 4.1 and 4.2 · D-1 · RISK-5
  Files: `offering-template.md` and `commercial-offerings.md` (step 5, if a required field changes) of the coach; `tests/test_no_package_facts.py` (if the number of fields changes).
  Steps: list each field that did not fit; propose the change to the owner; apply what is approved; `make bundles`.
  Done when: the owner approved each change, or the record says none is needed.
- [ ] 4.4 Acceptance demo to the owner · D-9
  Files: `evidence/acceptance.md`; `handover.md`.
  Steps: show the runs; `make validate`; hand-over note, with the open todos below.
  Done when: the owner's verdict is in `evidence/acceptance.md`.

## Open todos

DEFERRED 2026-12-22 by owner decision: the `none_yet` opponent placeholders stay in this EPIC, outside stages 3 and 4. Resumes when the owner asks for opponents (assumed). Each todo: name the phase's opponent in place of `none_yet`. Until all are done, this change is not archived (RISK-10).

In `skills/sales-operations/assets/workflows/sales.workflow.json`:

- [ ] OT-1 phase `research`
- [ ] OT-2 phase `meet`
- [ ] OT-3 phase `offer`
- [ ] OT-4 phase `pipeline`

In `skills/contract-practice/assets/workflows/contract.workflow.json`:

- [ ] OT-5 phase `intake`
- [ ] OT-6 phase `draft`
- [ ] OT-7 phase `align`
- [ ] OT-8 phase `review`
- [ ] OT-9 phase `negotiate`
- [ ] OT-10 phase `sign`
- [ ] OT-11 phase `harvest`

## Roadmap

- [x] 0.1 · [ ] 0.2
- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7
- [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6
- [x] 3.1 · [x] 3.2 · [x] 3.3 · [x] 3.4 · [x] 3.5 · [ ] 3.6 · [ ] 3.7 · [ ] 3.8 · [ ] 3.9 · [ ] 3.10 · [ ] 3.11 · [ ] 3.12
- [ ] 4.1 · [ ] 4.2 · [ ] 4.3 · [ ] 4.4

3.6 to 3.12 need nothing from the owner's package and go in one pull request: the first run of 3.11, then 3.6 to 3.10 and 3.12 (no shared file), then the rest of 3.11; `make lint` after each. Stage 4 runs in order, after them and 0.2.

## Verification

`make validate` (INV-1, INV-2) and `openspec validate --strict` per PR; 4.1's six passes prove INV-3; the clarity gate ≥ 9/10 on this pair before 3.6.
