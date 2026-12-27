# Q&A record: own-code-repository-tools

Secondary input, kept as evidence; `proposal.md` is the primary truth.

need: not implemented: `tools/` has 286 Ruff findings and 413 strict type errors, and no test executes a feature file · needed by every builder who edits `tools/` and by the owner at each release · extends `tools/repo_lint/checks/` and its `CheckResult`, the lists of `own-code-gate` (DEC-3), the lint fixtures, `mutate_changed`, the skills `refactoring` and `working-effectively-with-legacy-code` · smallest: every file of `tools/` and every test file leaves the lists, three structural changes, one sorting table; left out: Pydantic, logging, four layers, executable scenarios, deletions, issue 690

fit: 4 · development shape · consulted: `own-code-gate` DEC-3, DEC-6, DEC-7, DEC-8; ADR-0021; rule P-0013

Seeds: `seeds/owner-seed.md`, `seeds/issue-691.md`; the audit of 2026-12-25 is
`openspec/changes/archive/2026-12-26-own-code-gate/inputs/seeds/python-audit-report.md`. The questions in full, with the
measurements, are in `round1.md`.

## Round 1 (answered, 2026-12-25)

The owner, relayed by the coordinator, verbatim: "Accept all as recommended (Recommended)".

The owner saw a combined round for the three later EPICs of the initiative, with `round1.md`
attached. It said plainly that the recommendations stop short of Pydantic models, `icontract` at run
time and executable feature files, and the owner chose that lighter line over the fuller options.

## Q1: Where is the finish line for `tools/`?
- Asked because: the standard has parts a check sees and parts it does not
- Options: A leave the gate's lists, plus three structural changes · B also Pydantic, logging and four layers · C leave the lists only
- Answer: A
- → DEC-1

## Q2: How much of the tests is in this EPIC?
- Asked because: 134 test files have Ruff findings, 851 of about 1,150 are composite assertions
- Options: A all test files leave the Ruff list, nothing deleted · B only the 57 test modules of `tools/` · C A plus the audit's test cuts
- Answer: A
- → DEC-2

## Q3: Is any part of `tools/` left out because it may be deleted or replaced?
- Asked because: the audit called the scenario, trigger and Langfuse tools "tooling around tooling"
- Options: A nothing left out, nothing deleted or replaced · B those tools stay on the list untouched · C the owner names deletions first
- Answer: A
- → DEC-3

## Q4: What does sorting the feature files produce?
- Asked because: `own-code-gate` DEC-7 asks for the sort and does not say what it leaves behind
- Options: A a table in the evidence, no feature file edited · B a tag per feature or scenario and a lint check · C files moved into folders
- Answer: A
- → DEC-6

## Q5: Where is the BDD decision taken?
- Asked because: the size of the EPIC would otherwise depend on a count nobody has
- Options: A at the end, put to the owner with the count; executable scenarios are a new EPIC · B in the middle, and the code scenarios of `tools/` become executable here
- Answer: A
- → DEC-7

## Q6: What must the EPIC prove?
- Asked because: the test-scenario interview
- Answer: as proposed
  1. Each tool gives the same result before and after: `make lint` on the repository and on every
     lint fixture has the same exit code and messages, and each generator writes the same bytes.
  2. A lint check that fired on its negative fixture before still fires after `lint.py` is split.
  3. The full suite collects at least as many tests after each area as before, none newly skipped.
  4. A file that left a list stays clean: a finding added to it fails `make validate`.
  5. Before an area is refactored, the lines to be changed are run by a test; where they are not, a
     test that records the present behaviour is added first.
  6. The sorting table adds up to the number of scenarios in the feature files.
- → DEC-4, DEC-6

## Q7: Which facts must stay true?
- Asked because: the invariants interview
- Answer: as proposed
  1. Same input, same output, for every command of `tools/`. Holds: `lint.py` split, messages equal.
     Breaks: a reworded message or a changed exit code.
  2. The names other code imports stay importable (issue 690: 13 functions of `tools.repo_lint`).
     Holds: a function moved and re-exported. Breaks: a renamed function. The two result shapes of
     the lint are not unified here.
  3. No test is removed, skipped or weakened. Holds: one composite assertion split into two. Breaks:
     an assertion dropped in the split.
  4. `tools/` gains no runtime dependency.
- → DEC-4

