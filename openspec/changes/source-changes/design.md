> Derives from: `source-changes` EPIC (`proposal.md`)

## Records touched

None: Skillery keeps no architecture records. Cited from each change's folder:
`architecture-records` DEC-1, DEC-2, DEC-10, its uniqueness rule (at most one present and one
not-present row per id), its readers list and its task 1.2 fixture (the seven tables: its `design.md`,
D-2 Tables and classes); `integrity-guard` DEC-4, DEC-5;
`living-specification` DEC-4, DEC-5.

## Context

Paths below: `T` = `architecture/modules/architecture/examples/`, `P` =
`architecture/modules/architecture/pages/`, `S` =
`skills/project-setup/assets/templates/quality/`. The guard (`S/check_test_integrity.py`) is pure
rules over `(path, old, new)` texts plus one git reader; it lifts by a line holding a decision id and
the path (F-1); fix PR #767 precedes stage 1 (DEC-4). `S/check_records.py
<architecture-dir> <schema>` (`architecture-records`) validates the tables against
`quality/architecture-records/records.yaml` with LinkML, then ids, uniqueness and references. A
branch is `feature/<id>`, a task branch `feature/<id>-t<n>-<m>`
(`skills/meaningfy-git-workflow/references/branch-lifecycle.md`). Prose headroom, 2026-12-20:
`spec-stewardship` 18,610 bytes; `living-specification` is capped at a 6,144-byte body by its own
plan. Facts F-n: [`inputs/qa.md`](inputs/qa.md#facts-found-while-reading-verified-2026-12-20).

## Goals / Non-Goals

**Goals:** the proposal's Success measure. **Non-Goals:** its No-gos.

## Decisions

### D-1 The source finding
In `findings()` of `S/check_test_integrity.py`, after the `K4_GLOBS` test and before the branch
giving `gate config changed`, a path starting
with `architecture/` (constant `SOURCE = ("architecture/",)`; the model and the use cases are in it) gives one finding
`source changed` at its first differing line, or line 1 when deleted. `lift()` lifts it only from the
branch's own lines (D-3), never from a change that sits untouched on the base. Because: DEC-2; an
open change naming a shared table must not lift an unrelated edit to it.

### D-2 Present records and the read-back
Pure `record_findings(path, old, new, archived)` over a table directly under `T` (`archived`: the ids
of changes archived on the branch, D-3). **Meaning cells:** every column of the base header except
`status`, `realised_by`, `read_by` and `read_on`; a column added is not a change. A row's key is its
id and its class, present or not present (the uniqueness rule). A tree row's base row is the base row
of its key, except that a present tree row whose base holds a planned row of its id with
`realised_by` in `archived` has that planned row as base row (the archive's replacement).
- `present record rewritten: <id>`: a present tree row whose base row is present and differs in a
  meaning cell; in `decisions.csv` also a present base row with no present tree row (at its line).
  Lifted only by an own line holding the path, the id and `wording only`.
- `read-back void: <id>`: a planned or present tree row whose base row differs in a meaning cell
  and whose `read_on` is not a later ISO date than the base row's. No line lifts it; a newer
  `read_on` clears it. A wording fix needs both.
- Prose: `present_files(old)` maps each present ADR's `file` cell, joined to `P`, to its id; a
  changed path in it gives `present record rewritten: <id>` at its first differing line.
- `readers changed`: `architecture/readers.txt` (constant `READERS`) changed, at the first
  differing line; lifted only by an own line holding the path and `readers`.
All come on top of D-1's, at the tree row's line. `csv.DictReader`; the base is parsed only when
that table or a path under `P` changed; a base table absent, unparsable or without `id` or `status`
gives no record finding; an unparsable tree table exits 2. Because: DEC-3, DEC-14, F-6.

### D-3 The branch's own lines
`read()` also returns the own lines and `archived`: the commit messages since the merge base, and the
lines of each path in its name list that is `openspec/changes/<x>/design.md`,
`openspec/changes/<x>/evidence/decisions-log.md` or the same under `openspec/changes/archive/<x>/`,
present in the tree; `archived` holds each such archived `<x>` without its `YYYY-MM-DD-` prefix.
Source findings lift only from own lines; other kinds keep the guard's. Because: DEC-4. So: an
archive before the merge base is never read; a repair PR lifts by its commit message.

### D-4 The archive step
`S/flip_records.py <change-id> <tables-dir> <changes-dir>`, standard library:
1. Id not matching `^[a-z0-9]+(-[a-z0-9]+)*$`: `records-flip: CHANGE=<id> is required`, exit 2.
   `<changes-dir>/<id>/` exists, or no folder under `<changes-dir>/archive/` matches
   `^\d{4}-\d{2}-\d{2}-<id>$` exactly: `records-flip: <id> is not archived`, exit 2. No
   `<tables-dir>`: exit 0, silent.
2. For each of the seven tables listed there, sorted by name, present: read bytes,
   decode `utf-8-sig` (remember the BOM), keep the line ending (CRLF when the header line has one,
   else LF); iterate `io.StringIO(text, newline="")` once, keeping its lines, and parse that
   iterator with `csv.reader`, mapping each record to its physical lines by `reader.line_num`.
3. Header without `id`, `status` or `realised_by`: skip the table. Two present, or two not-present,
   records of one id: `<table>: <id>: duplicate id`, exit 2, before any table is written. "Its row":
   status exactly `planned`, `realised_by` exactly the id.
   - New row (its row, no present row of the id): status becomes `present` in place; prints
     `<table>: <id>: planned -> present`.
   - Replacing row (its row and a present row of the id): the present row's lines give way to its
     row with status `present`; its row's own lines are removed; prints `<table>: <id>: planned ->
     present, replaces present`.
   - A planned row of another change, a draft row, a present row with no planned row of this change:
     untouched. An ADR naming another under `supersedes` has its own id: a new row; the ADR it names
     is untouched (F-6).
   A written record goes through `csv.writer` with the table's line ending; the file's last line
   keeps or lacks its terminator as before.
4. A table with a written record is written, BOM first when it had one, with `newline=""`, to a
   temporary file in its folder, then `os.replace`d.
Exit 0. Because: DEC-5, F-5. So: no cell is executed; `realised_by` stays as history.

### D-5 The claimed-row rule
`check_records.py` takes an optional third argument `<changes-dir>`. When it is a folder, after the
reference step, each row that passed the schema with status `planned` and a `realised_by` that is no
sub-folder name of it other than `archive` (empty names none) prints `<table>: <id>: realised_by: names no open
change`. No argument or no folder: the rule is skipped. Because: DEC-8. So: a shaping branch that
plans rows for a change adds that change's `proposal.md` on the same branch, or keeps the rows draft.

### D-6 The fit check
`S/check_fit.py [BASE [CHANGE]]`, standard library, BASE default `develop`:
1. Change id: CHANGE, else the branch from `git rev-parse --abbrev-ref HEAD` matched by
   `^feature/([a-z0-9-]+?)(-t\d+-\d+)?$`. No id, or no `openspec/changes/<id>/proposal.md`: exit 0.
2. Kind: the first word, lowercased, without punctuation, of the first non-blank, non-comment line
   under `## Kind`; none: `check-fit: <id>: no kind in proposal.md`, exit 2. Not `development`: exit 0.
   Appetite: the first size word (`TINY` to `HUGE`) of the first line under `## Appetite`, else none.
