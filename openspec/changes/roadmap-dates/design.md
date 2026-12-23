> Derives from: EPIC `roadmap-dates` (`proposal.md`, DEC-4 to DEC-6, DEC-8 to DEC-10).

## Records touched

Living specs `roadmap`, `branch-lifecycle`; `openspec/schemas/roadmap-schema.yaml`.

## Context

`derive.load` → `_source_errors` → `view` (a `View` of `tools/roadmap/view.py`) → `page.render_html` writes the
HTML page. `derive.render` writes the Markdown page and holds the only Mermaid views. Both views were drawn in
a browser before this PLAN: `evidence/spike.md#results`.

## Decisions

### D-1 A module for the Mermaid text (DEC-4, DEC-9)
`tools/roadmap/diagrams.py` has two pure functions, `dependency_graph(view: View) -> str` and
`epic_gantt(view: View) -> str`. Both walk the sections that have an initiative and at least one EPIC. The
EPICs of a section are its groups' in order, then its `implemented`; `<i>` counts them across sections from 0.

The graph keeps today's form: `flowchart LR`; per section `subgraph g<s>["<title>"]`, one
`n<i>["<id><br/><position>"]` per EPIC, `end`; then `n<dependency> --> n<i>` per `after` id. `<s>` counts the
sections; a `"` in a title becomes `'`.

### D-2 The Gantt (DEC-8)
- **Length** of an EPIC, `bar_length(row: EpicRow) -> int` = `UNITS.get(row.appetite, 1) + row.stages_total`,
  with `UNITS` of DEC-8 in `diagrams.py`. `stages_total` is today's count, unchanged: every numbered section
  of `tasks.md`, done or not, a section 0 and one without tasks included. **Planned:** MEDIUM with 3 stages
  is 3 + 3 = 6; `commercial-portfolio`, LARGE with sections 0 to 4, is 5 + 5 = 10. **No stages yet:** LARGE
  is 5 + 0 = 5.
- **Start**: the largest `start + length` over the EPICs in its `after`; 0 without one. An EPIC is drawn
  whatever its position; an archived dependency counts like any other.
- **Text**, after the line `gantt`:

| Line | Text |
|---|---|
| head | `dateFormat YYYY-MM-DD`, `axisFormat %-j`, the tick lines, `todayMarker off` |
| tick lines | `tickInterval 1day` while the longest chain is 28 units or less; else `tickInterval 1week` and `weekday monday` |
| lane | `section <title>` |
| bar | `<id> · <position><mark> :<tag>t<i>, <day>, <length>d` |

`<day>` is 2001-01-01, a Monday, plus the start in days, and one unit is one day. Because: Mermaid's Gantt
knows only calendar input, and today's `dateFormat X` puts every bar at the left edge in Mermaid 11
(`evidence/spike.md#results`). The axis prints the day of the year: every unit, or 1, 8, 15 on a long chart
such as today's of 61 units. It holds up to 365.

`<mark>` is `, deferred` in the group `deferred-epics` unless the position says so: a deferred candidate would
look ready to start. `<tag>` is today's rule: `done, ` when `implemented`;
`active, ` when a chip has the state `build` or the position is `delivered`; else none, so none for a
deferred or waiting EPIC.

### D-3 The views on the page (DEC-9, DEC-10)
After the last section, "General" included, and before the archive log, `page.py` adds two folds `<details
class="grp diagram" open>`, "Dependencies" and "Gantt", each with `<pre class="mermaid">` holding the escaped
text. A view without EPICs has neither. The sentences above the text:
- both: `Shown as text? The page loads Mermaid from the network to draw it.`
- "Gantt", first: `Bars show order and size, not time. A bar is as long as its appetite (<units>) plus its
  number of stages.`, with `<units>` built from `UNITS`: `TINY 1, SMALL 2, …, none 1`.

`page.py` holds the constants `MERMAID_URL` and `MERMAID_SRI`, both from `evidence/spike.md#library`, and
writes `<script src integrity crossorigin="anonymous">` before the page's own script. Only when
`window.mermaid` exists, `page.js` calls `mermaid.initialize` with `startOnLoad: true`,
`flowchart: {useMaxWidth: false}` and `gantt: {leftPadding: 240, useWidth: 1200, useMaxWidth: false}`: the
padding keeps lane titles off the bars, the fixed sizes let a narrow window scroll, not shrink, the diagram
(`evidence/spike.md#narrow-window-and-rejected-text`). `page.css` gives `.mermaid` a white background, dark
text and its own horizontal scroll, in both colour schemes.

