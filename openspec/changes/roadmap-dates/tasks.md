> Derives from: EPIC `roadmap-dates` (`proposal.md`).

Every task: tests first; done when its test files, `make lint` and `make test` pass; changed pages are
committed regenerated (`make roadmap`). T = `tests/test_roadmap.py`, P = `tests/test_roadmap_page.py`,
S = `tests/test_roadmap_dates.py`, D = `tools/roadmap/derive.py`, V = `tools/roadmap/view.py`, C =
`tools/roadmap/schedule.py`, Y = `openspec/schemas/roadmap-schema.yaml`. Impact by grep, 2026-12-22 (GitNexus
holds no function of this package): `render` ← `_pages`; `_source_errors` ← `drift_errors`, `main`, `cli.py`;
the tests are `tests/test_roadmap*.py`.
In 1.7 and 2.5 the lead adds this change's own stage line (D-8): the installed skill may lack the rule.

## 1. Stage 1: the thinner yaml, the title and the derived branch

- [ ] 1.1 Accept `target`, make `summary` optional · D-6 · DEC-2 · small 10
  Files: Y, D (`load`), T.
  Steps: `test_schema_rejects_typed_dates[path]` (INV-2); an unquoted `target` loads as text;
  `2027-02-30` loads without a crash. Impact: `load` ← `_source_errors`.
- [ ] 1.2 Show the proposal's title · D-7 · DEC-6 · small 25
  Files: D (`epic_title`, `_epic_row`, `_log`, `render`'s table, `_source_errors`), T,
  `openspec/roadmap.yaml` (deferral reasons to `notes`).
  Steps: the title beats the summary, in the row, the Markdown table and the log; no title falls back; an
  entry without `summary` renders; neither is an error naming the entry.
  Impact: `_epic_row`, `_log` ← `view`; `render`; `_source_errors`.
  Keep: an archived EPIC the yaml does not list has no text in the log.
- [ ] 1.3 Derive the branch in the row and the Markdown table · D-7 · DEC-5 · small 20
  Files: V, D, T.
  Steps: open or candidate: `feature/<id>` with the link; archived: `—`; no `repository`: no link.
  Impact: `EpicRow` ← `_epic_row` ← `view`; `render`.
- [ ] 1.4 Show only the derived branch in the HTML · D-7 · D-9 · DEC-5 · DEC-7 · small 10
  Files: `tools/roadmap/page.py`, P.
  Steps: the row has the escaped link; no initiative branch. Impact: `_epic_cell`, `_section`.
- [ ] 1.5 Remove the initiative's branch from the model and the Markdown · D-6 · DEC-7 · small 0
  Files: V, D, T. Impact: `Initiative` ← `view` ← `render`, `render_html`.
- [ ] 1.6 Reject a typed `branch` · D-6 · D-9 · DEC-5 · DEC-7 · small 0
  Files: Y, T. Steps: an EPIC and an initiative `branch` each give an error naming the entry.
- [ ] 1.7 Record a stage's date · D-8 · DEC-1 · small 2
  Files: `skills/epic-delivery/references/stage-loop.md`, then `make bundles`.
  Failure case: no file records when a stage closed (`inputs/qa.md`, round 2).
  Keep: step 6; `tests/test_merge_ready.py` passes.

## 2. Stage 2: dates, targets and the dated Gantt

- [ ] 2.1 Read the dated lines · D-1 · D-2 · D-6 · DEC-1 · small 50
  Files: C (the three types), D (`gate_date`, `stage_dates`, `log_date_errors`), S.
  Steps: a passing run, then a failed one; an accepted gap; a gate before and one after the first stage
  date; only one after; a repeated stage; prose; each invalid date of the error matrix.
  Impact: `_source_errors`.
- [ ] 2.2 Schedule actual and target bars (riskiest) · D-3 · DEC-1 · DEC-2 · small 60
  Files: C, S.
  Steps: examples 1 to 3; a gated EPIC with nothing else; each note of D-3, a target on its start, an
  ungated candidate without a note; a target with `newest` `None`; an unlisted archive folder sets
  `newest`; same-day gate and archive; no gate date; an actual overlap of two dependent EPICs;
  `test_dependencies_respected[path]` (INV-4).
- [ ] 2.3 Print the schedule as Mermaid · D-1 · D-5 · DEC-4 · small 40
  Files: `tools/roadmap/gantt.py`, S.
  Steps: a pinned text with an archived, a delivering, a deferred and a target EPIC, one not drawn;
  unique task ids; both first sentences of D-5; no bar at all.
- [ ] 2.4 Replace the relative Gantt · D-5 · D-9 · DEC-4
  Files: D, T, P. Steps: the pinned page, with an EPIC overriding its group; `test_pure[path]` (INV-1);
  the deferred-or-waiting test with gate lines; `units` and its test go. Impact: `render`; `units` ←
  `render`.
  Keep: the tables and the dependency graph. Done when: the real page has dated bars.
- [ ] 2.5 Document it · D-5 · D-6 · DEC-2 · small 0
  Files: `skills/spec-stewardship/SKILL.md` (*The roadmap*), `openspec/roadmap.yaml` (header comment),
  `CHANGELOG.md`; then `make bundles`. Done when: `make validate` passes.

## Open todos

- OT-1 Owner runs the `@manual` scenario "The views render on GitHub" on the stage 2 PR (RISK-4).
- OT-2 Owner validates DEC-7 and what is marked assumed in DEC-1.

## Roadmap

In order.

## Verification

`make validate` and `make validate-spine` on each stage's head commit; `make roadmap` leaves no diff.
