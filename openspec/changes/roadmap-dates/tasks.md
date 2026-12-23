> Derives from: EPIC `roadmap-dates` (`proposal.md`).

Every task: tests first, seen red, except where no behaviour changes (2.4, 2.5, 2.8 to 2.10, 3.3); done when
its tests, `make lint` and `make test` pass. A changed page is committed regenerated (`make roadmap`); a task
that edits `skills/` ends with `make bundles`. `D` = `tools/roadmap/derive.py`, `V` = `tools/roadmap/view.py`,
`G` = `tools/roadmap/diagrams.py` (new), `H` = `tools/roadmap/page.py`, `C` = `tools/roadmap/cli.py`, `Y` =
`openspec/schemas/roadmap-schema.yaml`; `T` = `tests/test_roadmap.py`, `P` = `tests/test_roadmap_page.py`,
`TG` = `tests/test_roadmap_diagrams.py` (new), `TC` = `tests/test_roadmap_cli.py`.

Impact by grep (GitNexus holds no function of this package): `view` ← `render`, `render_html`;
`page.render_html` ← `derive.render_html` ← `_pages` ← `drift_errors`, `main` ← `cli.run`; `_source_errors` ←
`drift_errors`, `main`, `cli._next`. No other package calls them.

## 1. Stage 1: the HTML page holds every feature

- [x] 1.1 Write the dependency graph from the view · D-1 · DEC-9 · small 25
  Files: `G`, `TG`
  Steps: a pinned text with two initiatives, an archived EPIC and an edge between lanes; a `"` in a title;
  an initiative without EPICs and the General section give no subgraph.
- [x] 1.2 Write the Gantt from the view (riskiest) · D-2 · DEC-4 · DEC-8 · small 45
  Files: `G`, `TG`
  Steps: examples 1 and 2 pinned; `test_length_follows_both[path]` (INV-6); neither appetite nor stages gives
  1; a `tasks.md` with a section 0 and a section without tasks counts both; a dependency listed after its
  dependent; a lane with an EPIC that overrides its group; delivered is `active`; deferred and waiting have
  no tag; `deferred` once in the text of a deferred candidate and of a deferred started EPIC; the tick lines
  at 28 and at 29 units; `test_dependencies_respected[path]` (INV-4).
- [x] 1.3 Put both texts on the page · D-3 · DEC-9 · small 25
  Files: `H`, `tools/roadmap/page.css`, `P`
  Steps: both folds, in order, between the last section, with and without a "General" one, and the log; the
  sentences of D-3; escaped text; no fold without EPICs; `test_every_epic_once[path]` (INV-5).
  Impact: `render_html`
- [x] 1.4 Draw them in the browser · D-3 · D-9 · DEC-10 · small 12
  Files: `H` (and its docstring, "no external resource"), `tools/roadmap/page.js`, `P`
  Steps: the script tag is the only external resource and stands before the page's script; its URL and hash
  equal literals the test copies from `evidence/spike.md`, not the constants; `page.js` tests
  `window.mermaid` before it uses it and sets D-3's options.
  Done when: the lead opened the committed page of the stage's head commit in a browser (headless Chromium
  will do), saw two diagrams and no error graphic, and wrote command and result to
  `evidence/browser-check.md`. Without a browser, OT-2 is that check, before the merge.
- [x] 1.5 Derive the branch in the row · D-5 · DEC-5 · small 10
  Files: `V`, `D`, `P`
  Steps: open and candidate: `feature/<id>` and the link; archived: neither; no `repository`: no link.
  Impact: `EpicRow` ← `_epic_row` ← `view`
- [x] 1.6 Show the branch, the notes and the summary · D-4 · D-5 · D-6 · D-9 · DEC-5 · DEC-9 · small 15
  Files: `H`, `tools/roadmap/page.css`, `P`
  Steps: the escaped branch, with and without a link, none when archived; the closed notes fold with code;
  no fold without notes; the 700 px rule no longer hides `.ep p`. Impact: `_epic_cell`, `_section`
  Keep: the tooltip; the initiative's branch line.
- [x] 1.7 Reject a typed EPIC branch · D-5 · D-9 · DEC-5 · small 0
  Files: `Y`, `T`
  Steps: an EPIC `branch` gives an error naming the entry; an initiative `branch` still passes.
- [x] 1.8 Read a size without bold · D-11 · DEC-8 · small 5
  Files: `D` (`appetite`), `T`
  Steps: plain, bold and backticked sizes; `VERY LARGE` is not `LARGE`; the template's comment above the
  size; `This is **MEDIUM**.` and `Size: **LARGE**` as today; a plain size word later in the text is not
  read. Impact: `appetite` ← `_epic_row`, `render`, `_source_errors`
  Keep: the yaml fallback; the "typed twice" error.

## 2. Stage 2: one page

- [x] 2.1 Merge hook: one page · D-7 · D-9 · DEC-9 · small 1
  Files: `skills/meaningfy-git-workflow/scripts/roadmap-merge-hook.sh`, `tests/test_roadmap_merge.py`,
  `tests/test_worktree_setup.py`
  Steps: the stubs write the HTML page only; every scenario of both files passes with it; the attributes
  test asks for the HTML line only.