### D-4 Where each feature lives (DEC-9)
| Feature | Markdown today | HTML today | HTML after |
|---|---|---|---|
| Initiative, priority groups, implemented EPICs | headings | folds | as today |
| Wave, position, appetite, starts after, summary | columns | wave column, row text | as today; the summary also under 700 px, where `page.css` hides it today |
| EPIC and archive links, tickets, initiative's typed branch | yes | yes | as today |
| EPIC's branch | column | — | D-5 |
| Initiative's notes | list | tooltip only | D-6 |
| Dependency graph | Mermaid | — | D-1, D-3 |
| Gantt | Mermaid, appetite units | — | D-2, D-3 |
| Stage chips, figures, progress bar, key, hand-over state, archive log, fold buttons | — | yes | as today |

### D-5 The derived branch (DEC-5)
`EpicRow` gains `branch` (`feature/<id>`, `None` once archived) and `branch_href`
(`https://github.com/<repository>/pulls?q=is%3Apr+head%3Afeature%2F<id>`, `None` without `repository` or
branch). The EPIC cell shows it as `<small>` after "after …". The schema loses the EPIC's `branch` only.

### D-6 Readable notes (DEC-9)
Under the initiative's branch line, a closed `<details class="grp notes-fold">` "Notes" lists its notes, with
backticks as code. The tooltip stays. None without notes. Because: a tooltip cannot be read on a touch screen.

### D-7 What named the Markdown page (DEC-9)

| Where | What happens | Task |
|---|---|---|
| `roadmap-merge-hook.sh` | `pages` is the HTML page: `git add` of a missing file would stop every merge | 2.1 |
| `merge-ready.sh`, `check-handover.py` | the HTML page is the one page allowed after the gates; the messages say "page" | 2.2, 2.3 |
| `skills/epic-delivery/references/stage-loop.md`, step 6 | "the pages" becomes "the page" | 2.2 |
| `docs/development/token-economy.md`, `docs/environment/orca-bot-new-project.md` | link and wording | 2.4 |
| `derive.py`, `cli.py`, the committed `roadmap.md`, its row in `docs/development/README.md` | removed | 2.6 to 2.8 |
| `.gitattributes`, `Makefile` comment, `pyproject.toml` description | one page | 2.9 |
| `tools/roadmap/README.md`, `CHANGELOG.md` | the options and the breaking change | 2.10 |

Unchanged: `tools/repo_lint/lint.py`, CI, archived changes.

### D-8 The command line (DEC-9)
`--format` goes; `--out FILE` stands alone. `derive.main(repo, out, base)` writes one page. `HTML_PAGE` keeps
its name; `PAGE`, `FORMATS`, `render`, `units` and `_UNITS` go. `next` is untouched.

### D-9 Rewritten tests (DEC-5, DEC-8, DEC-9)
All run in `make test`. Each line lifts the integrity guard's finding for its file:
- D-9 · `tests/test_roadmap.py`: the drift, purity, no-write and committed-page tests move to the HTML page;
  the pinned Markdown page, the no-appetite test and the units test go; the schema tests type no EPIC `branch`.
- D-9 · `tests/test_roadmap_page.py`: the five `test_markdown_*` tests go: the HTML tests beside them prove
  the nesting, INV-5's test the one row. The three assertions on `roadmap.PAGE` go. The deferred-or-waiting
  test reads `epic_gantt`; the self-contained test allows the Mermaid script; the notes test expects the fold.
- D-9 · `tests/test_roadmap_cli.py`: the `--format` and Markdown cases go; the others lose the flag.
- D-9 · `tests/test_roadmap_merge.py`: same scenarios, one page.
- D-9 · `tests/test_worktree_setup.py`: same scenarios, one page.
- D-9 · `tests/test_merge_ready.py`: same scenarios, one page.
- D-9 · `tests/test_check_handover_pr.py`: same scenarios, one page; "both pages" is now refused.

### D-10 The proposal's title (DEC-6)
`epic_title(epic, found)`: the text after `# EPIC:` on the proposal's first line that has it, open or
archived; else the yaml `summary`; else `""`. `_epic_row` and `_log` use it; the log keeps `""` for a change
the yaml does not list. `summary` becomes optional, and `_source_errors` reports an EPIC with neither text.
A shaped EPIC's `summary` is then shown nowhere, so what only it says ("absorbs …") moves to its
initiative's `notes` (3.3).

