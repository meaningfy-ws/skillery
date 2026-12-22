> Derives from: `generated-views` EPIC (`proposal.md`)

## Records touched

None: Skillery keeps no architecture records.

## Context

`QT`, `MK`, `SC`, `F`, `C` are defined in `tasks.md`; "probe n" and "L n" are rows of `evidence/spike.md`,
"case n" and "rule n" of `evidence/contract-cases.md` (CASES), which is part of this PLAN.

### What this change relies on

Rows of "What this change creates for others" in
`openspec/changes/archive/2026-12-22-use-case-requirements/design.md` (UCR, delivered) and
`openspec/changes/source-changes/design.md` (SRC); and decisions of `architecture-coverage` (COV),
`product-discovery` (PD) and `artefact-governance` (GOV). When one moves, re-plan what is beside it.

| Upstream row | Row of `proposal.md#relied-on-from-other-changes` | Used by |
|---|---|---|
| UCR "Use case file" | A-1, A-2 | D-6, 2.1, 2.6 |
| UCR "Templates" | A-3 | D-9, 2.8 |
| UCR "Fixture": the use case file | A-4 | 2.6 |
| SRC "Planned beside present" | A-5 | D-2, 1.1 |
| SRC "`make records-flip CHANGE=<id>`" and its D-7: a later recipe line runs only after exit 0; also in a documentation-only project | A-6 | D-5, 1.6 |
| SRC "Lines of an archived change" | A-7 | D-9, 4.2 |
| SRC "Archive passage" | A-9 | D-9, 4.2 |
| SRC "Watched folder": a generated file under `architecture/` needs a decision line | none | D-6 writes to `build/`, so no page needs one |
| COV `guarded_by`, `mitigated_by`, `kind` | A-10 | D-10, 3.3 |
| PD "The screen kind" | A-11 | D-10, 3.4 |
| GOV "The registry", "The lint and the overview" | A-12 | D-11, 4.4 |

## Goals / Non-Goals

**Goals:** `proposal.md#success-measure`. **Non-Goals:** `proposal.md#no-gos`.

## Decisions

### D-1 The generator's output
`derive_importlinter.py`, standard library, reads `components.csv` (`csv.DictReader`, `utf-8-sig`) and
renders the text by CASES rules 1 to 6. Line 1 is the marker. The scaffold's own `.importlinter` loses
nothing: its I/O ban and the order of its layer folders stay as contracts, and those folders need no
row. Because: DEC-4; all 33 cases ran on a real scaffold.

### D-2 The rows that count
Present and planned rows both give contracts, and a package may import what any of its rows lists.
A package that may be absent (planned, or moving away) is optional in the exhaustive line and a
wildcard in the others (rules 4, 6). Because: the owner's answer of 2026-12-22; an absent module
named plainly is an error (L6, L7), a wildcard that matches nothing is not (L10).

### D-3 The package form
A live row's `package` is empty (then rule 2) or `<root>.<name>` (CASES, *Input errors*); a project
whose components sit deeper leaves it empty. Only this script checks the form.

### D-4 Arguments, modes, exit codes
`derive_importlinter.py <components.csv> <root> <.importlinter> [--check | --overwrite |
--if-generated]`; one pure function `render(rows, root) -> str`. An absent table has no row. First
match wins:

| State | Write | `--check` |
|---|---|---|
| the table or `.importlinter` unreadable or not UTF-8; a failed write | `derive-importlinter: cannot read (write) <path>`, exit 2 | same |
| an input error | `components.csv: <id or row n>: <field>: <message>` each, exit 1 | same |
| no kept row; the file absent or without the marker | silent, exit 0 | same |
| no kept row; the file has the marker | `.importlinter: generated, but no row has a package; add one or restore the hand-owned file`, exit 1 | same |
| kept rows; the file has no marker | `.importlinter: hand-written; move its rules to components.csv, then make architecture-derive OVERWRITE=1`, exit 1; `--overwrite` writes; `--if-generated`: silent, exit 0 | the line, exit 1 |
| kept rows; the text differs or the file is absent | writes, silent, exit 0 | `.importlinter: stale; run make architecture-derive`, exit 1 |
| kept rows; the text is equal | silent, exit 0 | same |

An exit other than 0 writes nothing.

