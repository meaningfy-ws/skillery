> Derives from: `source-changes` EPIC (`proposal.md`)

## Records touched

None: Skillery keeps no architecture records. Read, not changed:
`architecture-records` DEC-1, DEC-2, DEC-14, DEC-15 and its schema,
`quality/architecture-records/records.yaml`; the living spec `test-integrity-guard`.

## Context

`S` = `skills/project-setup/assets/templates/quality/`; `T` =
`architecture/modules/architecture/examples/`; `P` = `architecture/modules/architecture/pages/`.
The guard, `S/check_test_integrity.py`, is pure rules over `(path, old, new)` plus one git reader,
`read()`; `lift()` accepts any line holding a decision id and the path. Branches are `feature/<id>` and, per task, `feature/<id>-t<n>-<m>`.

### What this change relies on

A-1 to A-6 (`proposal.md`): A-1 for D-1, D-6; A-2 for D-7, D-8; A-3 for D-3; A-4 for D-4, D-6; A-5 for
D-8; A-6 for D-5, D-7, D-9.

### What this change creates for others

`generated-views` can rely on these rows; its own reasons are in its `proposal.md`.

| What | Where | Contract |
|---|---|---|
| Planned beside present | DEC-1, D-2 | A change adds a planned row; a present row keeps its meaning cells and its status until that row replaces it. Deleting a present row is allowed under a line, an ADR's excepted |
| `make records-flip CHANGE=<id>` | `Makefile.tmpl`, D-7 | Runs `scripts/quality/flip_records.py`; one line per row on stdout; a second run prints nothing, exit 0; exit 2 writes nothing. A later recipe line runs only after exit 0 |
| Lines of an archived change | D-3 | A decision line in a change archived on the branch lifts any finding on its path, `.importlinter` (`gate config changed`) included |
| Watched files | D-1, D-3 | Every file under `architecture/`, a generated one too, and each file a present row of the base names, is `source changed` and needs a line the branch itself added, or one of a change it archived |
| Planned row, open change | D-5 | `make check-records` fails a planned row naming no folder of `openspec/changes/` |
| Archive passage | `spec-stewardship/SKILL.md`, bullet *Records at archive*, D-8 | The one home of the archive step |
| Tier row `fit` | `tiers.tsv`, after `specs`; D-6 | `check-fit`: off, advisory, enforced; it passes `architecture/model/generated/`, no other generated file |
| Model folder | `architecture/model/`, `MODEL_DIR` | D-10 |

## Goals / Non-Goals

**Goals:** the proposal's Success measure. **Non-Goals:** its No-gos.

## Decisions

### D-1 The source finding
In `findings()`, right after the `old == new` test, a path starting with `architecture/` (constant
`SOURCE`), or held by the new optional argument `named` (D-2), gives one finding, `source changed`, at
its first differing line, or line 1 when deleted. No other rule of the guard runs on it, so a
`.feature` or `.py` file there gives this finding only. Because: DEC-2; one rule per file, and the
stricter lift. So: `lift()` takes an optional third argument, the own lines (D-3), and lifts a source
finding from those only.

### D-2 Present records and the read-back
A new pure function `record_findings(path, old, new, archived, pages)`, which `read()` calls beside
`findings()`. `read()` loads once: `archived`, the ids of the archived changes in the tree (date
prefix dropped); `pages`, each file a present row of the base `decisions.csv` names (its `file`
cell joined to `P`) with that row's id; and `named`, the `file` cells, normalised (`./x` is `x`), of
the present rows of every other `*.csv` of the base directly under `T` that has the column. A cell
starting with `https://` names no file. In every table directly under `T`, whichever change added it:
- **Text:** a row's cells in the base header's columns but `status`, `realised_by`, `read_by` and
  `read_on`; an added column is no change. **Reading:** a base row whose `read_on` is an ISO date,
  whatever its status; so a draft never read has none.
