> Derives from: `source-changes` EPIC (`proposal.md`)

## Records touched

None of a project: Skillery keeps no architecture records. Cited, each from
`openspec/changes/<change>/proposal.md#key-decisions`: `architecture-records` DEC-1 (the folder),
DEC-2 (one CSV table per kind), DEC-10 (`status`, `realised_by`); `use-case-requirements` DEC-6 (the
guard follows the use case link); `integrity-guard` DEC-4, DEC-5 (finding kinds, decision lines);
`living-specification` DEC-4, DEC-5 (fit test, ride-along).

## Context

Paths below: `T` = `architecture/modules/architecture/examples/`, `P` =
`architecture/modules/architecture/pages/`, `S` =
`skills/project-setup/assets/templates/quality/`. The guard (`S/check_test_integrity.py`) is pure
rules over `(path, old, new)` texts plus one git reader; it lifts by a line holding a decision id and
the path (F-1). `S/check_records.py <tables-dir> <schema>` (from
`architecture-records`) validates the tables against `quality/architecture-records/records.yaml`
with LinkML, then ids and references. A branch is `feature/<id>`, a task branch
`feature/<id>-t<n>-<m>` (`skills/meaningfy-git-workflow/references/branch-lifecycle.md`). Prose headroom, 2026-12-20: `spec-stewardship` 18,610 bytes;
`living-specification` is capped at a 6,144-byte body by its own plan. Facts F-n, spike results
included: [`inputs/qa.md`](inputs/qa.md#facts-found-while-reading-verified-2026-12-20).

## Goals / Non-Goals

**Goals:** the proposal's Success measure. **Non-Goals:** its No-gos.

## Decisions

### D-1 The source finding
In `findings()`, after the scenario branch (K4) and before the gate-config branch, a path starting
with `architecture/` or `model/` (constant `SOURCE = ("architecture/", "model/")`) gives one finding
`source changed` at its first differing line, or line 1 when deleted. `lift()` lifts it only from the
branch's own lines (D-3), never from a change that sits untouched on the base. Because: DEC-2; a use
case file matched by K4 first keeps its one finding; an open change naming a shared table must not
lift an unrelated edit to it. So: one constant, one branch, one line set.

### D-2 Accepted decisions
Pure `decision_findings(old, new)` on `T/decisions.csv` texts: for each base row whose `status` is
`present`, the first tree row with the same `id` that differs in any of the base's columns, or no
such row, gives `accepted decision rewritten: <id>` at the tree row's line (the base row's line when
removed). A column added to the table is not a rewrite. Pure `present_files(old)` maps each present
row's `file` cell, joined to `P`, to its id; `read()` parses the base copy of `decisions.csv` only
when it or a path under `P` changed and, for a changed path in that map, adds the same finding at its
first differing line. `lift()` lifts a finding whose `what` starts with `accepted decision rewritten`
only from an own line that also holds its ADR id and `wording only`. Both come on top of D-1's
finding. Because: DEC-3; F-6 says a replaced decision needs no edit. So: rows read with
`csv.DictReader`; a base table that is absent, unparsable or without `id` or `status` gives no
finding; an unparsable tree table exits 2.

### D-3 The branch's own lines
`read()` also returns the own lines: the commit messages since the merge base, and the lines of each
path in its name list that is `openspec/changes/<x>/design.md`, `openspec/changes/<x>/evidence/decisions-log.md`
or the same under `openspec/changes/archive/<x>/`, present in the tree (added or changed since the
merge base). Source findings (D-1, D-2) lift only from them; other kinds keep the guard's line set.
Because: DEC-4; an archive PR adds the archived `design.md`, so its lines are own. So: an archive
made before the merge base is never read; a repair PR lifts by its commit message.

