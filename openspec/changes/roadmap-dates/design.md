> Derives from: EPIC `roadmap-dates` (`proposal.md`, DEC-1 to DEC-7).

## Context

`tools/roadmap/derive.py` (735 lines) builds the view and the Markdown page from `openspec/roadmap.yaml`
and the change folders; `page.py` renders the HTML from `view.py`. The Markdown Gantt is relative
(`dateFormat X`, bars from appetite units, "not time"). Dated lines already exist: the last run line of
`evidence/clarity-gate.md` (`_RUN`, `_gate_score`) and the archive folder's date (`Changes.archived`).
`branch` is typed today on the initiative and the EPIC, used by no entry of `roadmap.yaml`. The yaml
`summary` is required. GitNexus: every task adds new symbols or edits `derive.render`, `view`,
`_section`; no HIGH result is expected (paste per task).

## Goals / Non-Goals

**Goals:** the four outcomes of the EPIC's outline. **Non-Goals:** the no-gos, a back-fill, a velocity model.

## Decisions

### D-1

**Modules (DEC-1, DEC-3).** `derive.py` is at its size limit of use, so the new logic sits beside it:
`schedule.py` is pure (no file, no clock): `schedule(epics: dict[id, Dated], order) -> Schedule`;
`gantt.py` renders a `Schedule` to Mermaid text. `derive.py` only reads files into `Dated(gate, stages,
archived, target, units, after)` (`gate_date`, `stage_dates`) and calls both. Dates are `datetime.date`,
parsed with `date.fromisoformat`; an invalid calendar date is a source error (error matrix).

### D-2

**Dated lines (DEC-1).** `gate_date`: the date of the last `run <n>, <date>` line of
`evidence/clarity-gate.md`, only when `_gate_score` accepts it (pass, or fail with `Accepted gaps:`
naming a `DEC-`); else none. `stage_dates`: every line `stage <n>, <date>, closed` of
`evidence/stages.md`; a repeated `n` keeps the last; other lines are ignored. Archive date: the folder.

### D-3

**One bar per EPIC (DEC-1, DEC-2).** `a` = gate date, `z` = archive date, else the latest stage date,
else `a`. Archived: one `done` bar a to z; stage marks are `milestone` rows on each stage date. Without
a gate date it is a one-day bar ending on z, note `gate date not recorded`. Not archived: an actual
`active` bar a to z (omitted when z = a; any other bar lasts at least one day, so a same-day gate and archive still draw) and a planned bar z to `end`, `end` = `target`, else the
forecast end (D-4). No gate date and no target: only a forecast bar, else the EPIC is listed under
"not drawn" with the reason. An EPIC with no `evidence/stages.md` and a gate date carries `stage dates
not recorded` (RISK-1).

### D-4

**Forecast (DEC-3, I-3).** `rate` = Σ(archive − gate days) ÷ Σ units over archived EPICs that have both
dates; fewer than 3 such EPICs: no rate, no forecast, and the Gantt says `no forecast: fewer than 3
archived EPICs have both dates`. Days of a forecast = `(units × Σdays + Σunits // 2) // Σunits`, at
least 1 (integer maths, so equal bytes everywhere). Start = the later of the latest end of its
dependencies (actual, target or forecast; none drawn counts as no end) and its own last dated line;
none of the two: the newest date on the whole roadmap. Resolved depth-first over `starts_after` (the
graph is acyclic, validated). Never today. *Why the later of the two:* DEC-3 names each source
alone; taken literally, an EPIC gated after its dependencies would get a forecast before its own
actuals. The later of the two agrees with DEC-3 wherever only one source exists.

### D-5