### D-5 Make and scaffold
In `MK`, `DERIVE` = `python3 scripts/quality/derive_importlinter.py
architecture/modules/architecture/examples/components.csv $(PACKAGE_NAME) $(REPO_ROOT)/.importlinter`:
- `architecture-derive` runs it, with `--overwrite` only when `OVERWRITE` is exactly `1`:
  `$(if $(filter-out 1,$(or $(OVERWRITE),0)),,--overwrite)`;
- `check-architecture` runs it with `--check` before `lint-imports`;
- `records-flip` ends with `[ ! -f scripts/quality/derive_importlinter.py ] || $(DERIVE) --if-generated`.

`SC` renders the script where `CODE=1` (product and library). Because: a flip changes the text; a
documentation-only project has `records-flip` but no script; a hand-written file must not fail an
archive that already flipped its rows: `check-architecture` names it.

### D-6 The copy step
`docs/stage_use_cases.py <use-cases.csv> <repo root> <out>`, standard library:
1. Reads the table (`utf-8-sig`; absent: no row) and takes each distinct non-empty `file`, sorted.
   Exit 1 with `use-cases.csv: <id or header>: <field>: <message>` for a missing `id`, `status` or
   `file` column, a `file` not of the form `architecture/use-cases/<folder>/spec.md`, `<folder>`
   matching `^[a-z0-9][a-z0-9-]*$`, or a missing file that a present row names. One that only planned
   or draft rows name is skipped.
2. Recreates `<out>` and copies each file unchanged to
   `<out>/modules/architecture/pages/use-cases/<folder>.adoc`.
3. Always writes `<out>/modules/architecture/nav-use-cases.adoc`: `* Use cases`, then
   `** xref:use-cases/<folder>.adoc[]` each; empty when no file was copied.

Silent, exit 0; an unreadable input or a failed write: one line, exit 2. Because: probes 1, 13, 14.
So: it writes no `antora.yml`, whose `nav` would replace the whole site's (probe 12).

### D-7 Antora wiring
- `docs/package.json.tmpl` pins `"@antora/collector-extension": "1.0.3"`; both playbooks require it.
- `docs/antora.yml.tmpl`: a second `nav` entry `modules/architecture/nav-use-cases.adoc`;
  `ext.collector.run.command` = `python3 docs/stage_use_cases.py
  architecture/modules/architecture/examples/use-cases.csv . build/use-cases`;
  `ext.collector.scan.dir` = `build/use-cases` (git-ignored). `SC` renders the script where `WITH_DOCS=1`.
- `build-docs` passes `--log-failure-level=warn`. So an include that does not resolve
  (`example$<table>.csv` with no such file) fails the build: `target of include not found`, exit 1.
  Without the flag it exits 0 and the page shows "Unresolved include directive"; a table with its
  header only passes (`architecture-coverage`, `evidence/spike.md#missing-include`).
- `ci/docs.yaml.tmpl` runs `make install-antora` before `make build-docs`. Because: that job
  publishes the site and installs no extension today, so it fails (probe 19); assumed in scope.

### D-8 Tests
- Each test copies `F` or scaffolds into `tmp_path` and seeds rows there; `F` is not edited.
- import-linter 2.16 joins `requirements-quality.txt` and CI's `pip install`, so its tests never skip.
  In a scaffold a stub `uv` drops `run` and runs the rest from the folder of `sys.executable`.
- The two Antora builds (2.6, 2.7) run only with `RUN_ANTORA=1`, as they download packages: CI skips
  them, the stage check does not.

### D-9 Prose
| File | In | Out |
|---|---|---|
| `architecture-guardrails.md`, before *When to add tiers* | "With a `package` in `components.csv`, `make architecture-derive` writes `.importlinter`; the tiers, steps and contracts below are for a project without one. An exception is a `depends_on` entry; a shared top-level module (`config.py`) is a row." | " and passes on an empty skeleton because every layer name is optional"; "Never write contracts from intuition."; the "assumptions (…)" item; "drop optional names that now exist, add contracts for new components," |
| `spec-stewardship/SKILL.md`, *Records at archive* | a change of `components.csv`, the flip included, may rewrite `.importlinter`: the decision line names both | "; archive blocks on invalid deltas"; "(like codegen, with a CI sync-check)" |
| the two use case templates | "no Markdown links, tables or HTML comments; cite identifiers": in the White's first Purpose placeholder `<…>`; in the Blue's opening comment `<!-- … -->`, with "leave this comment out" before it | nothing |

