# Q&A record: own-code-architecture

need: no; the tables, the schema classes `Component` and `Node`, the rules table, the page and `make check-records` exist, the rows about the code do not · needed by the builders of `own-code-repository-tools` and `own-code-shipped-scripts`, before they touch an area · extends `architecture/modules/architecture/examples/components.csv`, `nodes.csv`, `rules.csv` and `pages/index.adoc` · smallest: rows per area with their runner, two views and one test that every product Python file has a row; left out: contract rows, a target structure, key flows, any schema or script change

fit: 4 · development shape · consulted: DR-2, DR-15, DR-20, ADR-0012, ADR-0028, ADR-0029, spec `architecture-records`

## Round 1 (answered, 2026-12-25)

The questions, their options and the measurements are in `round1.md`. The owner saw them in a
combined round for three EPICs, which said that the recommendations stop short of Pydantic models,
icontract at run time and executable feature files. The owner, relayed by the coordinator, verbatim:
"Accept all as recommended (Recommended)".

| Question | Answer | Became |
|---|---|---|
| Q1 What is one component row? | A: one row per area of the audit, about 17 | DEC-1 |
| Q2 Where is "who runs it" recorded? | A: four node rows, each component names its nodes in `runs_on` | DEC-2 |
| Q3 Which views of the page are written? | A: context and containers; the components section is the table; key flows stay unwritten | DEC-3 |
| Q4 What keeps the rows true? | A: one test, each product Python file under exactly one row | DEC-4 |
| Q5 Which standing decisions are recorded? | A: those that hold already and bind the refactoring, at most three, each measured first | DEC-5 |
| Q6 What must the EPIC prove? | as proposed | the scenarios below |
| Q7 Which facts must stay true? | as proposed | the invariants below |
| Q8 What could go wrong? | as proposed | RISK-1 to RISK-4 below |

### Scenarios to prove (Q6)

- every product Python file belongs to exactly one component row;
- a new script with no row fails the gate, and the message names the file;
- a row whose path no longer exists fails;
- every component names at least one node, and every node is named by a component;
- `make check-records` passes with the new rows, and the page builds with the two diagrams;
- `@manual`: the owner reads the page and says for three scripts of their choice who runs each.

### Facts that stay true (Q7)

- Each product Python file has exactly one component. Holds: a file moved inside its area. Breaks: a
  new folder under `tools/` with no row, and a green gate.
- A component marked as running in other repositories is one that the scaffold or a bundle really
  ships. Holds: `check_records.py`, copied by the scaffold. Breaks: `tools/repo_lint` marked as
  shipped. No cheap test is known yet; the PLAN looks at `quality/setup-manifest.json` and
  `bundles.yaml` as its source, and if neither serves the fact stays reviewed and the PLAN says so.

### Risks (Q8)

| Id | Risk | Likely | Harm | What we do |
|---|---|---|---|---|
| RISK-1 | The rows go stale while the two refactoring EPICs move files | certain without the test | medium | mitigate: the test of DEC-4 |
| RISK-2 | A row with a `package` makes a layer-contract derivation expect a generated `.importlinter` | tried, see below: not in this repository's gate today | medium: a red gate | accept; the PLAN tries it again after `own-code-gate` is delivered |
| RISK-3 | The areas of the audit do not match how the next EPIC cuts its work | possible | low | accept: that EPIC splits or merges rows in its own change |
| RISK-4 | The "used elsewhere" figures are one machine's transcripts | certain | low | cut: the records hold who runs a component, never a usage count |

## Tried after the round (2026-12-25, this branch at 28a7d687)

One node row and one component row with two paths in `package` and the node in `runs_on` were added
and removed again.

- `check_records.py` passed the rows.
- `check_page.py` then failed with "the records changed since the reading": after delivery a person on
  `architecture/readers.txt` reads the page and runs `make page-read`. This is the owner's act and is
  the demo.
- `tests/test_record_queries.py`, `tests/test_derive_importlinter.py` and
  `tests/test_artefact_overview.py`: 125 passed with the rows in place.
- No make target of this repository runs `derive_importlinter.py`, and the repository has no
  `.importlinter`. That script accepts only `<root>.<name>` in `package`, so it would refuse a path.

Not tried: the docs build with a diagram on the page, and the full suite.

## Assumptions (accepted with the round, or written after it; none was asked a second time)

- The rows describe the code as it is. Delivery writes them `draft`; they become `present` when the
  owner has read them back (spec `architecture-records`).
- The eight interfaces get no contract row here; `own-code-shipped-scripts` owns them.
- No line, usage or finding count in a record.
- The mods get rows too; the test covers Python only.
- No change to the record schema, to `check_records.py` or to any script; no new ADR page.
- The audit's section 1 is the source of the rows; each is read against the code before it is written.
- Kind development, appetite SMALL.
- Written after the round: a row's paths go in its `package` cell, separated by spaces. This departs
  from `architecture`'s *Rows* rule (one row per module of one product package, `package` a dotted
  name), because skillery's code is 16 script folders and `tools/`, not one package (DEC-1, DEC-4).
- Written after the round: the nine bundle rows gain `runs_on` by a planned row beside each, as
  `architecture`'s *Records* rule asks; the PLAN says how.

## What waits on `own-code-gate`, re-measured when the PLAN is derived

| Point | Assumed until then |
|---|---|
| The set of files the test covers | the gate's paths `tools/` and `skills/`, without `tests/` and without fixtures that are faulty on purpose; 121 files today |
| Where the test runs | an ordinary test under `tests/`, in the existing suite |
| The exact areas | the 17 of the audit, less the file PR 1060 removed |
| RISK-2 | the gate adds no import contract (its DEC-2), so a path in `package` wakes nothing |