**Mermaid shape (rabbit-hole of the EPIC).** One chart, `dateFormat YYYY-MM-DD`, `axisFormat %m-%d`,
`todayMarker off`, one `section` per lane (initiative), the lane's EPICs ordered by the shared group
order, then file order (DEC-4); an EPIC overriding the lane group moves within its lane. A bar line
`<id> · <label> :<tag>, t<i>, <start>, <end>` with the label `archived`, `actual`, `target` or
`forecast`; forecast uses tag `crit`, target no tag, so the two read apart; the label is the word, never
colour alone (I-3). Below the chart, one line per EPIC not drawn or with a note. The old relative
chart goes (the EPIC's "two charts or one": one, as Mermaid takes both date-only and the actual bars).
Ids and labels hold no `:` or `#`. Fallback if GitHub does not render it (RISK-4): a table of the
same rows, one function swapped.

### D-6

**Typed keys (DEC-2, DEC-5 to DEC-7).** Schema: EPIC `target` (`^\d{4}-\d{2}-\d{2}$`, calendar-checked
by D-1), `summary` no longer required, both `branch` keys removed. `validate` adds: an EPIC with no
`summary` and no `# EPIC:` title in its proposal is an error. Today no entry types `branch`
(`grep`), so there is nothing to migrate; the check stays in the real-tree test (RISK-3).

### D-7

**Title and branch (DEC-5, DEC-6).** Title: the text after `# EPIC:` on the first such line of the
proposal (open or archived), else the yaml `summary`. Branch: `feature/<id>` while the EPIC is not
archived, else `—`; link `https://github.com/<repository>/pulls?q=is%3Apr+head%3Afeature%2F<id>` when
the file names `repository`, else the branch alone. `EpicRow` gains `branch`, `branch_href`; the
initiative loses `branch`. Both pages (Markdown and HTML) show them; the Gantt is Markdown only.

### D-8

**Stage close line (DEC-1).** One line in `skills/epic-delivery/references/stage-loop.md`, step 6, where
the hand-over note is committed: the same commit adds `stage <n>, <date>, closed` to
`openspec/changes/<id>/evidence/stages.md`. The note stays the PR's last commit, and its template and
parser are untouched. The line is the lead's, in the commit that already exists.

## Algorithm / approach

`load` → `validate` (D-6) → `changes` → per EPIC read `Dated` (D-2) → `schedule` (D-3, D-4) →
`gantt.render` (D-5) → compare with the committed page.

**Example 1.** `a` gated 2026-12-10, stages closed 12-12 and 12-14, archived 12-15: a `done` bar
12-10 to 12-15, milestones 12-12 and 12-14. Three such archived EPICs of 2, 3 and 3 units with 5, 9 and
6 days: rate 20 days ÷ 8 units. `b` (5 units) after `a`, no target, `a` ends 2027-01-10: `(5×20+4)//8 = 13`
days, bar 2027-01-10 to 2027-01-23, `forecast`.

**Example 2.** `y` gated 12-11, stages 1 and 2 closed to 12-14, target 2027-01-31: `active` bar 12-11
to 12-14, then `target` bar 12-14 to 2027-01-31.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Read `date.today()` or git for a bar | Read a dated line | The page must not change overnight (I-1) |
| Type a start or an end date in the yaml | Add a dated line to the change | Only `target` is typed (I-2) |
| Draw a forecast like a fact | Word and `crit` tag | I-3 |
| Fail the build when a forecast moves | Draw it, note a clash | Targets typed by hand outlive forecasts |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | The pages are a function of the tree: no clock, network or git | Holds: two runs a day apart equal. Breaks: a forecast starting at today | create: a new stage log; update: a line edited; replace: a change archived (folder moved); delete: a log removed; bulk: many changes archived; internal: the scheduler | `tests/test_roadmap_dates.py::test_pure`: one tmp-tree mutation per path, run twice with `time.time`, `datetime` today and `socket` patched to raise, no `.git` |
| INV-2 | The only date typed in `roadmap.yaml` is an EPIC's `target` | Holds: `target: 2027-01-31`. Breaks: `started: 2026-12-01` | create: new entry with a date key; update: key added; replace: `target` renamed `due`; delete: none, removing `target` adds no key (reason); bulk: file rewritten; internal: the generator never writes the source | `tests/test_roadmap.py::test_schema_rejects_typed_dates` one case each for create, update, replace, bulk; `test_main_never_writes_source` internal |
| INV-3 | A forecast is labelled and never drawn for an archived EPIC | Holds: `b · forecast`. Breaks: a bar of an archived EPIC labelled forecast | create: a new candidate; update: archive date added; replace: a target replaces a forecast; delete: archive folder removed, EPIC turns forecastable; bulk: many candidates; internal: rate below 3 archived EPICs | `tests/test_roadmap_dates.py::test_forecast_labelled`: every bar line of each mutated tree is checked: the word `forecast` appears iff the bar is a forecast, none for archived |
| INV-4 | No bar starts before its dependencies end unless the dated lines say so | Holds: forecast after a dependency. Breaks: a forecast starting at its own gate date, before its dependency | create: a dependency added; update: a stage date moved later; replace: a dependency swapped; delete: a dependency's log removed (its end falls to the archive or target); bulk: a chain of three; internal: the later-of rule | `tests/test_roadmap_dates.py::test_dependencies_respected`: a property over the forecast bars of each path's tree, plus the actual-overlap example |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| invalid calendar date in a run or stage line or `target` | `date.fromisoformat` | source error naming file and line; nothing written |
| stage log with a malformed line | regex miss | ignored (a log may carry prose) |
| no gate line, no stage log, archived | D-3 | one-day bar, note `gate date not recorded` |
| fewer than 3 archived EPICs with both dates | D-4 | no forecast; the Gantt says why; EPICs listed as not drawn |
| target earlier than its dependencies end | D-3 | bar one day ending on the target, note `target before its dependencies end`; no error |
| EPIC with no summary and no title | `validate` | error; fix: add a `summary` or shape the EPIC |
| yaml still types `branch` | schema | error naming the entry |
| Gantt not rendered on GitHub | owner reads the PR | RISK-4 fallback |

## Risks / Trade-offs

- **RISK-1 Older changes lack a stage log** (certain, bars thinner) → accepted, labelled
  `stage dates not recorded`; back-fill is a later issue.
- **RISK-2 A forecast from few EPICs misleads** (medium) → minimum 3 and the label (I-3).
- **RISK-3 Dropping `branch` breaks a file typing it** (low, none do) → the real-tree test and the
  schema error name the entry.
- **RISK-4 GitHub renders the dated Gantt badly** (low, one view) → owner check (OT-1), table fallback.
- **RISK-5 The lead forgets the stage line** (medium) → the bar misses a mark, not wrong; D-8 puts it
  in the commit the lead already makes; a later check is not in scope.

## Open questions

None for the owner. DEC-7 is by recommendation; OT-2 confirms it.
