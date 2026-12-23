> Derives from: the EPIC `commercial-portfolio` (`proposal.md`), DEC-1 to DEC-16; the how is in `design.md`. Five stages, each one pull request into develop, the fifth a fix stage (D-20); stage 0 is the owner's, no PR. The stage 1 drift note and the delivery decisions are in `evidence/decisions-log.md`.

## 0. Owner inputs (no PR)

- [x] 0.1 The owner answered Q-1 to Q-6 on 2026-12-05 (`inputs/planning-2026-12-05.md`); re-shapes logged as DEC-12 to DEC-14.
- [x] 0.2 Not needed: the owner, 2026-12-22 (DEC-16): the actual portfolio is not part of the skills; no real package is an input of this change.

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
- [x] 3.11 Record the failure case, then the CHANGELOG line · D-8 · D-10 · small 0
  Files: `tests/features/commercial-portfolio.feature`; `evidence/failure-case-price-source.md`; `CHANGELOG.md`.
  Steps: add the two `@manual` scenarios of `inputs/price-texts-2026-12-22.md`; before 3.7, run the first with `proposal-writer` and `selling-method.md` as they are; record the prompt, the output and the expected output; repeat after 3.12; add the installer's line.
  Done when: the file holds both runs and the second ends as the scenario is written. If the first run does not fail, record that and cite the contradicting texts.

## 4. Configured on install; two packages hold (PR 4)

- [x] 4.5 The place of the packages comes from the installation · D-12 · DEC-16
  Files: `skills/semantic-consulting-coach/references/commercial-offerings.md` (step 2 and the *When it goes wrong* row); `tests/features/commercial-portfolio.feature`; `docs/environment/sales-agent.md` and the set-up page of each bundle that ships one of the three skills; `specs/commercial-portfolio/spec.md` (the scenario is written); `CHANGELOG.md`.
  Failure case: a session with a filled offer catalogue asks the user where the packages live.
  Steps: add the `@manual` scenario "The installation names where the packages live" and run it on the text as it is, recording the output; rewrite step 2 in D-12's order; say on each set-up page that no package ships with the skills and that the offer catalogue is written after installing; run the scenario again; `make bundles`.
  Done when: the second run takes the place from the catalogue and asks nothing; `make validate` is green.
- [ ] 4.1 Run `proposal-writing` with placeholder A, then with placeholder B · D-9 · INV-3
  Files: `evidence/acceptance.md`.
  Steps: build the placeholder packages of D-9 in the scratchpad. Run both; then the four refusal scenarios of `tests/features/commercial-portfolio.feature` (terms, price, free deliverable, unknown place) on the third.
  Keep: D-9's record rule; nothing of a placeholder package is committed.
  Done when: both packages gave a full draft with every commercial fact cited, and each refusal scenario ended as it is written: six passes recorded. Any fail leaves the task open.
- [ ] 4.2 Run `decision-package` with and without a decision deliverable · D-5 · D-9
  Files: `evidence/acceptance.md`.
  Steps: run placeholder A (it names a deliverable), then placeholder B (it names none).
  Done when: the first run produces the deliverable, the second declines, both recorded as passes under D-9's rule.
- [x] 4.3 Propose template field changes from 4.1 and 4.2 · D-1 · RISK-5
  Files: `offering-template.md` and `commercial-offerings.md` (step 5, if a required field changes) of the coach; `tests/test_no_package_facts.py` (if the number of fields changes).
  Steps: list each field that did not fit; propose the change to the owner; apply what is approved; `make bundles`.
  Done when: the owner approved each change, or the record says none is needed.
- [ ] 4.4 Acceptance demo to the owner · D-9
  Files: `evidence/acceptance.md`; `handover.md`.
  Steps: show the runs; `make validate`; hand-over note, with the open todos below.
  Done when: the owner's verdict is in `evidence/acceptance.md`.

## 5. Fix stage (PR 5)

The owner rejected the stage 4 result (D-20). The pass rules of 4.1, 4.2 and D-9 are unchanged.

