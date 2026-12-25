# Closing decision round: own-code-architecture (answered 2026-12-25)

The owner, relayed by the coordinator, verbatim: "Accept all as recommended".

| Question | Answer | Where it stands |
|---|---|---|
| Q1 Mermaid flowcharts | A | D-6 of `design.md`, unchanged |
| Q2 A planned row beside each bundle row | A | D-5, unchanged |
| Q3 "Shipped" tested in the one test | A | D-4 and INV-2, unchanged |
| Q4 The risks | RISK-2, RISK-3, RISK-4, RISK-5 and RISK-7 accepted | Risks of `design.md`, unchanged |
| Q5 The size of the PLAN | A: accepted, nothing cut | `evidence/decisions-log.md` |

After the re-shape of 2026-12-25 (`evidence/decisions-log.md`): Q1 stands (now D-5 of `design.md`).
Q2 and Q3 are withdrawn, since the copies of the bundle rows and the "shipped" check were cut. Of Q4,
RISK-2, RISK-3 and RISK-7 stand; the risk about the audit rule went with the rule rows, and RISK-5
now reads "the EPIC runs beside `own-code-gate`", which the owner's decision to start beside it
accepts. Q5 stands, for a smaller PLAN. The cuts open no new question.

Secondary input: the round as it went to the owner through the coordinator. The gate passed (run 1,
8.9, then 4 of 4 gaps closed), so no gap is open. The repository names its merge policy (rule
P-0009), and the PLAN uses no external library beyond the standard library, so neither is asked.

## Q1: May the two diagrams be Mermaid flowcharts?

- Asked because: `architecture` asks for ArchiMate at C4 levels 1 and 2, and the documentation site
  renders only Mermaid (D-6).
- A (recommended): two Mermaid flowcharts typed into the page, each box a row of the tables.
- B: ArchiMate drawn in another tool, committed as an image.
- Why A: the page stays its own source and needs no tool; B is a second source to keep by hand, as
  the class diagram already is.

## Q2: Do the nine bundle rows change by a planned row beside each?

- Asked because: until the archive the page shows C-1 to C-9 twice, and the archiver must run the
  flip script by its path, since this repository has no `records-flip` target (D-5, RISK-7).
- A (recommended): a draft copy with `runs_on`, made `planned` at your reading and flipped at the
  archive.
- B: the nine present rows are edited in place after your reading.
- Why A: it is what `architecture`, *Records*, asks, and the read-back survives the flip. B is one
  step fewer and breaks that rule.

## Q3: Is "shipped" tested, in the one test?

- Asked because: `inputs/qa.md` left this fact to review unless the PLAN found a cheap test, and the
  no-gos allow it only inside the test of DEC-4 (D-4, INV-2).
- A (recommended): yes. A path is shipped when it is under `skills/` or `mods/`, or is a package of
  the root `pyproject.toml`; about twelve lines in the same test.
- B: no; the fact stays reviewed and INV-2 is dropped.
- Why A: it catches `tools/repo_lint` marked as running in a scaffolded project, which is the
  breaking example you accepted.

## Q4: Which risks do you accept?

| Risk | Recommended |
|---|---|
| RISK-2 a path in `package` wakes an import-contract derivation | accept; task 1.1 stops the EPIC if a target or `.importlinter` has appeared |
| RISK-3 the areas do not match how the next EPIC cuts its work | accept; that EPIC splits or merges rows |
| RISK-4 one audit rule does not hold as stated (2 of the 15 scaffold checks import LinkML) | accept; the rule is written as measured, or dropped |
| RISK-5 this PLAN is older than `own-code-gate` | accept; task 1.1 confirms six assumptions first |
| RISK-7 the components table shows twice on the page | accept |

## Q5: Is the size of the PLAN accepted?

- Asked because: proposal, design and tasks are about 29 KB, and SMALL recommends 14 KB; the
  proposal alone is 9 KB.
- A (recommended): accept; the excess is the rows table, the assumptions table and the fault table.
- B: cut the rows table from the PLAN and let the builder derive the paths.
- Why A: B moves a decision into delivery, where nobody is asked.