### D-10 The queries
Seven files `QT/quality/records-*.rq`, names, texts and counting rule in
`evidence/spike.md#the-queries`; line 1 is the question, line 2 `# Run: make records-rdf, then uv run
sparqlquery build/architecture.ttl --queryfile scripts/quality/<file>`. A draft row never counts. `SC`
renders them where `CODE=1`. Because: DEC-11; `make check-setup` compares only files directly in
`scripts/quality/`. So: no target, no script.

### D-11 The registry rows
In `C`, the registry of GOV, the row `layer-contract` is replaced and `use-case-pages` is added after it:

```csv
layer-contract,Layer contract of the code (hand-written while no component has a package),.importlinter,cosmic-python,,,components,architecture-derive,layers integrity-guard,
use-case-pages,Use case pages of the docs site,build/use-cases/modules/architecture/pages/use-cases/*.adoc,project-setup,,,use-cases use-case-files,build-docs,,Built with the site and never committed
```

`make artefact-overview` then rewrites `docs/development/architecture-artefacts.md`. Because: DEC-12.

## Algorithm / approach

Worked example: CASES, *The whole text*. **Anti-pattern:** looking on disk for which package exists;
the file follows from the table alone.

## Invariants

Confirmed by the owner, 2026-12-22 (`inputs/qa.md`). "Table" is `components.csv`; the `layers` line is
that of the contract `components`.

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | With a kept row, `--check` exits 0 only when `.importlinter` is exactly what `render` gives | state | table edited, file derived; a line of the file edited, the check silent | create: a row added; update: a row or the file edited; replace: either pasted over; delete: a row or the file removed; bulk or import: rows pasted; internal: a flip | service: `derive_importlinter.py` | one property over the six, `test_check_passes_only_on_the_rendered_text` |
| INV-2 | The `layers` line names each kept component row once | state | C-1 present and planned on `orders`, named once; a planned row not named | create: a row added; update: `status` or `package` edited; replace: the table pasted over; delete: a row removed; bulk or import: rows pasted; internal: a flip | service: `render` | one property over the six, `test_layers_line_names_each_kept_row_once` |
| INV-3 | After the copy step, `<out>` holds one page per distinct existing `file` of `use-cases.csv` and no other | state | two rows, one file, one page; a removed file's page lingers | create: a row and file added; update: a `file` cell edited; replace: the table pasted over; delete: a row or file removed; bulk or import: rows pasted; internal: the last build's `<out>` | service: `stage_use_cases.py` | one property over the six, two successive states on one `<out>`: `test_pages_match_the_table` |
| INV-4 | An `.importlinter` without the marker changes only under `--overwrite` | history | first component row added, the file kept; a hand-written `ignore_imports` lost | create: first row added; update: a row edited; replace: the table pasted over; delete: the last row removed; bulk or import: rows pasted; internal: the derive after a flip | service: `derive_importlinter.py` | one property over the six, `test_hand_written_file_is_kept` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A bad row or header | `render`; CASES, *Input errors* | D-4, exit 1 |
| A planned row added while shaping makes the file stale | `--check` | derive in the same commit, with the decision line (D-9), or leave `package` empty until the code comes |
| Two present rows share a package | none | their `depends_on` add up |
| The derive fails after a flip | `make` | `records-flip` fails, the tables stay flipped; fix the cause, run `make architecture-derive` |
| A firm package absent from the code; a top-level module in no row | import-linter | cases 23, 7 |
| The copy step exits 1 or 2 | the collector | the build fails, its line shown (probe 18) |
| A page links a removed use case; a use case raises an Asciidoctor warning | warn level | the build fails naming it (probe 17) |
| A page includes a table that is absent | warn level | the build fails naming the target (D-7); add the table with its header |
| An existing project lacks the lines of D-5, D-7 | none | no check, no page; the changelog gives each line |
| A project has no `screens.csv`, or its pinned schema lacks a relation of D-10 | none | `serves` returns every White use case, `guarded_by` every contract, `mitigated_by` nothing; the changelog says so |

## Risks / Trade-offs

RISK-1 to RISK-5: `proposal.md#risks`. The planner's:
- **RISK-6** A planned row merged before its code already allows its imports on every branch, and an
  import it drops passes until the flip. Likely, low. Accepted: the owner's answer to DEC-4.

## Open Questions

For the owner, with the answer assumed: the install step in `ci/docs.yaml.tmpl` (in scope); the seven
queries (yes); that `Starts after` names three more changes (yes, DEC-12).