- [x] 5.1 Record the failure cases and find why the written rules did not hold · D-20 · D-8 · INV-3 · D-5
  Files: `evidence/failure-case-stage5.md`.
  Steps: rebuild the round 4 harness outside `/tmp` (packages, catalogue and configuration from the session transcripts; `run3.sh`, the same prompts). Read the failing outputs and their tool calls. Confirm or reject, one hypothesis at a time: (H1) `decision-package` did not find the document because reading-protocol step 2 does not say how to reach the configuration, which only `proposal-writing` says; (H2) its stop rule stands under *Rules*, after the workflow, and the request's "mark a lacking input as an assumption" was applied to the package document; (H3) no step re-reads the proposal draft for citations, so free sentences beside a sourced block, and text revised after the reader step, stay uncited.
  Keep: D-9's record rule; no skill text changes.
  Done when: the file holds the failing case of each behaviour on the current text, and for H1 to H3 a verdict with the run or transcript line that shows it.
- [x] 5.2 `decision-package` passes a package gate before it produces anything · D-5 · D-12
  Files: `skills/semantic-consulting-coach/references/commercial-offerings.md` (step 2); `skills/decision-package/SKILL.md`; `skills/proposal-writing/SKILL.md` (step 2); `tests/features/commercial-portfolio.feature`; `CHANGELOG.md`.
  Steps: add the `@manual` scenario "The package document is never assumed" first; 5.1's run is its failure. Then, as far as 5.1 confirms H1 and H2: move the sentence on finding the catalogue from `proposal-writing` to step 2; make the first workflow step of `decision-package` a gate that states the document read and the deliverable it names before the template is opened, and says the document is never an input to assume, whatever the request asks; start the Quick Start from that gate; `make bundles`.
  Keep: the five parts; the description; the protocol in one file.
  Done when: one headless run on B declines after reading its document, one on A produces the deliverable, and `make lint` is green.
- [ ] 5.3 A cite pass closes the proposal, after the last revision · INV-3
  Files: `skills/semantic-consulting-coach/references/commercial-offerings.md` (step 7); `skills/proposal-writing/SKILL.md` (a last step, after the reader); `CHANGELOG.md`.
  Steps: scenario "Every commercial fact in a proposal names its source", failing per 5.1. As far as 5.1 confirms H3: after the reader's revisions, go through the draft sentence by sentence; each sentence, line or cell that states a stage, price, duration, term, perk or count gets its own source or is removed; state the result in one line under the draft, outside it. If 5.1 rejects H3, plan from the cause it found and record a `D-n`; `make bundles`.
  Keep: the templates' source slots; no script and no new key; added text as short as it can be.
  Done when: one headless run on B and the terms-missing run have no uncited fact, and `make lint` is green.
- [ ] 5.4 Re-run stage 4, counted by a second reader · D-9 · D-18
  Files: `evidence/acceptance.md`; `tasks.md`.
  Steps: on the fixed text, all of 4.1's runs (proposal B three times) and both runs of 4.2; a reader who built neither fix counts them by round 3's definitions; record as round 5.
  Keep: D-9's record rule; the earlier rounds as written. At most two fix rounds, then stop and ask the owner.
  Done when: round 5 is recorded; 4.1 and 4.2 are ticked only if their done-when holds.
- [ ] 5.5 The owner's verdict on the re-run · D-9
  Files: `evidence/acceptance.md`; `handover.md`.
  Steps: update *Acceptance demo (4.4)*; show the runs; `make validate`.
  Done when: the owner's verdict is in `evidence/acceptance.md`, and 4.4 is ticked with this task on an accept.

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

- [x] 0.1 · [x] 0.2
- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7
- [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6
- [x] 3.1 · [x] 3.2 · [x] 3.3 · [x] 3.4 · [x] 3.5 · [x] 3.6 · [x] 3.7 · [x] 3.8 · [x] 3.9 · [x] 3.10 · [x] 3.11 · [x] 3.12
- [x] 4.5 · [ ] 4.1 · [ ] 4.2 · [x] 4.3 · [ ] 4.4
- [x] 5.1 · [x] 5.2 · [ ] 5.3 · [ ] 5.4 · [ ] 5.5

3.6 to 3.12 went in one pull request. Stage 4 ran 4.5 first. Stage 5 runs in order; 4.1, 4.2 and 4.4 close through 5.4 and 5.5.

## Verification

`make validate` (INV-1, INV-2) and `openspec validate --strict` per PR; 4.1's six passes prove INV-3; the clarity gate ≥ 9/10 on this pair before 3.6.