- **Rewrite,** per present base row. Present rows of its id in the tree: each one's text must equal
  that of a present base row of its id, or of a planned one with `realised_by` in `archived`. None,
  but another row of its id: a rewrite. No row of its id: a rewrite in `decisions.csv` only.
- **Void,** per tree row, against the readings of its id; a present base row's does not count for a
  row that is not present, unless the tree has no present row of the id. Void when there is a
  reading, none has the row's text, and `read_on` is not later than the latest; a draft with an
  empty `read_on` is never void.

Every case is a row of the outline "A row in the base and in the tree"
(`specs/source-changes/spec.md`); the reason printed for each finding not lifted is there too.

| Finding | At line | Lifted by |
|---|---|---|
| `source changed` | D-1 | an own line with the path |
| `present record rewritten: <id>` | the tree row; none left: its base line | an own line with the path, the id and `wording only` |
| the same, on a file in `pages` that changed or is gone | as D-1 | the same |
| `read-back void: <id>` | the tree row | nothing |
| `readers changed`, for `architecture/readers.txt` | as D-1 | an own line with the path and, outside it, the word `readers` |

Ids match as whole tokens, by the guard's `holds()`: `DR-30` lifts nothing of `DR-3`. The decision id
on the line is not the record's own: `ADR-0001 wording only` alone lifts nothing. A base table that
is absent, unparsable or lacks `id` or `status` gives no record finding and names no file; a tree table that lacks one
the base has cannot be parsed (error matrix). Because: DEC-3, DEC-14. So: a wording fix needs its line and a new reading.

### D-3 The branch's own lines
`read()` returns two line lists. **Own:** the commit messages since the merge base; the lines
`added()` finds since the merge base in `design.md` and `evidence/decisions-log.md` of each open
change; and every line of these two files in each folder under `openspec/changes/archive/` absent at
the merge base. **All:** own plus both files of every open change, as today. A source finding lifts from own, every other finding
from all. Because: DEC-4; an old line naming a shared table must not lift an unrelated edit. So:
`test_decision_in_open_change_log_lifts_but_archive_does_not` changes meaning (D-9).

### D-4 The archive step
`S/flip_records.py <change-id> <tables-dir> <changes-dir>`, standard library:
1. An id not matching `^[a-z0-9]+(-[a-z0-9]+)*$`: `records-flip: CHANGE=<id> is required`, exit 2.
   `<changes-dir>/<id>/` exists, or no folder of `<changes-dir>/archive/` matches
   `^\d{4}-\d{2}-\d{2}-<id>$`: `records-flip: <id> is not archived`, exit 2. No tables folder: exit 0.
2. Read every `*.csv` file directly in `<tables-dir>`, sorted by name, before writing any (the folder
   is the table list: `check_records.py` is not in every project, D-7): UTF-8 with the BOM remembered, the header's line ending kept; `csv.reader` over the lines of
   `io.StringIO(text, newline="")`, each record mapped to its lines by `line_num`.
3. A header without `id`, `status` or `realised_by`: skip the table. Two present, or two not-present,
   records of one id: `<table>: <id>: duplicate id`, exit 2.
4. For each row planned with `realised_by` equal to the id: with no present row of its id, `status`
   becomes `present` in place, and it prints `<table>: <id>: planned -> present`. With one, the
   present row's lines give way to this row with status `present`, the planned lines go, and it
   prints `<table>: <id>: planned -> present, replaces present`. Only a changed record goes through
   `csv.writer`; it takes the line terminator, or its absence, of the place it is written in, and
   every other line keeps its own, so a file whose last line went may end in a terminator (INV-1).
5. Write each changed table to a temporary file in its folder, then `os.replace` it.
Because: DEC-5. So: safe to rerun (INV-2); no cell is executed; `realised_by` stays as history; an
ADR named under `supersedes` is not touched.

### D-5 The claimed-row rule
`check_records.py` accepts a third argument, the changes folder. `main` then adds the failures of a new
pure function `unclaimed_rows(data, changes)`: a planned row whose non-empty `realised_by` is no
sub-folder of it, `archive` excepted, fails with field `realised_by` and message `names no open
change`. An empty cell is already the schema's failure. No argument, or no such folder: no rule.
Only `main` is edited: `check()` keeps its signature for `render_records.py`. Because: DEC-8.

