> Derives from: the EPIC [`proposal.md`](proposal.md) (`commercial-portfolio`), DEC-1 to DEC-14; the how is in [`design.md`](design.md).

<!-- PLAN (tasks half), derived 2026-12-05. Gate run 1 failed (8.5/10); its gaps fixed. Four stages,
     each one pull request into develop. Stage 0 is the owner's, no PR. OPEN: only the Luxembourg
     SME package (0.2). -->

## Drift note, 2026-12-14 (start of stage 1, `develop` `146fcf09`, release 4.0.0)

The PLAN was checked against today's tree. Nothing moves a boundary or a decision; the corrections
below are references only, and each task keeps its meaning.

| PLAN reference | Today | Effect |
|---|---|---|
| `proposal-writing/SKILL.md:27` ("the 11-day fixed frame") | holds (the figure is on line 28) | none |
| `proposal-writing/SKILL.md:86` (price traced to `estimation`) | now line 91 | 2.2 edits that row |
| `pipelines.yaml:35,77` and 36, 78, 86 | the file is `skills/sales-pipeline-custody/assets/pipelines.yaml` (never under `sales-operations`); the lines hold | 1.4, 3.1 use that path |
| `scope-boundary-checklist.md:31,38` | hold | none |
| `sales-operations/templates/weekly-review.md:77` | `skills/sales-operations/assets/templates/weekly-review.md` | 3.4 uses that path |
| 35 citers of `engagement-lifecycle.md` | 31 files across `skills`, `docs`, `use-cases`, `agents`, `tests` | 3.1's list is the grep at stage 3 start |
| RISK-7 | `generic-task-test-profiles` landed and is archived (2026-12-13) | 2.2 builds on it, no rebase; see below |
| 4.0.0 retirements | nothing the PLAN names was retired or renamed | none |

What `generic-task-test-profiles` changes for 2.2 and CHK-91: `proposal-writing/SKILL.md` gained a
`## Review profile` section (lines 93 to 103: the sceptical buyer, one Attacks bullet) and a
reader step, and `tests/test_generic_task_profiles.py` pins that section, the role name
`sceptical[\s-]buyer` and the `exists` rows of `generic-writing.md`. 2.2 keeps the section and its
shape. CHK-91's text ("in, out, fixed frame, handover") lives in `test-strategy/references/inventory.md:104`
and is named by two rows of `generic-writing.md` (lines 17, 41), which carry no frame wording; the
"fixed frame applies only where the package states one" edit is in `inventory.md` and the checklist.
The `ownership.yaml` tag `offer-ladder` is still at line 43.

D-8 amended in 1.4: the duration rule drops bare `stage` and `tier` from its word set. Run on the
tree they flagged a CRM stage's cadence (`sales-pipeline-custody/SKILL.md:119`) and an alert tier
(`service-reliability/assets/templates/alert-rule.yml:18`), neither a package fact; both stay as
allowed cases and no allow-list was added. After the stage 1 review widened the number words, unit
forms and currencies, eleven hits remain, all package facts: the three of `engagement-lifecycle.md`
(32, 33, 43), the five of `sales-pipeline-custody/assets/pipelines.yaml` (35, 36, 77, 78, 86),
`proposal-writing/SKILL.md` 25 and 28, and `estimation/SKILL.md:33` (the "11 person-days" worked
example, which 2.2 and 3.1 turn into a placeholder figure; `estimation` is not otherwise edited). The marker is `xfail(strict=True)`, so 3.1 must remove it.

1.7: on `develop` (`44d84334`) scenario sign-off still stands, marked provisional; its retirement is
in `review-restructure`, not merged. The feature file keeps "the owner signs off before stage 4"
and says what applies if the rule is retired by then.

## 0. Owner inputs (no PR)