### D-4 The archive step
`S/flip_records.py <change-id> <tables-dir> <changes-dir>`, standard library:
1. Id not matching `^[a-z0-9]+(-[a-z0-9]+)*$`: `records-flip: CHANGE=<id> is required`, exit 2.
   `<changes-dir>/<id>/` exists, or no folder under `<changes-dir>/archive/` whose name matches
   `^\d{4}-\d{2}-\d{2}-<id>$`: `records-flip: <id> is not archived`, exit 2. No `<tables-dir>`:
   exit 0, silent.
2. For each of the seven tables of `architecture-records`, sorted by name, present: read bytes,
   decode `utf-8-sig` (remember the BOM), keep the line ending (CRLF when the header line has one,
   else LF); iterate `io.StringIO(text, newline="")` once, keeping its lines, and parse that
   iterator with `csv.reader`, mapping each record to its physical lines by `reader.line_num`.
3. Header without `id`, `status` or `realised_by`: skip the table. Each record with `status` exactly
   `planned` and `realised_by` exactly the id: status becomes `present`; that record alone is written
   again by `csv.writer` with the table's line ending (no terminator when it was the last line and had
   none); print `<table>: <id>: planned -> present`.
4. A table with a flipped record is written, BOM first when it had one, with `newline=""`, to a
   temporary file in its folder, then `os.replace`d.
Exit 0. Because: DEC-5, F-5. So: no cell is executed; `realised_by` stays as history.

### D-5 The claimed-row rule
`check_records.py` takes an optional third argument `<changes-dir>`. When it is a folder, after the
reference step, each row that passed the schema with status `planned` and a `realised_by` that is no
sub-folder name of it other than `archive` prints `<table>: <id>: realised_by: names no open
change`. No argument or no folder: the rule is skipped. The schema already requires one kebab-case
`realised_by` on a planned row. Because: DEC-8. So: a shaping branch that plans rows for a change
adds that change's `proposal.md` on the same branch, or keeps the rows `draft`.

### D-6 The fit check
`S/check_fit.py [BASE [CHANGE]]`, standard library, BASE default `develop`:
1. Change id: CHANGE, else the branch from `git rev-parse --abbrev-ref HEAD` matched by
   `^feature/([a-z0-9-]+?)(-t\d+-\d+)?$`. No id, or no `openspec/changes/<id>/proposal.md`: exit 0,
   silent.
2. Kind: the first word, lowercased, without punctuation, of the first non-blank, non-comment line
   under `## Kind`; none: `check-fit: <id>: no kind in proposal.md`, exit 2. Not `development`: exit 0.
   Appetite: the first size word (`TINY` to `HUGE`) of the first line under `## Appetite`, else none.
3. Changed paths: as the guard (diff since the merge base, untracked included); git failures exit 2,
   `check-fit: cannot read: <reason>`.
4. For each path, sorted: under `architecture/use-cases/`, or `T/use-cases.csv`, skip. Under
   `architecture/`: any other `*.csv` directly under `T`, or any path under `P`, always fails; any
   other file fails unless covered. Under `model/`: fails unless covered.
   Covered: the appetite is TINY or SMALL and a line under `## What Changes` holds `ride-along` and
   the path, the file name or its stem as a whole token. Failure line:
   `<path>: needs an architecture shape: <id> is a development change` (`modelling` for `model/`).
Exit 1 on any line. Because: DEC-6; a ride-along may add a contract field or a slot, never a
record row or a page; a use case's standing row goes with its file (`use-case-requirements`).

### D-7 Wiring
`tiers.tsv` row after `records`: `fit	make	check-fit	off	advisory	enforced	Fit of a development change
to the source`. `Makefile.tmpl`: `check-fit: ## Check that a development change keeps to its kind`
running `python3 scripts/quality/check_fit.py $(BASE) $(CHANGE)`; `records-flip: ## Set an archived
change's planned records present (CHANGE=<id>)` running `python3 scripts/quality/flip_records.py
"$(CHANGE)" architecture/modules/architecture/examples openspec/changes`, no tier row (an archive
step, as `roadmap`); `check-records` gains the argument `openspec/changes`. `scaffold.sh` renders
both scripts beside `check_records.py`. Because: DEC-7.