3. Changed paths: as the guard (diff since the merge base, untracked included); git failures exit 2,
   `check-fit: cannot read: <reason>`.
4. For each path, sorted: `T/use-cases.csv` or a path under `architecture/use-cases/`, skip. Under
   `architecture/model/`: fails unless covered. Under `architecture/`: any other `*.csv` directly
   under `T`, or any path under `P`, always fails; any other file fails unless covered. Any other
   path, `openspec/specs/` included, is not looked at.
   Covered: the appetite is TINY or SMALL and a line under `## What Changes` holds `ride-along` and
   the path, the file name or its stem as a whole token. Failure line:
   `<path>: needs an architecture shape: <id> is a development change` (`modelling` under
   `architecture/model/`).
Exit 1 on any line. Because: DEC-6; a use case and its standing row go with its spec delta.

### D-7 Wiring
`tiers.tsv` row after `records`: `fit	make	check-fit	off	advisory	enforced	Fit of a development change
to the source`. `Makefile.tmpl`: `check-fit: ## Check that a development change keeps to its kind`
running `python3 scripts/quality/check_fit.py $(BASE) $(CHANGE)`; `records-flip: ## Make an archived
change's planned records present (CHANGE=<id>)` running `python3 scripts/quality/flip_records.py
"$(CHANGE)" architecture/modules/architecture/examples openspec/changes`, no tier row (an archive
step, as `roadmap`); `check-records` gains the argument `openspec/changes`. `scaffold.sh` renders
both scripts beside `check_records.py`. Because: DEC-7.

