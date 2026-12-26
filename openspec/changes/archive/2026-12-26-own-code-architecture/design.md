> Derives from: EPIC `own-code-architecture` (`proposal.md`)

## Records touched

Spec `architecture-records`; DR-20; ADR-0028; `own-code-gate` DEC-2, DEC-5, DEC-6; rule P-0009 (merge
policy); `architecture`, *Records* and *Rows*.

## Context

Measured on 2026-12-25 at `develop` c0b43434: 120 Python files under `tools/` (50) and `skills/` (70);
9 component rows, 0 node rows; sections 5 to 8 of the page say "not written yet". Tried the same day:
a `draft` node and a `draft` component with paths in `package` pass `make check-records` with no new
reading, because `check_page.py` reads only planned and present rows.

The EPIC is delivered beside `own-code-gate`, which may be open, merged or archived at the start.
Task 1.1 confirms each point below against what exists then.

| Id | Assumed | Checked by | Falsified when | Then |
|---|---|---|---|---|
| A-1 | The files covered are every `*.py` under `tools/` and `skills/` | `own-code-gate`'s `proposal.md`, outline 1; the root `ruff.toml` if it exists | either leaves out a file under the two roots | revise D-1 to that set |
| A-2 | The baselines of `proposal.md` | `find tools skills -name '*.py' \| wc -l`; the data rows of `components.csv` and `nodes.csv`; the lines of `index.adoc` that say "not written yet" under sections 5 to 8 | a figure differs | write it to `evidence/baseline.md`; no stop |
| A-3 | `make validate` runs every `tests/test_*.py` | `make -n validate` | it does not | revise 1.2's lane |
| A-4 | No make target runs `derive_importlinter.py`, and the root has no `.importlinter` (RISK-2) | searching the `Makefile` and the root | either exists | stop; DEC-4's cell is re-shaped |
| A-5 | A draft row behaves as tried above | repeating the trial | `make check-records` fails on it | revise D-4 |

## Decisions

### D-1 One test module holds the rows to the code
Nothing compares a row with the code. `tests/test_code_records.py` holds one function,
`problems(root)`, that returns one line per fault of the table below, and two tests: the repository
has none, and each fault is named on a temporary tree. Because: DEC-4 allows one test and no script;
a function over a root makes the negative cases cheap; one line per fault is how `check_records.py`
reports. So: a path, read without a trailing slash, holds a file when it is the file or a folder
above it; two paths of one row that hold the same file are no fault; files are found on disk, tracked
or not, so the demo needs no `git add`; a row with an empty `package`, as each bundle row, is judged
by no fault. Trap: no list of paths or excepted files in the test, and nothing outside the standard
library and `pytest`.

| # | Fault | Line |
|---|---|---|
| 1 | a file under no row's paths | `<file>: no component row names it` |
| 2 | a file under the paths of two rows | `<file>: named by <C-a> and <C-b>` |
| 3 | a named path that does not exist | `<C-n>: package: <path> does not exist` |
| 4 | a path that is a whole root, or outside `tools/`, `skills/` and `mods/` | `<C-n>: package: <path> is not inside tools/, skills/ or mods/` |
| 5 | a component with a `package` and an empty `runs_on` | `<C-n>: runs_on: names no node` |
| 6 | a node that no component names | `<DN-n>: no component runs on it` |

### D-2 The rows, their paths and their cells
DEC-1 names the audit's areas and not their paths. The rows are C-10 to C-26 below. Because: the
paths sum to the 120 files with none twice; each is a folder or file two levels down. So: `title` is
one sentence saying what the area does, with no count; `status` `draft`; `confirmation_strength`
`checked`; `confirmation` `pytest tests/test_code_records.py`. The `runs_on` column is the audit's
"Who runs it", which the builder reads against the code. Trap (RISK-6): read each area's entry points
and docstrings, not every file.

| Id | Area | `package` | `runs_on` |
|---|---|---|---|
| C-10 | Scaffold checks and templates | `skills/project-setup` | DN-1 DN-2 DN-3 |
| C-11 | Repo lint | `tools/repo_lint` | DN-1 |
| C-12 | Navigator mod | `mods/navigator` | DN-3 DN-4 |
| C-13 | Other mods | `mods/lawyer-refusals mods/no-poll-loops mods/no-shell-edits mods/quiet-tools mods/rules-first mods/trace-tag` | DN-3 DN-4 |
| C-14 | Lead and stage scripts | `skills/epic-delivery` | DN-3 DN-4 |
| C-15 | Git scripts | `skills/meaningfy-git-workflow` | DN-3 DN-4 |
| C-16 | Roadmap | `tools/roadmap` | DN-1 DN-3 DN-4 |
| C-17 | Rulebook | `skills/rulebook` | DN-3 DN-4 |
| C-18 | Platform tool | `skills/platform-realisation` | DN-3 |
| C-19 | Scenario runner, triggers, Langfuse | `tools/scenarios tools/scenario_run.py tools/trigger_cases.py tools/trigger_run.py tools/trigger_upload.py tools/langfuse_route.py tools/outcome_upload.py` | DN-1 |
| C-20 | Catalogue map, artefact overview | `tools/skill_inventory.py tools/artefact_overview.py` | DN-1 |
| C-21 | Retrospective scripts | `skills/session-retrospective` | DN-3 |
| C-22 | Packaging | `tools/bundle_gen tools/docs_site tools/setup_manifest.py` | DN-1 |
| C-23 | Portfolio facts | `skills/epic-portfolio-review` | DN-3 |
| C-24 | Test mapper | `skills/test-suite-care` | DN-3 |
| C-25 | Small skill helpers | `skills/linkml-engineering skills/formal-reasoning skills/product-discovery skills/stack-operations skills/service-reliability skills/development-style` | DN-3 |
| C-26 | PR trace, spine ids | `tools/pr_trace.py tools/spine_ids.py` | DN-1 |