- [ ] 2.2 Merge check: one page · D-7 · D-9 · DEC-9 · small 3
  Files: `skills/epic-delivery/scripts/merge-ready.sh`, `tests/test_merge_ready.py`,
  `skills/epic-delivery/references/stage-loop.md` (step 6)
  Steps: the stale and the fresh page case on the HTML page, the message in the singular; a `roadmap.md`
  changed after the gates is refused.
- [ ] 2.3 Hand-over check: one page · D-7 · D-9 · DEC-9 · small 2
  Files: `skills/epic-delivery/scripts/check-handover.py`, `tests/test_check_handover_pr.py`
  Steps: the note with the HTML page is clean; with `roadmap.md` beside it, reported, in the singular.
- [ ] 2.4 Point the docs to the HTML page · D-7 · DEC-9 · small 0
  Files: `docs/development/token-economy.md`, `docs/environment/orca-bot-new-project.md`
- [ ] 2.5 Move the page tests to `HTML_PAGE` · D-9 · DEC-9 · small 0
  Files: `T`, `P`
  Steps: in `T`, `_stale_only` and every use of `roadmap.PAGE`; `test_real_repo_generation_is_noop` compares
  with `render_html`; `test_deterministic` and the second run of `test_stale_page_named` become
  `test_pure[path]` (INV-1) on `render_html`, with `time.time`, `socket.socket` and `subprocess.Popen`
  raising, and one check that no module of the package calls `now` or `today`. In `P`, the three assertions
  on `roadmap.PAGE` go. The one drift error names every stale page, so the tests pass before and after 2.6.
  Keep: every other assertion; the code.
- [ ] 2.6 Stop writing the Markdown page · D-7 · D-8 · D-9 · DEC-9 · small 0
  Files: `D` (`FORMATS`, `PAGE`), `TC`, `docs/development/README.md` (both rows become one); `git rm
  docs/development/roadmap.md`
  Steps: a default run writes the HTML page and no `roadmap.md`; `TC`'s Markdown cases go.
- [ ] 2.7 Remove `--format` · D-8 · D-9 · DEC-9 · small 5
  Files: `C`, `D` (`main`, `_pages`, `FORMATS`), `TC`
  Steps: `--out` alone writes one file; `--format html` exits 2 and writes nothing; `--base-url` as before.
  Impact: `main` ← `cli.run`
  Keep: `next`; `make roadmap`; the package under its installed name.
- [ ] 2.8 Remove the Markdown renderer and its units · D-8 · D-9 · DEC-8 · DEC-9 · small 0
  Files: `D` (`render`, `units`, `_UNITS`, `_cell`, `_ids`, `_epic_link`), `T`, `P`
  Steps: the tests D-9 names go or move; no name of `D` is left unused.
- [ ] 2.9 Name one page in the build files · D-7 · DEC-9 · small 0
  Files: `.gitattributes`, `Makefile` (comment), `pyproject.toml` (description)
- [ ] 2.10 Tell the users · D-7 · D-11 · RISK-3 · RISK-4 · DEC-9 · small 0
  Files: `tools/roadmap/README.md`, `CHANGELOG.md`, `tests/manual/roadmap-page.feature` (copied from
  `features/`)
  Steps: the README drops `--format` and says the page loads Mermaid; the changelog's **Breaking** line names
  `--format`, the page to delete, the merge command, the EPIC `branch` key, and the sizes read without bold,
  which can make a yaml `appetite` "typed twice".
  Done when: `make validate` passes.

## 3. Stage 3: the proposal's title

- [ ] 3.1 Show the proposal's title · D-10 · DEC-6 · small 15
  Files: `D` (`epic_title`, `_epic_row`, `_log`), `P`
  Steps: the title beats the summary in the row and the log, open and archived; no `# EPIC:` line falls back;
  a candidate shows its summary. Impact: `_epic_row`, `_log` ← `view`
  Keep: an archived change the yaml does not list has no text in the log.
- [ ] 3.2 Make the summary optional · D-10 · DEC-6 · small 6
  Files: `Y`, `D` (`_source_errors`), `T`
  Steps: a shaped EPIC without `summary` renders; one with neither text is an error naming the entry, and
  nothing is written.
- [ ] 3.3 Document it and keep the owner's facts · D-10 · DEC-6 · small 0
  Files: `openspec/roadmap.yaml`, `skills/spec-stewardship/SKILL.md` (*The roadmap*), `CHANGELOG.md`
  Steps: each fact only a shaped EPIC's `summary` holds, such as "absorbs …", stands in its initiative's
  `notes`.
  Done when: `make validate` passes.

## Open todos

- OT-1 Owner validates what is assumed: the length formula (DEC-8), the notes fold (D-6), stage 3 last, the id
  `roadmap-dates`, the success measure, the demo. None blocks the start.
- OT-2 Owner runs `features/roadmap-page.feature` (`@manual`) on the stage 1 PR.

## Roadmap

In order; stage 3 can be cut alone, nothing before it needs it.

## Verification

`make validate` and `make validate-spine` on each stage's head commit; `make roadmap` leaves no diff.