### D-8 Skill text
| File | Edit | Bytes |
|---|---|---|
| `living-specification/SKILL.md` | *Statuses* gains "At the archive of the change it names, a planned row replaces the present row of its id, or becomes present (`spec-stewardship` runs the step)."; a block *Changing the source*: a change adds a planned row of a present row's id, never edits it; it names each source file it edits, and each table its archive touches, in a decision line of its `design.md`; a present ADR is replaced by a new ADR naming it under `supersedes`; a `wording only` fix is read back again | at most +540; body over 6,144: drop the ADR and `wording only` clauses (D-2 enforces them) |
| `spec-stewardship/SKILL.md` | Overview: where a project keeps `architecture/`, its records, use cases and model are truth it cares for; lifecycle bullet *Records at archive*: `make records-flip CHANGE=<id>` after `openspec archive`, before `make fix-spec-links`, running no Confirmation; grooming: a planned row naming no open change is removed or claimed; the rule of change cited from `living-specification` | at most +620, within 18,610 |
Because: DEC-10. So: neither text uses a phrase `living-specification` claims as its own: "fit test
asks", "ride-along", "draft, planned and present" (or "or present"), "four lifetimes".

### D-9 Tests
Each test copies the fixture project of `architecture-records` (`tests/fixtures/sample-project/`)
into `tmp_path`, without editing the shared files, and adds only the rows and change folders its case needs; the guard and fit-check
tests make it a git repository with `develop` as base, as `tests/test_check_test_integrity.py` does.
Tests assert path, record, finding text up to the reason, and exit code. CI installs LinkML 1.12.1
(`architecture-records`), so the `check_records.py` tests run there.

### D-10 The model's home
`scaffold.sh` keeps `architecture/model/` (seed `architecture/model/schema.yaml`) in place of
`model/` (its messages and the Script-tier NOTE follow); `Makefile.tmpl`, which has no model
target today, gains `MODEL_DIR ?= architecture/model`, and the `generate-models` recipe the skills
give reads `$(MODEL_DIR)/schema.yaml`. `quality/setup-manifest.json` is regenerated by `make bundles`
(`conformance-and-drift` D-3), so a repository still on `model/` gets
`architecture/model/schema.yaml:1: files: missing` from `check-setup`. The path `model/` becomes
`architecture/model/` in: `conceptual-modelling` (`SKILL.md`, `assets/workflows/modelling.workflow.json`),
`linkml-engineering` (`references/generation-and-templates.md`), `project-setup` (`SKILL.md`,
`references/interview.md`, `references/modernizing-existing-projects.md`, which also names
`MODEL_DIR`; `assets/templates/agentic/AGENTS.md.tmpl`), `architecture`
(`assets/workflows/architecting.workflow.json`); the build first runs `grep -rn "model/" skills/`
and moves any other hit naming the project's model folder. A text grows only by the longer path,
except `modernizing-existing-projects.md` (+200 bytes at most). Because: DEC-9. So: nothing moves
an existing repository's files.

## Algorithm / approach