- [x] 0.1 The owner answered Q-1 to Q-6 on 2026-12-05 (`inputs/planning-2026-12-05.md`); re-shapes logged as DEC-12 to DEC-14 in `proposal.md`.
- [ ] 0.2 The owner supplies the Luxembourg SME package or says when: `<LUX-SME PACKAGE: OPEN, owner supplies>` ([D-9](design.md#d-9)). Blocks stage 4 only.

## 1. Rules, template, protocol (PR 1)

- [x] 1.1 Record the failure case: run `proposal-writing` on "a proposal for a life-sciences client, package <name>" on `develop`; save the output's package claims in `evidence/failure-case.md`. It is the acceptance test of 2.2 (failure-first; [D-4](design.md#d-4)).
- [x] 1.2 Write `semantic-consulting-coach/assets/offering-template.md`, twelve fields, placeholders only ([D-1](design.md#d-1)). Spec: commercial-portfolio, "one light template".
- [x] 1.3 Write `semantic-consulting-coach/references/commercial-offerings.md` with the seven steps, the reader's error rows and the citing rule, ≤ 3 KB ([D-1](design.md#d-1), Algorithm). Spec: "work from a package document", "names its source".
- [x] 1.4 Write `tests/test_no_package_facts.py` test-first ([D-8](design.md#d-8), INV-1, INV-2): the word sets of D-8, with regression cases for "4–6 weeks, calendar-boxed", "the 11-day fixed frame" (`proposal-writing/SKILL.md:27`) and "1–2 day discovery workshop" (`pipelines.yaml:35,77`), plus one allowed case (a stage name alone); it fails on `develop` today, marked `xfail` with reason "commercial-portfolio, until 3.1" ([D-11](design.md#d-11) #1, #6); the INV-2 half passes at once.
- [x] 1.5 (drafted 2026-12-14, handed to the owner in the stage 1 report; scratchpad only) Draft document 1 `offering-current.md` in the scratchpad from the D-2 "package" passages, MISSING for unsourced fields ([D-7](design.md#d-7)); hand it to the owner; never commit it.
- [x] 1.6 Checkpoint C-1 (the [D-2](design.md#d-2) split is confirmed, Q-4): the owner confirms document 1 is placed; record the date and location class (not the URL) in `inputs/`. Recorded 2026-12-14 in `inputs/c1-document-1-placed-2026-12-14.md` (vault files; the placement date was not stated).
- [x] 1.7 Write `tests/features/commercial-portfolio.feature`: `@manual` scenarios for INV-3 (every commercial fact cites its source), the three Algorithm examples, and the stage 4 runs (two packages; a package with and one without a decision deliverable) ([D-9](design.md#d-9)); the owner signs off the scenarios before stage 4.

## 2. The three skills read a package (PR 2; starts after C-1; no order with R2, DEC-12)

- [x] 2.1 Coach: `engagement-lifecycle.md` keeps only the general side of [D-2](design.md#d-2) (`inputs/split-2026-12-05.md`); `engagement-model.md` keeps coaching, the Proof of Value parts rewritten as "the paid decision stage of the package in hand"; `SKILL.md` pointers (P-0005 form, inside the coach) to `commercial-offerings.md` and the template; boundary section updated ([D-1](design.md#d-1)). Spec: engagement-model req 5 (modified).
- [x] 2.2 `proposal-writing`: description, body (incl. `SKILL.md:86`), Quick Start, both templates, `references/scope-boundary-checklist.md:31,38` per [D-3](design.md#d-3), [D-4](design.md#d-4); names `semantic-consulting-coach` with when to load it, no link ([D-1](design.md#d-1)); the `test-strategy` row CHK-91 (`references/generic-writing.md`) follows; rebase on `generic-task-test-profiles` if it landed (RISK-7). The failure case of 1.1 now names the package's source or asks. Spec: "A proposal for a named package", "A package without a price".
- [x] 2.3 `decision-package`: description, R6, boundary per [D-5](design.md#d-5); names the coach, no link ([D-1](design.md#d-1)).
- [x] 2.4 Probes per [D-8](design.md#d-8) and `inputs/attack-2026-12-05.md` #9: retarget line 9; one positive and one near-miss for each of 2.2 and 2.3 in `tests/trigger_probes.yaml`.
- [x] 2.5 `agents/proposal-writer.md`: add `semantic-consulting-coach` to Skills (the reading protocol), "the package document (pasted or a path)" to Input, and refuse "a price other than the package document's" instead of "below the estimate" (DEC-14); update `tests/features/agents/proposal-writer.feature:33-34` ([D-11](design.md#d-11) #3).
- [x] 2.6 Keep the `xfail` of 1.4; retire the `offer-ladder` tag ([D-8](design.md#d-8)); `skill-budget.yaml` reason or removal; `make skill-inventory`, `make bundles`, `make lint` green.

## 3. Citers, specs, docs (PR 3)

- [ ] 3.1 Sweep the 35 citers of `engagement-lifecycle.md` and the Proof of Value mentions under `skills/`, `docs/`, `use-cases/`, `agents/`: each restated package fact becomes a pointer; `pipelines.yaml` keeps its stages and loses lines 35, 36, 77, 78, 86's durations ([D-7](design.md#d-7)); then remove the `xfail` of 1.4 (INV-1 passes). R2's files: only ladder-pointer lines, nothing of Voss or Hormozi (DEC-12). Todo from the stage 1 review: in `tests/test_no_package_facts.py` reword the regression strings that copy today's package facts ("4–6 weeks, calendar-boxed", "11-day fixed frame", "1–2 day discovery workshop") to synthetic figures once the facts leave `skills/`, so the public test holds none (keep their shape). Each edited skill measured with `prose_budget`; offset in the same PR.
- [ ] 3.2 `docs/practice/ai-sales/` services index, `semantic-layer-services.md`, runbook: point to the general rules and the template ([D-1](design.md#d-1)).
- [ ] 3.3 Re-check the spec deltas `specs/engagement-model/spec.md` and `specs/sales-method-ownership/spec.md` (written 2026-12-05, [D-6](design.md#d-6)) against the swept files, and rebase them if R2 archived first (DEC-12); `openspec validate commercial-portfolio --strict` green. Raise a follow-up issue for `openspec/specs/build-lifecycle/spec.md:34` (the Proof of Value as the company flow; [D-11](design.md#d-11)).
- [ ] 3.4 Offer catalogue to portfolio index ([D-10](design.md#d-10), DEC-13): `offer-catalogue.example.md` and `configuration.md` drop price ranges and name each offering's document and status; `docs/environment/sales-agent.md` follows; so do every other reader of the ranges: `sales-pipeline-custody/references/write-rules.md:36`, `routes.md:20`, `sales-operations/references/run-types.md:49`, `templates/weekly-review.md:77`, `tests/features/agents/sales-agent.feature:39`; unattended runs raise a decision card ([D-11](design.md#d-11) #4, #10). `sales-conversations/references/selling-method.md:44,65` is R2's: send it to R2 as a coordination item, do not edit (RISK-8). `sales-operations` has about 5 bytes left: offset in the same PR. Spec: "The offer catalogue indexes the portfolio".
- [ ] 3.5 CHANGELOG line for the installer; Quick Start worked example in `commercial-offerings.md` ([D-1](design.md#d-1)).

## 4. Two packages hold (PR 4; waits on 0.2)

- [ ] 4.1 Run `proposal-writing` with document 1, then with the Luxembourg SME package; record per run the fields present or missing, the cited sources and the verdict in `evidence/acceptance.md`, no package content ([D-9](design.md#d-9)). Scenarios: all of `commercial-portfolio`, the `@manual` scenarios of 1.7 (INV-3).
- [ ] 4.2 Run `decision-package` against document 1 (it names the Decision Package) and against a package that names no decision deliverable: the Luxembourg package if it names none, otherwise a placeholder package built from the template and kept in the scratchpad ([D-5](design.md#d-5), [D-9](design.md#d-9)); record the verdicts.
- [ ] 4.3 Propose template field changes from 4.1 and 4.2; the owner approves; update `offering-template.md` ([D-1](design.md#d-1); RISK-5).
- [ ] 4.4 Acceptance demo to the owner; `make validate` green; hand-over note ([D-9](design.md#d-9)).

## Roadmap

- [x] 0.1 · [ ] 0.2
- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7
- [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6
- [ ] 3.1 · [ ] 3.2 · [ ] 3.3 · [ ] 3.4 · [ ] 3.5
- [ ] 4.1 · [ ] 4.2 · [ ] 4.3 · [ ] 4.4

1.2 to 1.4 and 1.7 can run in parallel; 1.5 needs D-2 only. Stage 3 may start in parallel with 2.2 and 2.3 once 2.1 lands.

## Verification

`make validate` green per PR (the no-package-facts test for INV-1, INV-2; probes; links; inventory; bundles); `openspec validate --strict` per PR; stage 4's recorded runs prove the scenarios of 1.7 and INV-3; the clarity gate ≥ 9/10 on this pair before stage 1.