## Q8: What could go wrong around this work?
- Asked because: the risk interview
- Answer: as proposed; all five accepted with their mitigation

| Id | Risk | Likely | Harm | What we do |
|---|---|---|---|---|
| RISK-1 | A lint check silently stops firing after the split (issue 469) | possible | high | mitigate: scenarios 1 and 2 of Q6, before and after |
| RISK-2 | `lint.py` is edited by most changes (41 commits in 30 days), so the split conflicts with open work | likely | medium | mitigate: the split is one pull request, merged when no other is open |
| RISK-3 | `tools/roadmap` is called by the unattended lead; a fault stops delivery | unlikely | high | mitigate: it is the last area, its outputs compared first |
| RISK-4 | The work outgrows LARGE | possible | medium | cut scope: areas in order; an area not reached stays on the list and the EPIC says so |
| RISK-5 | Splitting 851 assertions by an automatic fix changes a test | unlikely | medium | mitigate: collected and passed tests compared per pull request |

RISK-4 is a scope trap and is in the EPIC's DEC-5; the others go to the PLAN's Risks.

## Assumptions the owner accepted with the round

1. Kind: development.
2. Behaviour unchanged is a no-go line; a bug found on the way becomes an issue.
3. Areas, smallest first: single-file tools, packaging and generators, the scenario tools,
   `repo_lint`, then `roadmap`. One pull request per area, not per script as issue 691 says.
4. Each cleaned file leaves the gate's list in the pull request that cleans it.
5. Magic values become named constants beside their use, not a shared constants module.
6. Reuse: the two refactoring skills, the `checks/` package and its `CheckResult`, the lint fixtures,
   `mutate_changed` on demand. No new tool or script.
7. Issue 690 stays its own issue after this EPIC.
8. No PLAN until `own-code-architecture` is archived (rule P-0017).

## Assumptions that wait for an earlier EPIC (not asked; re-measured when the PLAN is derived)

| Point | Waits for | Assumed |
|---|---|---|
| The baseline of the success measure | `own-code-gate` delivered: its reformatting and lists replace today's figures | "list entries for `tools/` and `tests/` at the archive of `own-code-gate`, to zero" |
| A cleaned file leaves the list without a decision line | `own-code-gate` DEC-8 delivered | yes |
| The areas of `tools/`, their boundaries, and whether `tools/roadmap` is repository-only or shipped | `own-code-architecture` delivered | the audit's areas; `tools/roadmap` is in this EPIC, last |
| Strict types on the tests | `own-code-gate` delivered: it decides how the fixture packages are left out | the tests leave the Ruff list here; they leave a type list only if the gate made one |

## Assumed after the round, not asked

- "The existing dataclasses used where a file is read into a dictionary" (Q1 A) means: only where a
  dataclass for that record exists today; no new model is designed for a file that has none.
- A file that needs a new test before it can be changed safely, and whose test would not fit the
  area's pull request, stays on the list and is named in the close; it does not stop the area.
- No second round was sent: nothing the owner must decide was left open by round 1.

## Round 2 (answered, 2026-12-25): is the size justified, and what is cut?

The owner asked the planner directly, verbatim: "is the size and complexity of this epic justified?
could we make it significantly smaller with similar effect?" The planner answered that about half of
the work buys conformity to rules that find no faults here, and offered a version of about a third
of the size, at three costs: the lists are not emptied, the tests are not hand-cleaned, the code
looks less uniform than the scaffold asks of other projects.

The owner, verbatim: "yes, re-shape it to the smaller version but also include tehse", followed by
the three costs quoted back, and then "leave not hing out ..".

## Q9: Which re-shape does the owner want?
- Asked because: "include these" and "leave nothing out" could mean "write the three costs down" or
  "keep the three outcomes in scope"
- Options: A the small EPIC, the three costs written down as accepted (the planner's
  recommendation) · B keep the three outcomes in scope: the lists for `tools/` and the Ruff list for
  the tests still go to zero, and only the exception modules and the dataclass change are dropped ·
  C no re-shape
- Answer: B
- → DEC-1 (rewritten)

What B changes: no `exceptions` module is created (five files), no class moves, and the row "a file
parsed into a dictionary" leaves the PLAN. Everything else stands, the answers of the closing round
included. The PLAN goes from 57 tasks to 56.