### D-6 The fit check
`S/check_fit.py [BASE [CHANGE]]`, standard library, BASE default `develop`:
1. The change is CHANGE, else the branch name matched by `^feature/([a-z0-9-]+?)(-t\d+-\d+)?$`. None,
   or no `openspec/changes/<id>/proposal.md`: exit 0, silent (an archived change is done).
2. HTML comments, multi-line ones too, are removed from `proposal.md` first. The kind is the first
   word under `## Kind`, lowercased, no punctuation. None, or not one of `architecture`, `modelling`,
   `development`, `general`: `check-fit: <id>: no known kind in proposal.md`, exit 2. Not
   `development`: exit 0. A ride-along counts only when the first size word under `## Appetite` is
   `TINY` or `SMALL`.
3. The changed paths are the guard's: the diff since the merge base, untracked files included.
4. Each path under `architecture/`, sorted:

| Path | Result |
|---|---|
| `T/use-cases.csv`, or under `architecture/use-cases/` or `architecture/model/generated/` | passes |
| any other file directly under `T`, `risks.csv` and a table a later change adds included, or under `P` | fails |
| any other, the rest of `architecture/model/` included | fails, unless a ride-along covers it |

A ride-along is a line under `## What Changes` that starts, after an optional `- `, with
`` `<file>`: ride-along `` as a whole word; `<file>` is the full path, or the path below
`architecture/model/`. It covers that file only; the element (`Customer`, slot `nickname`) follows
as prose, which no script reads (RISK-3). The failure line is `<path>: needs an architecture shape: <id> is a
development change`, with `a modelling shape` for the model; exit 1. Because: DEC-6.