### D-8 Skill text
| File | Edit | Bytes |
|---|---|---|
| `living-specification/SKILL.md` | *Statuses* gains "A planned row turns present when the change it names is archived (`spec-stewardship` runs the step)."; a block *Changing the source*: a change names each source file it edits, and each table its archive flips, in a decision line of its `design.md`; a present ADR is never rewritten, a new ADR names it under `supersedes`; a fix that alters no meaning says `wording only` | about +480; body at most 6,144, else cut text the same skill states twice |
| `spec-stewardship/SKILL.md` | Overview: where a project keeps `architecture/`, its records, use cases and `model/` are the truth it cares for; lifecycle bullet *Records at archive*: `make records-flip CHANGE=<id>` after `openspec archive`, before `make fix-spec-links`, running no Confirmation; grooming: a planned row naming no open change is removed or claimed by a change; the rule of change cited from `living-specification` | about +650, within 18,610 |
Because: DEC-10. So: neither text uses a phrase `living-specification` claims as its own: "fit test
asks", "ride-along", "draft, planned and present" (or "or present"), "four lifetimes".

### D-9 Tests
Each test file builds its tree in `tmp_path` from constants and, for the guard and the fit check, a
git repository with `develop` as base, as `tests/test_check_test_integrity.py` does. Tests assert
path, record, finding text up to the reason, and exit code. The `check_records.py` rule needs LinkML:
its tests skip without it, as that file's other tests; the acceptance runs them at 1.12.1.

### D-10 Archived spec deltas
K4's third glob gives way to: the path's parts are `openspec`, `changes`, `<x>`, `specs` and at
least one more, `<x>` not `archive`. So `openspec/changes/archive/<date>-<id>/specs/...` is no
finding; the deleted open copy and `openspec/specs/` edits still are, lifted as today. Because: F-3.

## Algorithm / approach

