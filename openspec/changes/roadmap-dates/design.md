> Derives from: EPIC `roadmap-dates` (`proposal.md`, DEC-1, DEC-2, DEC-4 to DEC-7).

## Records touched

Living specs `roadmap`, `epic-delivery`; `openspec/schemas/roadmap-schema.yaml`.

## Context

`tools/roadmap/derive.py` renders the Markdown page, the only one with a Gantt; `page.py` the HTML. An
archived EPIC leaves the yaml once no open proposal names it. On 2026-12-22, 49 of 97 archive folders have
a passing gate line.

## Decisions

### D-1 Modules and shared types (DEC-1, DEC-2)
`schedule.py` is pure (no file, no clock) and holds three frozen dataclasses; dates are `datetime.date`.

| Type | Fields |
|---|---|
| `Dated`, an EPIC or an archive folder | `gate`, `archived`, `target`: `date \| None`; `stages: dict[int, date]`; `after: list[str]`; `built: bool` (a stage has every task checked) |
| `Bar` | `actual`, `planned`: `tuple[date, date] \| None`; `stages: dict[int, date]`; `notes: list[str]`, in D-3's order |
| `Schedule` | `bars: dict[str, Bar]`, one per EPIC of the yaml; `newest: date \| None`, of all gate, stage and archive dates in both arguments |

`derive.py` reads the arguments of both functions:
- `schedule(epics: dict[str, Dated], archive: list[Dated]) -> Schedule`: the yaml's entries, every
  archive folder.
- `gantt(plan: Schedule, lanes: list[tuple[str, list[tuple[str, str, str]]]]) -> list[str]`, in `gantt.py`: a
  lane is the initiative's title and its `(id, position label, tag)` in D-5's order.

### D-2 Dated lines (DEC-1)
`stage_dates(folder)`: every `stage <n>, <date>, closed` in `evidence/stages.md`; a repeated `n` keeps the
last; other lines are ignored. `gate_date(folder, first_stage)`: the date of the last passing run line of
`evidence/clarity-gate.md` not later than the first stage date, if there is one. A run passes when
`_gate_score`, given the log up to the next run line, returns a score. So a later failed run, or a new
gate during delivery, moves no start.

`log_date_errors(folder)` applies `date.fromisoformat` to every run line, stage line and archive folder
name, and returns `<path>:<line>: invalid date <text> — fix: correct the date` (no `<line>` for a folder).
`_source_errors` calls it for every folder; an error stops the run before the two readers.

### D-3 Bars (DEC-1, DEC-2)
`a` = the gate date, else the first stage date, else the archive date. `z` = the archive date, else the
latest of the stage dates, else `a`. A dependency's **end** is its archive date, else its `target`.

| Bar | Drawn for | From, to |
|---|---|---|
| actual | every EPIC with one of these dates | `a` to `z`; a gated EPIC shows its gate day |
| planned | an EPIC not archived, with a `target` | its **start** to the `target` |

**Start:** the later of its dependencies' latest known end and its own `z`; with neither, `newest`. When
`target` ≤ start, or nothing gives a start (`newest` is `None`), the bar starts the day before the target.
A bar is drawn at least one day wide (end = start + 1); a dependent uses the true end.

| Note | Condition |
|---|---|
| `gate date not recorded` | archived or `built`, no gate date |
| `stage dates not recorded` | archived or `built`, no stage date |
| `target not after its planned start` | `target` ≤ start, equal included |
| `target set while <id> has no end` | a `target`, and a dependency without an end |

`<id>` is the first such dependency in `starts_after`.

### D-5 Mermaid (DEC-4)
One chart: `dateFormat YYYY-MM-DD`, `axisFormat %m-%d`, `todayMarker off`; a `section` per lane; EPICs in
the shared groups' order, then file order; `<i>` counts them across lanes. Per EPIC, in this order:

| Line | Text |
|---|---|
| actual | `<id> · <position label> :<tag>t<i>, <start>, <end>` |
| stage | `<id> · stage <n> :milestone, m<i>_<n>, <date>, 0d` |
| planned | `<id> · target :p<i>, <start>, <end>`, with no tag |

The tag is today's rule, by position: `done, ` archived; `active, ` delivering or delivered; else none, so
none for a deferred or waiting EPIC. The heading becomes `## Timeline`; the relative chart and both "not
time" sentences go, and with them `units`, `_UNITS` and their test: nothing else uses them. Above the
chart: `Dates are read up to <newest>. A target is the owner's.`; when `newest` is `None`, the first
sentence is `No date is recorded yet.`

With no bar at all, only the chart is left out. Below, one line per EPIC with a note, `<id>: <note>;
<note>`; an EPIC with neither bar always has one, `<id>: not drawn`, then `; <note>` for each note.

### D-6 Yaml keys (DEC-2, DEC-5 to DEC-7)
Schema: `target` (string, `^\d{4}-\d{2}-\d{2}$`), `summary` optional, no `branch` key. PyYAML turns an
unquoted date into a `date` and raises `ValueError` on `2027-02-30`, so `load` uses a `SafeLoader`
subclass that keeps timestamps as text; `_source_errors` checks each `target`'s calendar date.

