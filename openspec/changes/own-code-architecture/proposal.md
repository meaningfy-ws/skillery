# EPIC: Record what skillery's code is and who runs it

**Parents:** seed `inputs/seeds/owner-seed.md`; `own-code-gate` DEC-6; audit section 1 (`inputs/seeds/README.md`); spec `architecture-records`; DR-20; ADR-0028; answers `inputs/qa.md`
**Starts after:** `own-code-gate` archived
**Extends:** `architecture/modules/architecture/examples/components.csv`, `nodes.csv` and `rules.csv`, and the page `architecture/modules/architecture/pages/index.adoc` that includes them

## Why

The architecture records describe the nine bundles and say nothing about the code. Nobody can read
from the repository which code runs only in our own gate, which is copied into every scaffolded
project, and which runs unattended and merges code. On 2026-12-25 the 121 product Python files had no
row in any of the ten tables, the node table was empty, and four views of the architecture page said
"not written yet" (`inputs/round1.md`). The only place that says what each tool is and who runs it is
an audit report outside the repository's documentation, and it goes stale with the first refactoring.

It matters now because the two refactoring EPICs that follow choose their order and their care by
exactly this: a fault in repository-only code stays here, a fault in a shipped check is silent in every
project. It comes before them so that they refactor against named areas, and after `own-code-gate`
because that EPIC defines which files are "our own Python".

## Appetite

**SMALL**: one capability, the architecture records, touched in a few places, with the existing
tables, schema, page and check reused as they are. The one new piece of code is a test (DEC-4), which
puts the EPIC at the upper edge of SMALL. A second script, a schema change or the key flows would
outgrow it and are no-gos.

## Kind

development

## Solution outline

1. Each area of the code has one component row that says in one sentence what it does and names the
   paths that hold it (DEC-1).
2. Four node rows name who runs code, and each component names its nodes (DEC-2).
3. The architecture page shows the context and the containers as two diagrams, and its components
   section shows the table (DEC-3).
4. A test fails when a product Python file belongs to no row or to two, or when a row names a path
   that is gone (DEC-4).
5. At most three rules that the code already follows are recorded as cross-cutting rules (DEC-5).
6. The owner reads the page back, and the rows become `present`.

## Success measure

Counted on the commit that closes the EPIC, with the file set that `own-code-gate` defines, against
`inputs/round1.md` (this branch at 28a7d687).

| Measure | Baseline | At the close |
|---|---|---|
| Product Python files that fall under exactly one component row | 0 of 121 | all, counted again at the close |
| Component rows about code | 0 | one per area, about 17 |
| Node rows | 0 | 4, each named by a component |
| Components that name no node | 9 of 9 | 0 |
| Sections of the architecture page that say "not written yet" | 4 | 1, the key flows |
| Cross-cutting rule rows | 0 | at most 3, each with a confirmation measured in the code |
| A new Python file under `tools/` with no row | the gate passes | the gate fails and names the file |

Must not be used to reach it: a row that takes a whole root (`tools/` or `skills/`), a row named
"other", a list of excepted files in the test beyond what `own-code-gate` leaves out, or a change to
the schema or to `check_records.py`.

## Demo

The owner reads the architecture page, says for three scripts of their choice who runs each, and
records the reading with `make page-read`. They then add a Python file in a new folder under `tools/`
and see the gate fail and name it.

## Key decisions

- **DEC-1** The next EPIC refactors "area by area", and no record says what the areas are. One
  component row per area of the audit's table, about 17. Because: it is the unit of the refactoring;
  each row fits one sentence; a row per script (about 60) would change with every refactoring; a row
  per runner would hide what an area does. So: the builder takes the audit's section 1 as the source,
  reads each area against the code before writing its row, and adds rows for the mods. This departs
  from `architecture`'s *Rows* rule, which asks one row per module of one product package: skillery's
  code is 16 script folders and `tools/`, not one package.
- **DEC-2** Who runs a piece of code decides how carefully it may be changed, and the schema has no
  column for it. The runners are four node rows: this repository's gate and release, a scaffolded
  project's gate, a user's Claude Code session, and the unattended lead; each component names its
  nodes in `runs_on`. Because: the column and its check exist; the deployment section of the page
  already shows both tables; a new column would change a schema that every scaffolded project reads.
  So: no schema change; the nine bundle rows gain their nodes too.
- **DEC-3** Four views of the page are empty, and the reader has no picture of what runs where. The
  context and the container views are written as two diagrams, the components section shows the table,
  and the key flows stay unwritten. Because: the two diagrams answer "what runs where" at a glance;
  the table is the component view and a third diagram would repeat it; no flow is in doubt for the
  refactoring. So: each diagram answers one C4 question, as `architecture` asks.
- **DEC-4** The nine rows of today are checked by nobody, and the next two EPICs move and split
  files. One test holds the rows to the code: every product Python file under `tools/` and `skills/`
  falls under exactly one row's paths, and every path a row names exists. Because: without it the
  records are stale after the first refactoring; it is one test and no script; generating the rows
  needs a source that does not exist. So: a row's paths go in its `package` cell, separated by spaces,
  and the test reads the table. Not: a map of paths inside the test, which would be a second source.
- **DEC-5** The code follows rules that no record states, so a refactoring can break them unknowingly.
  Those that already hold and that the refactoring must respect are recorded as cross-cutting rule
  rows, at most three. Because: they record what is; the target structure belongs to the EPIC that
  plans it; a rule that is not measured is an opinion. So: the builder measures each candidate in the
  code first, starting with the two the audit names (the scaffold checks import only the standard
  library; single-file scripts are exempt from the four layers), and drops one that does not hold.

## No-gos

- No refactoring, renaming or move of any code, and no change to what a script does.
- No target structure: no planned row for a layer, an exceptions module or a model.
- No contract rows for the eight interfaces; `own-code-shipped-scripts` owns them.
- No change to the record schema, `check_records.py` or any other script, and no new ADR page.
- No key flows, no third diagram, no generated diagram.
- No import contract and no `.importlinter`; `own-code-gate` left them out.
- No line, usage or finding count in a record.
- No second test or check beyond the one of DEC-4; the rule that a shipped component is really shipped
  stays a reviewed fact unless the PLAN finds it inside that one test.

---

## What Changes

- `architecture/modules/architecture/examples/components.csv`: rows for the areas of the code; the
  bundle rows gain `runs_on`.
- `architecture/modules/architecture/examples/nodes.csv`: four rows.
- `architecture/modules/architecture/examples/rules.csv`: at most three rows.
- `architecture/modules/architecture/pages/index.adoc`: the context and container views; the
  components section includes the table.
- `tests/`: one new test file for DEC-4.
- `openspec/architecture-read-back.txt`: the owner's reading, by `make page-read`.
- `CHANGELOG.md`: one line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `architecture-records`: the requirement "The catalogue repository keeps its own records" gains that
  the records cover the repository's code, each product Python file under exactly one component, and
  that every component names a node.

## Impact

- Any later change that adds a Python file under `tools/` or `skills/` outside the paths of a row must
  add or widen a row in the same change. `own-code-repository-tools` and `own-code-shipped-scripts`
  rebase on this and keep the rows as they move files.
- `make check-records` fails after delivery until the owner has read the page back; that reading is
  the demo.
- A `package` cell that holds paths is refused by `derive_importlinter.py`, which no target of this
  repository runs. An EPIC that brings import contracts here re-shapes the rows first.
- For the PLAN's Risks: RISK-1 to RISK-4 of `inputs/qa.md`. For its first step: the points that wait
  on `own-code-gate` (same file), measured again.
