# Decisions log: `static-page-medium`

## Shaping and planning

- 2026-12-24 · round · none sent: the seeds settle the scope; assumptions A-1 to A-4 (`inputs/qa.md`) go to the closing round · the lead's brief
- 2026-12-24 · Starts after · `development-styles` only; no edge to `one-session-discovery` · the medium question does not depend on how discovery groups its questions; the shared files are a rebase
- 2026-12-24 · closing round · sent to the lead: A-2, A-3, A-4 and RISK-1, RISK-3, RISK-5 to accept; merge policy is P-0009; no external library
- 2026-12-24 · closing round · answered · 1 A, 2 A, 3 B: "Add a browser test per static prototype" · owner, brought by the lead
- 2026-12-24 · DEC-4 · rewritten: the model step and a browser test per static prototype, not the model step alone; DEC-2 now says no package is needed to open the page; D-6 added, tasks 1.4 to 1.6 · the owner's answer 3; the bet is unchanged
- 2026-12-24 · RISK-1, RISK-3 · from accepted to mitigated by D-6 · the owner's answer 3
- 2026-12-24 · cross-check · `SKILL.md` and the manual feature are shared with `one-session-discovery` and `prototype-first-workflow`; RISK-4 and RISK-5 name them · the lead's cross-check

## Delivery decisions

- 2026-12-24 · D-7 · stage 1: tester no (no INV test cell starts `tester`, no security surface); security surface no (build-time script, nothing served) · the lead's Prepare
- 2026-12-24 · D-8 · stage 1 review: five Minor findings (reviewer, PR #965) rejected under the floor, none Critical; follow-up lines: openEmptied empties arrays only (app.spec.ts:12); write OSError not mapped to exit 2 (prepare_model.py:192); CRLF on Windows would break the strip regex; test helper duplicates the subprocess setup (test_prepare_model.py:233) · the lead
- 2026-12-24 · D-9 · baseline scores 5 of 6 because the skill asks the fate question after turn 6; the 6-of-6 target needs a seventh turn or a changed question 6 · decided at task 2.3 with the trial · the builder's finding
- 2026-12-24 · D-10 · stage 2: tester no (prose, probes and docs; no INV test cell starts `tester`); security surface no; the trial scored 5 of 6, packages 0, commands 0, the one miss being D-9 (the fate question comes after turn 6 by design), so the success measure of `proposal.md` is not met as worded; the stage merges and the acceptance report lists it under Decisions to vet for the owner's accept or reject · the lead's Prepare
