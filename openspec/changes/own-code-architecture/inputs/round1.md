# Round 1: own-code-architecture (answered 2026-12-25)

Secondary input, kept as evidence: the round as the owner saw it. The answer and what became of
each question are in `qa.md`. Appetite SMALL allows two rounds; this is the first.

## What I read

- The seed and the first EPIC: `openspec/changes/archive/2026-12-26-own-code-gate/` (`proposal.md`, `inputs/`,
  `evidence/decisions-log.md`); DEC-6 gives this EPIC its outcome, DEC-7 leaves the feature files
  to `own-code-repository-tools`.
- `openspec/roadmap.yaml`, initiative `own-code-standard`: this row, SMALL, starts after
  `own-code-gate`.
- The audit of 2026-12-25 (`/var/tmp/python-audit-report.md`), section 1 above all.
- The architecture records as they are: `architecture/modules/architecture/pages/index.adoc`, the
  tables under `examples/`, the schema `quality/architecture-records/records.yaml`, the `Makefile`
  targets `check-records` and `artefact-overview`.
- Rules P-0019 and P-0020.

## What I measured (this branch at 28a7d687, 2026-12-25)

| Fact | Value |
|---|---|
| Product Python under `tools/` and `skills/` | 121 files, 23,011 lines (the audit: 122 and 23,109; PR 1060 removed one file) |
| Component rows | 9, one per bundle; none names a file, a package or a node |
| Rows that mention a tool or a script, in all ten tables | 0 |
| Node rows, contract rows, cross-cutting rule rows | 0, 0, 0 |
| Sections of the architecture page that say "not written yet" | 4: context, containers, components, key flows |
| Interfaces in the code (`ABC` or `Protocol`) | 8, in three shipped skills |
| Where "what each tool is and who runs it" is written today | only the audit report, section 1 (17 areas), outside the repository's docs |

## The problem, as I understand it (correct me)

The architecture records describe the nine bundles and say nothing about the code. Nobody can read
from the repository which code runs only in our gate, which is copied into every scaffolded
project and which runs unattended and merges code. The two refactoring EPICs need exactly that to
choose their order and their care, and today it exists once, in an audit file that will go stale.

## The senior-developer questions (P-0020)

- Already implemented? The tables, the schema classes `Component` (`package`, `depends_on`,
  `runs_on`), `Node` and `Contract`, the page that includes them and `make check-records` all
  exist. Only the rows and the views are missing.
- Really needed, and where? By the two refactoring EPICs and their builders, to know an area's
  boundary and its runner before they touch it.
- Abstraction to extend? The existing tables. No new table, schema class, script or page.
- Smallest change: rows in `components.csv` and `nodes.csv`, and the empty views of the page.

## Questions for the owner

### Q1: What is one component row?
- Asked because: it sets the size of the EPIC and the unit in which the next EPIC refactors.
- A (recommended): one row per area of the audit's table, about 17 (repo lint, scaffold checks,
  lead and stage scripts, roadmap, rulebook, platform tool, and so on).
- B: one row per script or package, about 60.
- C: three or four rows, one per kind of runner.
- Why A: it is the grain of "area by area" in the next EPIC, each row fits one sentence, and B
  would change with every refactoring.

### Q2: Where is "who runs it" recorded?
- Asked because: the schema has no such column, and it is the schema that scaffolded projects use.
- A (recommended): as nodes. Four rows in `nodes.csv` (this repository's gate and release, a
  scaffolded project's gate, a user's Claude Code session, the unattended lead), and each component
  names its nodes in `runs_on`.
- B: a new column in the schema.
- Why A: the column and its check exist, the deployment section of the page already shows both
  tables, and B changes a schema every scaffolded project reads.

### Q3: Which views of the page are written?
- Asked because: four sections say "not written yet", and the seed says "architecture as docs".
- A (recommended): context and containers (two diagrams), and the components section becomes the
  table. Key flows stay unwritten.
- B: all four, with two or three key flows (a gate run, a scaffold, an unattended delivery).
- C: the tables only, no diagram.
- Why A: the two diagrams answer "what runs where" at a glance, and flows are not needed to
  refactor; they can follow when a flow is in doubt.

### Q4: What keeps the rows true after the refactoring moves files?
- Asked because: the nine rows of today say "no check compares this row with it", and the next two
  EPICs move and split files.
