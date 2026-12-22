# Portfolio review, 2026-12-22: commercial-portfolio

Secondary input, never groomed. Checked against `develop` `b521c08d`.

**Decision (owner, 2026-12-22), in their words:** "look at all existent epics, and using subagents
start re-shaping and re-planning get them ready for implementation"; for the deferred EPICs: "All
three: refresh and re-gate roadmap-dates, mutation-on-changed-code and the remaining stages of
commercial-portfolio".

**Position:** 19 of 25 boxes were ticked. Stages 1 and 2 and tasks 3.1 to 3.5 are merged (PRs 593,
605, 780). Next is 3.6, in stage 3. Tools print "stage 1 of 5" because the open owner input 0.2 sits
in the first of the five numbered sections.

## Changes made

| What | Why | The fact it rests on |
|---|---|---|
| DEC-15 rewritten: still deferred, remaining stages refreshed and re-gated | it said the PLAN is not gated and no stage starts | gate run 2 of 2026-12-05; PRs 593, 605 and 780; the decision above |
| DEC-11, DEC-12, RISK-2, D-6: `orchestrate-external-skills` is archived | they called it parked and waited on a rebase | archived 2026-12-13; the requirement our `sales-method-ownership` delta renames is in the living spec under the same heading |
| RISK-7 closed | `generic-task-test-profiles` was named as still to land | archived 2026-12-13 |
| `lean-skills` and the state before stage 1 out of the design's Context | both described the tree before delivery | archived 2026-11-16; tasks 1.1 to 3.5 ticked |
| Absorbed rows: nothing taken (assumed) | the merge rule asks the planner to choose | neither row was shaped; no DEC asks for opponents or gates |
| 3.6: places named by section, the hand-off sentence added | it cited line numbers and missed one mention | `build-lifecycle.md` also says the deep depth is "handed off from a completed Proof of Value engagement" |
| 3.7 added (assumed); D-10, RISK-8 | 3.4 left `selling-method.md` to the other EPIC, which closed without the edit | `selling-method.md` still gives "the approved ranges" of a catalogue that holds none, and takes the price from `estimation`; `sales.workflow.json` fails an offer whose price has "no estimate behind it", against DEC-10 |
| 3.8 added (assumed); D-6 | our `sales-method-ownership` delta would be false at archive | `presales-discovery.md`, `question-bank.md` and `semantic-consulting-domain.md` present the Proof of Value as the company's paid offer |
| 4.1 to 4.4 in the task form (`Files`, `Steps`, `Done when`) | they had no acceptance line each | `plan-shapes.md`, *Skeletons* |
| 4.1 checks document 1 first; D-9, RISK-9, an error row | a document without price or terms ends in a refusal, so INV-3 is not shown | D-7 leaves those fields "MISSING"; no record says they were filled |
| 4.1 runs the refusal scenarios on a placeholder package | two real packages cannot show a missing price, missing terms and a free deliverable | the scenarios of `tests/features/commercial-portfolio.feature` |
| 4.3 names the test | a changed field count fails it | `test_no_package_facts.py` asserts twelve fields |
| 4.4 and RISK-10: who carries the placeholders after archive | `make lint` would fail | eleven phases of `sales.workflow.json` and `contract.workflow.json` hold `none_yet: commercial-portfolio`; `workflow_refs_resolve` wants a change folder or a roadmap row |
| Spec `commercial-portfolio`, last requirement: a stage's name alone is allowed | the delta banned what D-8 allows | D-8; stage names remain in the skills |
| D-8 and INV-1's test column say what the test reads | INV-1 says "no file"; the test reads Markdown and YAML, durations and amounts | `TEXT_SUFFIXES` in the test; finding N-1 of the stage 1 review. INV-1 itself is unchanged |
| The protocol's seven steps cut from the design to a pointer; two error rows and one anti-pattern for finished work cut; What Changes and Impact shortened | the LARGE byte budget, and one home per fact | `commercial-offerings.md` holds the steps; `change_budget` |
| Capabilities name `build-lifecycle` | its delta was not listed | `specs/build-lifecycle/spec.md` |
| `handover.md` rewritten | it said stage 3 is complete and asked for a scenario sign-off | 3.6 was added after it; R-0033 retired the sign-off |

**After gate run 1 (8.2, fail) and the plan attack**, the same day: tasks 3.9, 3.10, 3.11 and 4.5
added, 3.6 to 3.8 and 4.1 to 4.4 sharpened, the ladder delta narrowed. Where a row above differs, the
PLAN holds; the findings are answered one by one in `evidence/decisions-log.md`.

## Checked and still true

`proposal-writing`, `decision-package`, `semantic-consulting-coach`, `offering-template.md` and
`commercial-offerings.md` exist as named. Issue #603 is open, and 3.6 is not done. The headings that the
`engagement-model`, `sales-method-ownership` and `build-lifecycle` deltas change exist in the living
specs.

## Seen, not planned

- `engagement-lifecycle.md` is still headed "Discovery & Onboarding", where D-1 says "general
  commercial rules"; 2.1 is ticked and stays as delivered.

## Open for the owner (each taken as assumed)

1. May 3.6 to 3.12 be built while the EPIC stays deferred? Assumed: yes, once the gate passes.
2. Are 3.7 to 3.10 and 3.12 in? Assumed: yes; without them our own spec deltas are false at archive.
3. Who carries the eleven placeholders? Answered by the owner, 2026-12-22: this EPIC, as deferred
   todos; no new roadmap row, and 4.5 is cut (`evidence/decisions-log.md`). Is the rest of the two
   absorbed rows dropped? Assumed: yes.
4. Is document 1 complete, with price and terms? Assumed: not known, so 4.1 checks it first.
5. May the Odoo pipelines and `docs/practice/` keep today's stage names? Assumed: yes (D-6).
6. Does a price the package document states need no approval for a deal, in every channel? Assumed:
   yes, as `write-rules.md` already says (D-10).