Worked example, on the fixture copy (DR-3 present). `add-cache` (development, SMALL) changes DR-3
and adds DR-8. On `feature/shape-cache`, an architecture change adds a planned DR-3 beside the
present one and a planned DR-8, both `realised_by` `add-cache`, read back; that `shape-cache` change's `design.md` holds
`D-2 architecture/modules/architecture/examples/drivers.csv`, which lifts `source changed`; both
planned rows are new, so D-2 finds nothing else; the branch adds `add-cache`'s `proposal.md`, so
`check-records` passes. On `feature/add-cache`, `design.md` holds `D-5 <that path>: flipped at
archive`; the build adds no row, so `check-fit` is silent. At the close: full gates, `openspec
archive add-cache`, `make records-flip CHANGE=add-cache` prints `drivers.csv: DR-3: planned ->
present, replaces present` and `drivers.csv: DR-8: planned -> present`; the archive PR's guard reads
D-5 from the archived `design.md` and compares the present DR-3 with the base's planned DR-3 (D-2,
D-3): only `source changed`, lifted. All three scripts are deterministic (INV-2).

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Rewrite whole tables at the flip | Write only its rows | F-5: unrelated rows change |
| Edit a present row to plan a change | Add a planned row of the same id | DEC-1 |
| Let `realised_by` lift a finding | A decision line names the file | DEC-2 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | The archive step changes only its rows: other records keep their bytes; a replaced present row is gone; the record written has its row's cells, status `present` (quoting may be normalised) | holds: DR-3 replaced, DR-4's `"Quoted"` title keeps its quotes; breaks: DR-4 loses them, or two DR-3 remain | create: none; update: one run; replace: one run replacing rows; delete: that run removing planned lines; bulk or import: one run over several tables; internal: none | one property `test_flip_changes_only_its_rows` over generated tables (new and replacing rows, quoted, multi-line cells, cells holding `\r`, `\x0c` or `\u2028`, CRLF, BOM, last line without newline), asserting the flip happened |
| INV-2 | Running the archive step twice equals running it once | holds: the second run prints nothing; breaks: it writes a file again | update: a second run; internal: a rerun after a failed commit; create, replace, delete, bulk or import: none | one property `test_flip_twice_is_flip_once` over the same tables covers both paths, since a rerun after a failed commit is a second run on the written tree |
| INV-3 | Once `check-records` passes, no planned row names an archived or missing change | holds: DR-3 names open `add-cache`; breaks: DR-5 names `old-idea` | create: a row naming an unshaped change; update: `realised_by` edited; replace: a table pasted over; bulk or import: rows pasted from a spreadsheet; delete: a change folder removed (cut); internal: `openspec archive` moves the folder with no flip | the check reads final state, so `test_planned_row_without_open_change_fails` covers create, update, replace, bulk; `test_cut_change_fails` covers delete; `test_archived_without_flip_fails` covers internal |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Git cannot be read (no repository, unknown BASE) | non-zero git exit in `read()` or D-6 step 3 | guard: its existing exit 2; fit check: `check-fit: cannot read: <reason>`, exit 2 |
| Base table absent, unparsable, or without `id` or `status` | DictReader fields, `csv.Error` | no record finding |
| A tree table cannot be parsed (`csv.Error`) | exception in the guard or the step | `<path>: cannot parse`, exit 2 |
| A `read_on` is no ISO date | `date.fromisoformat` fails | not later: `read-back void` stays; `check-records` names the cell |
| A shaping branch plans a row for a change not yet shaped | D-5 | the row stays draft, or the change's `proposal.md` lands on the same branch |
| The flip was forgotten and `develop` fails `check-records` | D-5 on the next branch | a repair PR flips the rows; its commit message names each table (D-3) |
| `CHANGE` malformed, change open, an id repeated, a table without `status` or `realised_by` | D-4 steps 1, 3 | exit 2, nothing written; the last: skipped |
| The step stops mid-write | temporary file and `os.replace` | each table whole or untouched; rerun (INV-2) |
| No `feature/<id>` and no `CHANGE` (CI); no kind | D-6 steps 1, 2 | silent exit 0; exit 2 naming the change |
| Two open changes plan one id | `check-records`' uniqueness rule | the second waits for the first's archive, then rebases |
| A realising change named no table, so the archive PR's finding is unlifted | the guard | the lead adds the decision line to the archive commit message |

## Risks / Trade-offs

Main session defaults, shown to the owner (`inputs/qa.md` Q-10):
- **RISK-1** A cut change leaves planned rows on `develop`. Possible, low. Mitigated: DEC-8 names them.
- **RISK-2** `check_test_integrity.py`, `Makefile.tmpl`, `scaffold.sh`, `tiers.tsv` and
  `check_records.py` are edited by five other EPICs. Likely, low. Accepted: the second to land rebases.
- **RISK-3** A wrong ride-along declaration passes `check-fit`. Possible, medium. Accepted until MA 3.

- **RISK-4** (planner) `living-specification`'s body passes 6,144 bytes with D-8's text. Possible,
  low. Mitigated: D-8's named cut; no `over_budget` entry (`skill-budget.yaml`, `creating-skills.md`).
- **RISK-5** (planner) A repository still on `model/` is outside `SOURCE`, so its model edits go
  unwatched until it moves. Likely, medium. Mitigated: `check-setup` reports the drift (D-10);
  accepted: no second watched path.

## Open Questions

Where an external model consumed at a pinned version sits (inside `architecture/model/` or apart) is
open for the owner. None blocks delivery.
