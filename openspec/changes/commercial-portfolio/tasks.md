> Derives from: the EPIC `commercial-portfolio` (`proposal.md`), DEC-1 to DEC-14; the how is in `design.md`. Four stages, each one pull request into develop; stage 0 is the owner's, no PR. The stage 1 drift note and the delivery decisions are in `evidence/decisions-log.md`.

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
- [ ] 3.6 Reword what the shallow depth feeds · D-6 · #603 · small 0
  Files: `docs/practice/ai-coding/build-lifecycle.md` (lines 37, 102).
  Steps: apply the delta `specs/build-lifecycle/spec.md`; `make lint`.
  Keep: the `engagement-lifecycle.md` citation; `openspec/specs/`.
  Done when: the doc names no package's stage as what the shallow depth feeds.

## 4. Two packages hold (PR 4; waits on 0.2)

- [ ] 4.1 Run `proposal-writing` with document 1, then with the Luxembourg SME package; record per run the fields present or missing, the cited sources and the verdict in `evidence/acceptance.md`, no package content (D-9). Scenarios: all of `commercial-portfolio`, the `@manual` scenarios of 1.7 (INV-3).
- [ ] 4.2 Run `decision-package` against document 1 (it names the Decision Package) and against a package that names no decision deliverable: the Luxembourg package if it names none, otherwise a placeholder package built from the template and kept in the scratchpad (D-5, D-9); record the verdicts.
- [ ] 4.3 Propose template field changes from 4.1 and 4.2; the owner approves; update `offering-template.md` (D-1; RISK-5).
- [ ] 4.4 Acceptance demo to the owner; `make validate` green; hand-over note (D-9).

## Roadmap

- [x] 0.1 · [ ] 0.2
- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7
- [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6
- [x] 3.1 · [x] 3.2 · [x] 3.3 · [x] 3.4 · [x] 3.5 · [ ] 3.6
- [ ] 4.1 · [ ] 4.2 · [ ] 4.3 · [ ] 4.4

1.2 to 1.4 and 1.7 can run in parallel; 1.5 needs D-2 only. Stage 3 may start in parallel with 2.2 and 2.3 once 2.1 lands.

## Verification

`make validate` green per PR (the no-package-facts test for INV-1, INV-2; probes; links; inventory; bundles); `openspec validate --strict` per PR; stage 4's recorded runs prove the scenarios of 1.7 and INV-3; the clarity gate ≥ 9/10 on this pair before stage 1.