### D-3 The four nodes
DEC-2 names four runners and not their cells. Rows, `draft`, `reviewed`, confirmation "Read against
the audit's section 1":

| Id | Title | `environment` |
|---|---|---|
| DN-1 | This repository runs the gate and the release. | `skillery` |
| DN-2 | A scaffolded project runs the copied checks in its own gate. | `scaffolded project` |
| DN-3 | A user's Claude Code session runs an installed bundle's scripts and mods. | `user session` |
| DN-4 | The unattended lead claims worktrees and merges code with nobody watching. | `unattended delivery` |

### D-4 Rows are drafts until the owner reads them
An agent may not name a reader, and a present row needs one. Every row is written `draft` and
becomes `present`, with `read_by` and `read_on`, at the reading (task 2.3). Because: drafts keep
`make check-records` green through delivery (A-5), and spec `architecture-records` keeps a record
`draft` until a listed person has read it. Trap: no agent writes
`read_by` before the reading or runs `make page-read`, and no present row is edited.

### D-5 Two Mermaid diagrams, and the table in section 7
DEC-3 asks for two diagrams and names no notation. Each is one `[mermaid]` `flowchart` block typed
into `index.adoc`. Because: the site renders Mermaid and nothing else, as `catalogue-map.adoc` in the
same module shows; an image drawn elsewhere is a second source. So: section 5 answers "who uses
skillery and where does its code run" with the three stakeholders and the four nodes; section 6
answers "what runs where" with one box per node holding the ids and areas of the components that
name it, and no element that is not a row; section 7 is one sentence and an include of
`components.csv`; sections 8 and 9 are unchanged. This departs from `architecture`'s rule of
ArchiMate at L1 and L2, as the owner accepted (`inputs/closing-round.md`, Q1). Trap: no arrow between
components, since no row has `depends_on`.

## Algorithm / approach

`problems(root)`: read `nodes.csv` and `components.csv` with `csv.DictReader`, split `package` and
`runs_on` on spaces, walk `root/tools` and `root/skills` for `*.py`, and collect the lines of D-1
sorted. Worked example: a new `tools/newthing/run.py` gives
`tools/newthing/run.py: no component row names it`; adding `tools/newthing` to C-26 clears it; adding
it to C-22 as well gives `tools/newthing/run.py: named by C-22 and C-26`. Every step is safe to
repeat: the test writes nothing, and the tables are edited by hand.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Each `*.py` under `tools/` and `skills/` lies under the paths of exactly one component row, and every named path exists | state | holds: a file moved inside its area; breaks: a new folder under `tools/` with no row | create: a new file or folder; update: a `package` cell edited; replace: a file moved to another area; delete: a named path removed; bulk or import: a merge that brings files; internal: none | the table `components.csv`, held by the test; this change has no model or service | `test_each_fault_is_named`, an example per path: `no-row` (create, replace, bulk), `two-rows` and `whole-root` (update), `path-gone` (delete) |

The second fact of `inputs/qa.md`, that a component marked as running elsewhere is really shipped,
is no invariant here: it stays reviewed, as the no-gos say.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An assumption of the Context table fails | task 1.1 | its "Then" cell; on a stop the lead reports to the owner and no row is written |
| A file fits no area of D-2 (RISK-3) | fault 1 on the repository | add its path to the row whose sentence covers it, else a new row with its own sentence; never a row named "other"; the lead logs it |
| `develop` adds or moves a Python file during delivery | fault 1 or 3 after the merge | mend the row in the merge commit |
| An untracked or ignored `*.py` lies under `tools/` or `skills/` | fault 1 on that machine | remove the file or give it a row; the test excepts nothing |
| `own-code-gate`'s gate is on `develop` before this merges (RISK-5) | `make validate` after merging `develop` | format the test file and mend its Ruff findings; it gets no entry on the gate's list |
| The read-back fails before the reading | `make check-records` | an agent wrote a present row: set it back to `draft` |
| The owner finds a wrong row at the reading | task 2.3 | correct the draft; the owner reads that row again; `make page-read` only after |
| The docs build fails on a diagram | `make validate` | mend the block; fallback: none needed, the module already builds Mermaid |

## Risks / Trade-offs

- **RISK-1** to **RISK-4**: `inputs/qa.md`; RISK-1 is mitigated by D-1, the others are accepted there.
- **RISK-5** The EPIC runs beside `own-code-gate`, whose reformatting touches every Python file
  (its DEC-5). Likely to bite: low, since this change adds one new Python file and edits none. Harm:
  a red gate on one file. Mitigation: the error matrix row.
- **RISK-6** Scope trap: reading 120 files to write 17 sentences. Mitigation: D-2's trap.
- **RISK-7** Trade-off: the components table shows twice on the page, in sections 7 and 9. Accepted:
  DEC-3 asks for it in 7, and section 9 is the scaffold's shape.

## Open Questions

None.