- A (recommended): one test. Each row names its paths, and every product Python file under
  `tools/` and `skills/` falls under exactly one row. A new file with no row fails.
- B: reviewed only, as today.
- C: the rows are generated from the code.
- Why A: without it the records are stale after the first refactoring; it is one test and no
  script. C needs a source that does not exist. Cost of A: it is the one new piece of code in the
  EPIC, and it puts SMALL at its upper edge.

### Q5: Which standing decisions about the code are recorded?
- Asked because: the code follows rules that no record states, and a refactoring could break them
  unknowingly. The audit names two: the scaffold checks use only the standard library because they
  are copied into other repositories; single-file scripts are exempt from the four layers.
- A (recommended): record those that already hold and that the refactoring EPICs must respect, at
  most three, each measured in the code before it is written, as cross-cutting rule rows.
- B: none; the refactoring EPICs decide for themselves.
- C: also write the target structure (layers, an exceptions module, models) as planned rows.
- Why A: it records what is, and leaves what should be to the EPIC that plans it. C decides the
  refactoring in an EPIC that has no appetite for it.

### Q6: What must this EPIC prove? (test-scenario interview)
Proposed; add, remove or correct:
- every product Python file belongs to exactly one component row;
- a new script with no row fails the gate, and the message names the file;
- a row whose path no longer exists fails;
- every component names at least one node, and every node is named by a component;
- `make check-records` passes with the new rows, and the page builds with the two diagrams;
- manual: the owner reads the page and can say for three scripts of their choice who runs each.

### Q7: Which facts must stay true? (invariants)
Proposed:
- Each product Python file has exactly one component. Holds: a file moved inside its area. Breaks:
  a new folder under `tools/` with no row, and a green gate.
- A component marked as running in other repositories is one that the scaffold or a bundle really
  ships. Holds: `check_records.py`, copied by the scaffold. Breaks: `tools/repo_lint` marked as
  shipped. I do not yet know a cheap test for this one; if there is none it stays a reviewed fact,
  and I say so.

### Q8: What could go wrong around this EPIC? (risks)
Proposed; correct the likelihood, the harm or the answer:

| Id | Risk | Likely | Harm | What we do |
|---|---|---|---|---|
| RISK-1 | The rows go stale while the two refactoring EPICs move files | certain without Q4 A | medium | the test of Q4 |
| RISK-2 | A row with a `package` makes the layer-contract derivation expect a generated `.importlinter`, which `own-code-gate` left out | possible, not yet tried | medium: a red gate | try it in round 2; if so the paths go in another existing column, or the question returns |
| RISK-3 | The areas of the audit do not match how the next EPIC cuts its work | possible | low | that EPIC splits or merges rows in its own change |
| RISK-4 | The "used elsewhere" figures are one machine's transcripts | certain | low | the records hold who runs a component, never a usage count |

## Decided by recommendation, as assumptions (say if one is wrong)

- The rows describe the code as it is (`present`). No target structure, no planned rows (Q5 C aside).
- The eight interfaces are not recorded as contract rows here; `own-code-shipped-scripts` owns
  "contracts on the ports that exist" (gate DEC-6).
- No line counts, usage counts or finding counts in the records; they change weekly.
- The mods (TypeScript) get rows as well, since the same question holds for them; the test of Q4
  covers Python only.
- No change to the record schema, to `check_records.py` or to any script, and no new ADR page.
- The audit's section 1 is the source of the rows; each row is read against the code before it is
  written, and is marked `reviewed`.
- Kind: development. Appetite: SMALL, as on the roadmap.

## What cannot be answered well before `own-code-gate` is delivered

| Question | Why it waits | What I assume until then |
|---|---|---|
| Q4, the set of files the test covers | the gate defines "our own Python" (its paths and the fixtures it leaves out) and its settings file is the natural source of that set | the gate's paths `tools/` and `skills/`, without `tests/` and without fixtures that are faulty on purpose |
| Q4, where the test runs | the gate adds a step to `make validate` and may change how such checks are grouped | an ordinary test under `tests/`, in the existing suite |
| Q1, the exact areas | the sibling EPIC `own-code-repository-tools` is being shaped now and names its own areas | the 17 areas of the audit, less the file PR 1060 removed |
| RISK-2 | the gate's PLAN may still touch the layer-contract artefact | untouched, as its proposal says (no import contract) |

Everything else can be answered now. The reformatting of `own-code-gate` changes no path and no
file's purpose, so it does not move a row.
