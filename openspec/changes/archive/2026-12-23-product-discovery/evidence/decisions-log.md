# Decisions log: product-discovery

## Shaping and planning

2026-12-22 · re-shape · DEC-4, DEC-5, DEC-6, RISK-1, RISK-4, the scaffold no-go · corrected against the built `architecture-records` · owner's decision and one row per change in `inputs/portfolio-review-2026-12-22.md`
2026-12-22 · PLAN · derived before `architecture-records` is archived · owner: "Plan all four now: override P-0017 for this round"
2026-12-22 · spike · run while planning, so the PLAN has no spike stage; RISK-1 confirmed at 1.12.1 · `evidence/spike.md`
2026-12-22 · DEC-5 · every screen cites at least one use case · assumed, standing assumption, owner not asked
2026-12-22 · DEC-4 · this EPIC may edit the two record scripts in `project-setup` · assumed, standing assumption, owner not asked
2026-12-22 · D-1 · the relation slot is `serves` · assumed: the proposal leaves it to the PLAN and recommends a new slot
2026-12-22 · D-2 · a screen row is `planned` at approval, `realised_by` the change holding the seed · assumed, owner not asked
2026-12-22 · D-4 · at the Script tier with no `architecture/` folder no record is written · assumed, owner not asked
2026-12-22 · D-5 · no runtime validation in the live adapter, bounds stay in the model · assumed, owner not asked
2026-12-22 · D-7 · `ui-testing` UI-1 and UI-8 do not apply to prototype tests · assumed from the owner's "three gates" answer (Q-5), owner not asked
2026-12-22 · D-11 · the story's file is `inputs/seeds/story.md` · assumed, no source names it
2026-12-22 · INV-1, INV-2, INV-3 · confirmed; drawn from I-1, I-2, I-3 of `inputs/qa.md` · owner, in the lead's question round: "Confirm all three: INV-1, INV-2 as narrowed to the JSON files loaded, and INV-3 stand as written. The known gap in INV-2 (hand-typed literals) stays recorded as a gap."
2026-12-22 · test scenarios · the proposed scenarios of `inputs/qa.md` adopted as they stand · assumed, owner not asked
2026-12-22 · DEC-13 · the spec deltas were written inline, not by a subagent, though the appetite is LARGE · deviation: the planner is itself a subagent and the delta is four small additions
2026-12-22 · proposal · RISK-1 marked confirmed; two settled rabbit-holes, the repeated owner-answer list, a repeated capability note and the file list of What Changes shortened · the spike's result and the size cap; no decision or scope changed
2026-12-22 · spec · added: status at approval, no folder at the Script tier, the old-schema line, `serves`, adapters reached through the domain, JSON from the model step only · follows D-1 to D-7

## Amendment round

2026-12-22 · D-2, D-10, D-11, D-12, tasks 1.2, 1.4 to 1.7, 3.3, 3.4, 3.6, 4.2 (was 0.1) · agree with `source-changes`, `architecture-coverage` and `artefact-governance` · owner: small amendments, each re-gated; per point and assumptions: `inputs/qa.md#amendment-round-2026-12-22`

## After gate run 1 and the plan attack

Answers per finding: `evidence/clarity-gate.md`.

2026-12-22 · gate run 1 · 8.5/10, fail, 9 gaps; plan attack, 11 findings · PLAN revised once against both
2026-12-22 · D-6 · the switch is generated from the domain folders, and `adapter<Port>()` types each adapter, in place of a hand-written `index.ts` per domain · A1, A2: the hand-written switch could be bypassed with every gate green; run in scratch
2026-12-22 · D-7 · lint also bans `fail`, dynamic import, `import.meta.glob`, `?` imports, `fetch` outside `http.ts` and hand-declared domain types · A3, A4; run in scratch
2026-12-22 · RISK-9 · rows typed in `mock.ts`, and a project that edits its own gate files, are seen by no gate · accepted within the three gates of DEC-8; the hand-typed rows by the owner's word on INV-2 (above), the edited gate files by the planner
2026-12-22 · D-5 · `e2e` builds first and reuses no server; the model step is rerun after a model edit and the page reloads · A5, A8; run in scratch
2026-12-22 · D-11 · the order of topics, the change id and branch when none exists, building a missing model with the user first, asking delete or keep · assumed, owner not asked (G2, G3)
2026-12-22 · D-11, DEC-12 · a delivery subagent runs only the prototype loop on an approved seed · assumed, owner not asked (A7)
2026-12-22 · D-9 · CI installs pytest, and Playwright's browser from the built prototype · G4, A9; not run on a CI runner
2026-12-22 · tasks 1.3, 1.4 · swapped: rendering before the sample rows · G5, `KeyError` reproduced
2026-12-22 · baseline · six scripted turns in `evidence/baseline-protocol.md` · G6, A6
2026-12-22 · proposal · solution outline, shared files, DEC-4's file detail, inputs, RISK-1, RISK-4, a settled rabbit-hole and Modified Capabilities shortened or updated · the size cap and the archive of `architecture-records` on `develop`; no decision or scope changed