### D-7 Wiring
`tiers.tsv` gains, after `specs`: `fit`, `make`, `check-fit`, `off`, `advisory`, `enforced`, "Fit of a
development change to the source". `Makefile.tmpl` gains `check-fit` (`python3
scripts/quality/check_fit.py $(BASE) $(CHANGE)`) and `records-flip` (`python3
scripts/quality/flip_records.py "$(CHANGE)" architecture/modules/architecture/examples
openspec/changes`, no tier row), and `check-records` passes `openspec/changes`. `scaffold.sh` renders
`check_fit.py` for code archetypes, and `flip_records.py` in `scaffold_openspec`, so exactly where
`openspec/` is, a documentation-only project included: `project_specs.py` is there too, and one
archive order serves every project. Because: DEC-5, DEC-7, DEC-8, A-2.

**The registry.** `C` =
`skills/project-setup/assets/templates/architecture/modules/architecture/examples/artefacts.csv`, of
`artefact-governance`, whose lint fails on a tier row that no registry row cites. Only when `C` is on
`develop` at the last rebase (else that change adds the ids): each row whose `path` starts with
`architecture/` gains `integrity-guard` in `checks`, and `fit` too, except `use-cases`,
`use-case-files` and `model-files`, which D-6 passes unread.

### D-8 Skill text
| File | Edit | Bytes, at most |
|---|---|---|
| `living-specification/SKILL.md` | *Statuses*: what a planned row becomes at the archive (`spec-stewardship` runs the step). New *Changing the source*: the rule of change in the spec's words ("Stewardship covers the whole source"), and that a new ADR replaces a present one by `supersedes`. Quick Start and *Fit test and ride-along*: D-6's form, "`schema.yaml`: ride-along, optional `nickname` slot of `Customer`" | +640, body at most 6,144; over it, drop the ADR clause |
| `spec-stewardship/SKILL.md` | Overview: where a project keeps `architecture/`, its records, use cases and model are truth it cares for. Lifecycle bullet *Records at archive*: `make records-flip CHANGE=<id>` once the absorbed files are groomed (A-2, 4), in place of making the planned `use-cases.csv` rows present by hand; the row of a removed use case is still deleted by hand; then `make specs-project` and `make fix-spec-links`. With no use cases, right after `openspec archive`. Grooming: a planned row naming no open change is removed or claimed. The rule of change cited from `living-specification` | +620 |

Because: DEC-10. So: `spec-stewardship` states no rule of change of its own.

### D-9 Tests
Each test copies `tests/fixtures/sample-project/` into `tmp_path` and never edits the shared files;
guard and fit tests make it a git repository with base `develop`. The old archive test (D-3) keeps
its assertions, its archived file moves into the base commit, and it is renamed
`test_decision_in_change_archived_before_base_does_not_lift`. CI's job `validate` runs all. Because:
DEC-11, DEC-12.

### D-10 The model's home
`scaffold.sh` keeps `architecture/model/` with its seed in place of `model/`; its messages follow.
`Makefile.tmpl` gains `MODEL_DIR ?= architecture/model`; the recipe in `linkml-engineering` gains
`SCHEMA = $(MODEL_DIR)/schema.yaml`. `make bundles` regenerates `quality/setup-manifest.json`, which
makes `check-setup` report the drift. The navigator globs become `architecture/model/**`. Because:
DEC-9. So: no existing repository's file moves.

When `artefact-governance` is on `develop` first, its `MODEL_DIR ?= model` takes this default, and its
recipes, already in `Makefile.tmpl`, use the variable, so `linkml-engineering` gains no `SCHEMA` line;
in `C` (D-7) the paths of `model` and `model-files` become `architecture/model/schema.yaml` and
`architecture/model/generated/*`; the modelling gate `examples` becomes `architecture/model/instances/**`.

## Algorithm / approach

Worked example, on a fixture copy (DR-3 present). `add-cache` (development, SMALL) changes DR-3 and
adds DR-8.
1. On `feature/shape-cache`, an architecture change adds a planned DR-3 beside the present one and a
   planned DR-8, both `realised_by` `add-cache`, read back, and `add-cache`'s `proposal.md`. Its
   `design.md` holds `D-2 T/drivers.csv` (path in full), which lifts `source changed`. Merged.
2. On `feature/add-cache`, `design.md` holds `D-5 T/drivers.csv: flipped at archive`. The build
   edits no row, so `check-fit` is silent.
3. At the close, in A-2's order, `make records-flip CHANGE=add-cache` prints `drivers.csv: DR-3: planned
   -> present, replaces present` and `drivers.csv: DR-8: planned -> present`.
4. The present DR-3 has the text of the base's planned DR-3, whose change is archived: only `source
   changed`, lifted by D-5 from the archived `design.md`. `check-records` passes: the planned rows
   left, DR-2, DR-7 and UC-B1.2, name the open `add-rate-limit`.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Rewrite whole tables at the flip | Write only its rows | INV-1 |
| Edit a present row to plan a change | Add a planned row of the same id | DEC-1 |
| Let `realised_by` lift a finding | A decision line names the file | DEC-2 |
| Plan and flip a replacing row in one pull request | Merge the planned row first | D-2 needs it in the base |

## Invariants

Owner, 2026-12-22: "Confirm all three: INV-1, INV-2 and INV-3 stand as written, each with its named
tests." (`inputs/qa.md`, Q-11.)

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | The archive step changes only its rows: every other record keeps its bytes, a replaced present row is gone, the written record has its planned row's cells and status `present` | history | holds: DR-3 replaced, DR-4's `"Quoted"` title keeps its quotes; breaks: DR-4 loses them, or two DR-3 remain | create: none; update: a new row; replace: a replacing row; delete: the planned lines removed; bulk or import: several tables in one run; internal: none | service: `flip_records.py` | one property over the four, `test_flip_changes_only_its_rows`: generated tables with new and replacing rows, quoted and multi-line cells, `\r`, `\x0c`, `\u2028`, CRLF, BOM, no last newline |
| INV-2 | Running the archive step twice equals running it once | state | holds: the second run prints nothing; breaks: it writes a file again | create: none; update: a second run; replace: a second run on a replaced row; delete: none; bulk or import: none; internal: a rerun after a failed commit | service: `flip_records.py` | one property over the three, `test_flip_twice_is_flip_once` |
| INV-3 | Once `check-records` passes, no planned row names an archived or missing change | state | holds: DR-2 names open `add-rate-limit`; breaks: DR-5 names `old-idea` | create: a row added; update: `realised_by` edited; replace: a table pasted over; delete: a change folder removed; bulk or import: rows pasted; internal: `openspec archive` with no flip | service: `check_records.py` | create, bulk: `test_planned_row_without_open_change_fails`; update: `test_reclaimed_row_fails`; replace: `test_replaced_table_fails`; delete: `test_cut_change_fails`; internal: `test_archived_without_flip_fails` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Git cannot be read, or BASE is unknown | non-zero git exit | guard: its exit 2, as today; fit check: `check-fit: cannot read: <reason>`, exit 2 |
| A tree table cannot be parsed | guard: `csv.Error`, or no `id` or `status` column (it decodes any bytes); step: `csv.Error`, `UnicodeDecodeError` | `<path>: cannot parse`, exit 2, nothing written |
| A tree row's `read_on` is no ISO date | `date.fromisoformat` | not later, so `read-back void` stays |
| The step stops mid-write | `os.replace` per table | each table is whole; rerun (INV-2) |
| The archive aborted, exit 0 | the change is still open | D-4 step 1, exit 2; `spec-stewardship`, archive step 2, restores and archives again |
| The flip was forgotten | D-5 on the next branch | a repair branch runs the step, a commit message names each table; until then the guard still accepts other edits of the table |
| A replacing row is planned and flipped on one branch | `present record rewritten` | land the planned row in its own pull request first |
| The line naming a file merged before the branch, or never written | `source changed` not lifted | a commit message or a new log line names the id and the file |
| A row is planned for a change not yet shaped | D-5 | the row stays draft, or that change's `proposal.md` lands with it |
| Two open changes plan one id | the uniqueness rule of `check-records` | the second waits for the first's archive |
| No `feature/<id>` and no `CHANGE`, as on a detached CI checkout | D-6 step 1 | silent, exit 0 |

## Risks / Trade-offs

RISK-1 to RISK-3 are main session defaults (`inputs/qa.md`, Q-10); RISK-4 to RISK-7 are the planner's.
- **RISK-1** A cut change leaves planned rows on `develop`. Possible, low. Mitigated by D-5.
- **RISK-2** Open changes edit the same files (`proposal.md`, Starts after). Likely, low. Accepted: the second to land rebases.
- **RISK-3** A wrong ride-along declaration passes `check-fit`. Possible, medium. Accepted until model changes are classed (No-gos).
- **RISK-4** `living-specification` passes 6,144 bytes after the upstream edits and D-8. Possible, low. Mitigated by D-8's named cut.
- **RISK-5** A repository still on `model/` is not watched, and the navigator does not see its model phase. Likely, medium. Accepted: `check-setup` reports it, and its workflow file can `extends` the glob; no second watched path.
- **RISK-6** An open change moves what A-1 to A-6 rely on before stage 1. Possible, medium. Mitigated: the lead re-reads them then, and a moved row re-plans the decisions beside it.
- **RISK-7** An existing repository copies the new scripts but keeps its `Makefile`: no `check-fit`, no `records-flip`, and D-5 off, all silent, since `check-setup` compares no target. Likely, medium. Mitigated: task 4.7 names the three edits.

## Open Questions

For the owner; none blocks planning, and the first blocks delivery.
- Which project has its records read back (the precondition)? None is named today.
- Where does an external model at a pinned version sit? Assumed: out of scope.
- Does the guard watch `architecture/model/generated/`? Assumed: yes; `check-fit` does not.
- Does `check-fit` gate in the CI job of `artefact-governance` at Critical? Assumed: no; it is silent
  there (error matrix) and blocks in `make check-all`. To gate, that job must pass `CHANGE`.