### D-11 A size is read without bold (DEC-8)
`derive.appetite` skips HTML comments under `## Appetite`, then takes the size word that starts the text,
after optional `*` or backtick marks, the longest name first; else today's rule, the first bold text.
Because: today's rule alone misses the size that 12 of today's 21 EPICs state, and their bars would ignore
it. No size read today changes and no entry becomes "typed twice" (`evidence/spike.md#length`).

## Algorithm / approach

**Example 1.** `a` is archived, MEDIUM with 3 stages; `b`, after `a`, is SMALL and delivers stage 1 of 2; the
candidate `c`, LARGE, is after `b`. Bars: `a` `done, t0, 2001-01-01, 6d`; `b` `active, t1, 2001-01-07, 4d`;
`c` `t2, 2001-01-11, 5d`. On the axis: units 1 to 6, 7 to 10, 11 to 15. (File order; `a` is alone in its lane.)
**Example 2.** `d` is after `a` (length 6) and `e` (LARGE, 5 stages, no dependency: 10): `d` starts in unit 11.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Shorten a bar as its stages are ticked | Keep the length, change the tag | the EPICs after it would move left as work is done |

## Invariants

INV-1 and INV-4 are I-1 and I-4 of `inputs/qa.md#invariants-asked-all-accepted`; INV-5 and INV-6 restate the
owner's words of 2026-12-22 (`inputs/reshape-2026-12-22.md#what-moved`).

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | The page is a function of the tree: no clock, network or git | state | holds: two runs a day apart are equal; breaks: a "generated on" line | create: an EPIC added; update: a task ticked; replace: an id renamed; delete: an EPIC removed; bulk or import: changes archived; internal: the renderer | service, `derive` | `test_roadmap.py::test_pure[path]`: after each path two runs are equal, clock and `socket` raising, no `.git` |
| INV-4 | No bar starts before every EPIC it waits for has ended | state | holds: `b` starts in unit 7 after `a`'s 6 units; breaks: `b` in unit 2 | create: a dependency added; update: a stage added to a dependency; replace: a dependency swapped; delete: a dependency removed; bulk or import: a chain of three; internal: two dependencies of unequal end | service, `epic_gantt` | `test_roadmap_diagrams.py::test_dependencies_respected[path]` |
| INV-5 | Every EPIC of the yaml has one table row, one graph node and one bar | state | holds: an archived EPIC has all three; breaks: an EPIC in a deferred group has no bar | create: an EPIC added; update: its group overridden; replace: an id renamed; delete: an EPIC removed; bulk or import: several archived; internal: the move to the implemented group | service, `page` | `test_roadmap_page.py::test_every_epic_once[path]` |
| INV-6 | With the other input fixed, a bar is longer for a larger appetite and for one more stage | state | holds: MEDIUM is 5 with 2 stages, 6 with 3, and LARGE with 3 is 8; breaks: MEDIUM and LARGE candidates of equal length | create: a candidate with only an appetite; update: a stage added; replace: the next larger appetite; delete: a stage removed; bulk or import: an EPIC archived keeps its length; internal: every size with 0 to 6 stages | service, `bar_length` | `test_roadmap_diagrams.py::test_length_follows_both[path]` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Mermaid does not load: offline, blocked, version gone, or the hash differs | `window.mermaid` is undefined | the text stays, with D-3's sentence; the rest of the page works |
| Mermaid loads and rejects a text | no test parses it; the browser check of 1.4 | that diagram is Mermaid's error graphic, the other is drawn; fix `diagrams.py` |
| `--format` typed | `argparse` | usage error, exit 2, nothing written |
| `branch` typed on an EPIC | schema | source error naming the entry, exit 1, nothing written |
| No title and no summary | `_source_errors` | source error; fix: add a `summary` |
| A branch cut before 2.6 merges `develop` | git reports `roadmap.md` deleted on one side, changed on the other | `git rm` it and conclude the merge; the hook regenerates the HTML page |

## Risks / Trade-offs

- **RISK-1** GitHub shows an HTML file as source, so its drawing of the Markdown page is lost (certain) →
  accepted: the owner opens the file from his checkout (DEC-9).
- **RISK-3** Another repository uses `--format` or `roadmap.md`, or updates the skills but not the generator,
  so its old page goes stale (unknown) → the changelog says to update both and to delete the old page.
- **RISK-4** Each open EPIC branch meets the error matrix's merge conflict once (certain) → the changelog
  gives the command.
- **RISK-5** Open work without a dependency starts beside archived history, and when an archived EPIC leaves
  the yaml its dependents move left (certain) → accepted: the page says bars show order and size, not time.
- **RISK-6** A later edit of a diagram or of the pinned version breaks the drawing unseen by `make test`
  (low) → such a change runs the `@manual` feature again.