## Delivery decisions

Follow-up issue for the findings under the floor: https://github.com/meaningfy-ws/skillery/issues/880

2026-12-22 · D-13 · stage 2 floor: the tester's four Critical findings C1 to C4 (lint bans of `eslint.config.js` bypassed by `live.tsx` or `live/index.ts`, an export specifier or a local `adapter`, `package.json` imports or extensionless JSON with a `.d.ts`, and unlinted root `*.config.js`) are fixed in one pass with a static-gate test each; the reviewer's Major 2 is the same defect as C2; the reviewer's other findings and the tester's Major and Minor ones are rejected under the floor and listed in the issue · INV-1 and INV-2 must hold against a bypass that keeps every gate green (D-6, D-7); the planner's RISK-9 covers only a project that edits its own gate files
2026-12-22 · D-14 · stage 2 check: C2 stays open for folder adapters (`live/index.ts` importing `../../adapter`, a hand-written `src/domains/adapter.ts`); fixed once by checking the import depth, with a static-gate test · the checker's one unmet item; its two other reproduced bypasses (`adapter<Port>()(impl)` with `impl: Port`, a `package.json` exports self-reference to the mock) are under the floor and added to issue #880 · a second pass is not allowed
2026-12-22 · D-15 · task 3.4 also adds `product-discovery` to `served_by` of `use-cases/UC-W18-programming-team-lead.md` · no task listed it and `make lint` (use case coverage) fails without it; undo: remove the line
2026-12-22 · D-16 · grant: stage 3 is merged with `merge-ready.sh local-gates` and `gh pr merge --admin` without waiting for CI (rule P-0009), overriding "merge only on green CI" (#415) · the lead's gates run on the same commit
2026-12-22 · D-17 · one builder per task, no bundle of the small-marked tasks · rule P-0011; undo: none needed
2026-12-23 · D-18 · stage 3 review: the correctness Major on `SKILL.md` "or to the model's instances" is re-labelled Critical and fixed: a screen, field or action traces to what the user said or approved; the model gives only names and values · it lets the agent add an unasked model field, against the scenario "A gap becomes a question" (DEC-2, RISK-6)
2026-12-23 · D-19 · stage 3 review: the security Major on use case rows going `planned` unread is re-labelled Critical and fixed: a row gets `planned`, `read_by` and `reviewed` only after the user read what it records and agreed; the others stay `draft` · it records a reading never given, against `living-specification` (Draft: derived, not read back); the other stage 3 findings are under the floor, in issue #880
2026-12-23 · D-20 · the owner rejected the close: the demo fails scenarios 5, 6, 7 and part of D-18; a fix stage for those four, then the demo again and an updated acceptance report; PR #891 is not merged and stays open as the record · owner answer, relayed by the coordinator
2026-12-23 · D-21 · fix stage 5 (tasks 5.1 to 5.5): the merge-first notice goes in the skill and the seed form, not in `epic-planning`; the seed form loses its "Sent to the fit test" column, every listed field being sent; stage 5 is built on a task branch with its PR into `feature/product-discovery`, so #891 stays the close PR · assumed while planning; one head branch holds one open PR into `develop`
2026-12-23 · D-22 · scenario 7 still unmet in one of the two re-run projects: the seed dropped the sentence that sends the missing fields to the fit test, so the statement moves into the section heading of the seed form; one fix, then only the seed is written again · the lead's, the Check step's one fix for an unmet item; undo: revert that commit
2026-12-23 · D-23 · the owner accepts product-discovery ("Accept"): the close PR #891 is merged; task 4.2 is not done in this session, it runs on the archive branch just before the archive, as `tasks.md` says (D-10) · owner answer, relayed by the coordinator
2026-12-23 · D-24 · docs stage: no docs owed, `evidence/docs-owed.md` says so and lists the pages the stage PRs already changed · the builders update the docs their task changed, and README, use cases, skill inventory, architecture-records and the changelog all carry the skill; undo: write the owed pages and run the docs stage