Worked example. `add-cache` (development, SMALL) realises DR-3. On `feature/shape-cache`, an
architecture change `shape-cache` writes DR-3 planned, `realised_by` `add-cache`, and
`openspec/changes/shape-cache/design.md` holds `D-2
architecture/modules/architecture/examples/drivers.csv`, a file the branch adds: the guard lifts it;
the branch also adds `add-cache`'s `proposal.md`, so `check-records` passes. On `feature/add-cache`, `design.md` holds `D-5
architecture/modules/architecture/examples/drivers.csv: flipped at archive`; the build adds no row, so
`check-fit` is silent. At the close: full gates, `openspec archive add-cache`, `make records-flip
CHANGE=add-cache` prints `drivers.csv: DR-3: planned -> present`; the archive PR's guard reads D-5
from `openspec/changes/archive/<date>-add-cache/design.md` (D-3). All three scripts read or rewrite
deterministically: safe to rerun (INV-2).

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Rewrite whole tables at the flip | Rewrite only flipped records | F-5: unrelated rows change |
| Let `realised_by` lift a finding | A decision line names the file | DEC-2: a row cannot grant itself leave |
| Run a Confirmation from a cell | Rely on the full gates | DEC-5 |
| Edit a present ADR to mark it replaced | A new ADR's `supersedes` | DEC-3 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | The archive step changes only the `status` of records planned by its change: every other record's bytes are unchanged, and a flipped record's other cells parse equal (its quoting may be normalised) | holds: DR-3 turns present, DR-4's `"Quoted"` title keeps its quotes; breaks: DR-4 loses them | create: none; update: one run; replace: none; delete: none; bulk or import: one run over several tables; internal: none | one property `test_flip_changes_only_its_rows` over generated tables (quoted, multi-line cells, cells holding `\r`, `\x0c` or `\u2028`, CRLF, BOM, last line without newline), asserting the flip happened |
| INV-2 | Running the archive step twice equals running it once | holds: the second run prints nothing; breaks: it flips rows again or rewrites a file | update: a second run; internal: a rerun after a failed commit; create, replace, delete, bulk or import: none | one property `test_flip_twice_is_flip_once` over the same generated tables covers both paths, since a rerun after a failed commit is a second run on the flipped tree |
| INV-3 | Once `check-records` passes, no planned row names an archived or missing change | holds: DR-3 names open `add-cache`; breaks: DR-5 names `old-idea` | create: a row naming an unshaped change; update: `realised_by` edited; replace: a table pasted over; bulk or import: rows pasted from a spreadsheet; delete: a change folder removed (cut); internal: `openspec archive` moves the folder with no flip | the check reads final state, so `test_planned_row_without_open_change_fails` covers create, update, replace, bulk; `test_cut_change_fails` covers delete; `test_archived_without_flip_fails` covers internal |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The `file` cell is not relative to `P` | the builder reads the `file` slot in `quality/architecture-records/records.yaml` before 1.3 | join as the schema states; a `D-n` in the log |
| Git cannot be read (no repository, unknown BASE) | non-zero git exit in `read()` or D-6 step 3 | guard: its existing exit 2; fit check: `check-fit: cannot read: <reason>`, exit 2 |
| Base `decisions.csv` absent, unparsable, or without `id` or `status` | DictReader fields, `csv.Error` | no accepted-decision finding |
| A tree table cannot be parsed (`csv.Error`) | exception in the guard or the step | `<path>: cannot parse`, exit 2 |
| A shaping branch plans a row for a change not yet shaped | D-5 | the row stays `draft`, or the change's `proposal.md` lands on the same branch |
| The flip was forgotten and `develop` fails `check-records` | D-5 on the next branch | a repair PR flips the rows; its commit message names each table (D-3) |
| `CHANGE` empty or malformed; change still open | D-4 step 1 | exit 2, nothing written |
| Table lacks `status` or `realised_by` | header | skipped; `check-records` reports it |
| The step stops mid-write | temporary file and `os.replace` | each table whole or untouched; rerun (INV-2) |
| Not on `feature/<id>` and no `CHANGE` (CI, detached head) | D-6 step 1 | silent exit 0 |
| Proposal has no kind | D-6 step 2 | exit 2 naming the change |
| Two open changes plan one row | git conflict on the line | the second rebases; a row names one change |
| A realising change named no table, so the archive PR's finding is unlifted | the guard | the lead adds the decision line to the archive commit message |
| Archived copies match K4 (F-3) | task 1.4's test | D-10's match |

## Risks / Trade-offs

Main session defaults, shown to the owner (`inputs/qa.md` Q-10):
- **RISK-1** A cut change leaves planned rows on `develop`. Possible, low. Mitigated: DEC-8 names them.
- **RISK-2** `check_test_integrity.py`, `Makefile.tmpl`, `scaffold.sh`, `tiers.tsv` and
  `check_records.py` are edited by five other EPICs. Likely, low. Accepted: the second to land rebases.
- **RISK-3** A wrong ride-along declaration passes `check-fit`. Possible, medium. Accepted until MA 3.
- **RISK-4** F-3: every archive PR fails the guard on its archived copies. Certain today, high.
  Mitigated here: D-10, task 1.4; `integrity-guard` is not edited.

Found while planning, open until the closing round (below):
- **RISK-5** `living-specification`'s body exceeds 6,144 bytes with D-8's text. Possible, low.
- **RISK-6** The claimed-row tests skip in CI, which has no LinkML. Likely, low.

## Open Questions

For the closing round, each with its recommendation: RISK-5, recommend cutting text that skill
states twice, with no `over_budget` entry; RISK-6, recommend accepting, since the acceptance runs
those tests at 1.12.1. DEC-1 and DEC-9 are listed for the owner at the close. None blocks delivery.