### D-7 Title and branch (DEC-5, DEC-6)
`epic_title(epic, found)`: the text after `# EPIC:` in the proposal, open or archived, else the yaml
`summary`. `_epic_row` puts it in `EpicRow.summary`; `render`'s table prints `row.summary`, not
`e['summary']`. `_log` uses it for the yaml's EPICs only; an unlisted folder keeps `""`.
`_source_errors` reports an EPIC with neither (`validate` sees no folder).
`EpicRow` gains `branch` (`feature/<id>`, `None` once archived) and `branch_href`
(`https://github.com/<repository>/pulls?q=is%3Apr+head%3Afeature%2F<id>`, `None` without `repository`).
A deferral reason found only in a shaped EPIC's `summary` moves to its initiative's `notes`.

### D-8 Stage line (DEC-1)
One sentence in `stage-loop.md`, step 2, where the lead commits a task: the commit of the stage's last
task adds the line, with the pages `make roadmap` regenerates. Because: under `local-gates`
`merge-ready.sh` refuses a merge when a file other than the note and the pages changed after the gates.

### D-9 Rewritten tests (DEC-4 to DEC-7)
All run in `make test`. These lines lift the integrity guard's findings:
- D-9 · `tests/test_roadmap.py`: the pinned page proves the dated Gantt; the no-appetite test keeps its
  dash and loses its unit; `test_appetite_units_display_scale` goes with `units`; `test_deterministic`
  becomes `test_pure`; the schema tests stop typing `branch`.
- D-9 · `tests/test_roadmap_page.py`: the two tests that type an initiative `branch` prove that none is
  shown. The deferred-or-waiting test keeps every assertion, with a gate line in its fixtures.

## Algorithm / approach

`load` → `_source_errors` → `Dated` → `schedule` → `gantt` → page.

**Example 1.** `a`: gate 2026-12-10, stages 12-12 and 12-14, archived 12-15: a `done` bar 12-10 to 12-15,
two milestones. `b` after `a`, no date of its own, target 12-28: a `target` bar 12-15 to 12-28.
**Example 2.** `d`, deferred, gated 12-05; `e` after `d`, no date: `d` has an untagged bar on 12-05; `e` is
`not drawn`. With a target, `e` has a bar from `newest` and the note `target set while d has no end`.
**Example 3.** `y`: gate 12-11, last stage 12-14, gated again 12-22, target 2027-01-31: `active` 12-11 to
12-14, then `target` 12-14 to 01-31.

### Anti-patterns

One row: the others would repeat a decision above.

| Don't | Do instead | Why |
|---|---|---|
| Tag an open bar `active` because it has dates | Tag by position | A deferred EPIC has dates too |

## Invariants

INV-1, INV-2 and INV-4 are I-1, I-2 and I-4 of `inputs/qa.md`; I-3 went with the forecast.

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | The pages are a function of the tree: no clock, network or git | state | holds: two runs a day apart are equal; breaks: a target bar that starts today | create: a stage log; update: a line edited; replace: a change archived; delete: a log removed; bulk or import: many archived; internal: the scheduler | service, `derive` | `test_roadmap.py::test_pure[path]`: two runs equal, clock and `socket` raising, no `.git` |
| INV-2 | The only date in `roadmap.yaml` is an EPIC's `target` | state | holds: `target: 2027-01-31`; breaks: `started: 2026-12-01` | create: an entry with a date key; update: a key added; replace: `target` renamed `due`; delete: none; bulk or import: a file rewritten; internal: the generator | model, the schema | `test_roadmap.py::test_schema_rejects_typed_dates[path]`; internal: `test_main_never_writes_source` |
| INV-4 | No bar starts before its dependencies end, or while one has no end, unless the dated lines say so or a `target` does, with its note | state | holds: `b`'s target bar starts on `a`'s end; breaks: `b`'s target bar beside an `a` with no end and no note | create: a dependency added; update: a stage date moved; replace: a dependency swapped; delete: a dependency's target removed; bulk or import: a chain of three; internal: the later-of rule | service, `schedule` | `test_roadmap_dates.py::test_dependencies_respected[path]` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Invalid calendar date in a run or stage line, or a folder name | `log_date_errors` | source error naming file and line; exit 1, nothing written |
| Invalid calendar date in `target` | `_source_errors` | the same, naming the entry |
| No passing run, or none before the first stage date | `gate_date` | no gate date; D-3's next source |
| Archive date before `a` | D-3 | a one-day bar on the archive date |
| No summary and no title | `_source_errors` | error; fix: add a `summary` |
| `branch` typed | schema | error naming the entry |

## Risks / Trade-offs

- **RISK-1** Older changes lack a stage log (certain) → accepted, labelled; gated again during delivery,
  such a change starts at the new gate.
- **RISK-4** GitHub renders the chart badly (low) → OT-1; fallback: `gantt.py` prints a table.
- **RISK-5** The lead forgets the stage line (medium) → a missing mark, never a wrong bar. The date is the
  end of building: a fix pass after it does not move it.
