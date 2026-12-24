# Planning spikes

Run on 2026-12-23, after the gate, in throwaway folders under `/tmp` (removed afterwards); spikes
5 to 7 by subagents. Each
finding names the command that showed it. Nothing here was delivered: no file of the repository
changed.

## 1. What `openspec update` (2.4.2) does

Checkout: a detached worktree of this branch, pin set to `2.4.2`.

| Run | Command | Result |
|---|---|---|
| Clean checkout, no tool folder | `npx @fission-ai/openspec@2.4.2 update` | `No configured tools found.` No file changes. |
| With the developer's `.claude/skills/openspec*` (7 folders) present | same | `Updating 1 tool(s): claude (unknown → 2.4.2)`. The skills move to `.agents/skills/` (13 files and a `.openspec-target` marker); `.claude/skills/openspec*` become symlinks to them. |
| After it | `git status --short` | Only `openspec/openspec-version.txt` (the pin) and `?? .agents/`. No tracked file rewritten. |
| After it | `schema validate meaningfy` | `Schema 'meaningfy' is valid` |
| After it | `validate architecture-as-docs --strict` | valid |
| After it | `python -m tools.repo_lint` | exit 0 with `.agents/` present |

What follows for the PLAN:

- `.agents/` is new, untracked and not ignored (`.claude/skills/` is ignored, line 242 of
  `.gitignore`). Task 2.1 adds `.agents/` to `.gitignore`. Assumed: the generated skills stay out of
  git, as `.claude/skills/` does today.
- `update` is a no-op in CI and in any checkout with no tool folder, so the pin file is the only
  tracked change of task 2.1.
- The error-matrix row "`openspec update` rewrites a file skillery edited" did not occur with
  `2.4.2`; the row stays as the guard.
- `update` also prints `Detected new tool: OpenClaw. Run 'openspec init' to add it.` and offers six
  more workflows. Neither is taken.

## 2. What an Antora build looks like, and what it fails on

Trial: one component, two pages, Antora `3.1.14` (the scaffold's version), the scaffold's UI bundle,
`--log-failure-level=warn`.

| Input | Result |
|---|---|
| `xref:missing.adoc[]` (page does not exist) | `ERROR (asciidoctor): target of xref not found: missing.adoc`, exit 1 |
| `xref:other.adoc#no-such-section[]` (page exists, anchor does not) | no message at any log level, exit 0; the page links to `other.html#no-such-section` |
| `<<nowhere>>` (anchor missing in the same page) | silent by default; `INFO (asciidoctor): possible invalid reference: nowhere` only with `--log-level=all`; exit 0 |

So Antora fails on a broken page link and passes a broken anchor. Today `mkdocs build --strict`
fails on both (`Makefile`, line 10), and `broken_links` in `tools/repo_lint/lint.py` checks the file
only (it cuts the target at `#`). After the move nothing checks anchors unless the lint does.

Output layout (`output.dir`):

```
index.html            redirect to <component>/index.html (relative)
_/                    the UI bundle: css, font, img, js
<component>/          the pages, as index.html, other.html, ...
```

- No `.nojekyll`, `404.html` or `sitemap.xml` in the trial (no `site.url`, no supplemental UI). The
  scaffold's `supplemental-ui/ui.yml` adds `.nojekyll`.
- The version key: `version: ~` (unquoted, YAML null) gives `<component>/index.html`.
  `version: '~'` (quoted, as in `templates/docs/antora.yml.tmpl`, line 4) gives
  `<component>/~/index.html`: a literal `~` in every page address. Task 5.1 writes it unquoted.

## 3. The publishing branch today

Read from `origin/gh-pages` and `tools/docs_site/publish.py` (65 lines).

```
.nojekyll
index.html            redirect to latest/
versions.json         [{"version": "5.1.0", "title": "5.1.0", "aliases": ["latest"]}]
5.1.0/                one MkDocs build
latest/               a copied tree, not a link (mike --alias-type=copy)
```

`publish.py` wraps `mike deploy <version> --alias-type=copy`, adds `--update-aliases <version>
latest` and `mike set-default latest` only when the version is the newest release tag
(`is_newest`), and keeps `source_ref(tag, subject)`.

How an Antora build maps into it (D-9): the whole output folder is copied to `<version>/`; its own
`index.html` redirects relatively, so it works one level down. When the version is the newest,
`latest/` is replaced by a copy of the same folder and the alias moves in `versions.json`. The root
`index.html`, `.nojekyll` and `5.1.0/` are not touched.

## 4. Who uses the symbols the PLAN changes

The code index (GitNexus) is 594 commits behind and resolved four of five symbols as "not found";
its one answer (`mike_commands` CRITICAL, 28 direct, in modules that do not import it) is not
credible and is not used. Counted instead by text search over `tools/`, `tests/`, skills'
`scripts/`, `Makefile` and `.github/`, definition line left out.

| Symbol | File | Used in |
|---|---|---|
| `_iter_text_files` | `tools/repo_lint/lint.py` | the same file, 5 places |
| `broken_links` | `tools/repo_lint/lint.py` | the same file (1), `tests/test_repo_lint_negative.py` (7), `tests/test_lint_contract.py` (2), `tests/test_repo_lint.py` (1), `Makefile` (1, a comment) |
| `use_case_catalogue` | `tools/repo_lint/lint.py` | the same file (1), `tests/test_repo_lint_negative.py` (9), `tests/test_lint_contract.py` (1) |
| `use_case_coverage` | `tools/repo_lint/lint.py` | the same file (1), `tests/test_repo_lint_negative.py` (3), `tests/test_lint_contract.py` (1) |
| `use_case_changes_registered` | `tools/repo_lint/lint.py` | the same file (1), `tests/test_repo_lint_negative.py` (4), `tests/test_lint_contract.py` (1) |
| `doc_register_complete` | `tools/repo_lint/lint.py` | the same file (1), `tests/test_repo_lint_negative.py` (2), `tests/test_lint_contract.py` (1) |
| `TOP_LEVEL_FOLDERS` | `tools/repo_lint/lint.py` | the same file, 3 places |
| `collect_use_cases` | `tools/skill_inventory.py` | the same file (1) |
| `render_map`, `render_relations` | `tools/skill_inventory.py` | the same file (1 each) |
| `_outputs` | `tools/skill_inventory.py` | the same file (2), `tests/test_skill_inventory.py` (5) |
| `is_newest`, `source_ref` | `tools/docs_site/publish.py` | the same file (1 each), `tests/test_docs_site.py` (1 each) |
| `mike_commands` | `tools/docs_site/publish.py` | the same file (1), `tests/test_docs_site.py` (3) |

No symbol is used outside its own file and its tests, so none is HIGH or CRITICAL. Outside Python,
the site tools are called from `Makefile` (lines 4, 15: install and `mkdocs build`),
`.github/workflows/validate.yml` (lines 35, 36) and `.github/workflows/releases.yml` (lines 100,
110 to 117: install, `source-ref`, `cp mkdocs.yml`, `deploy`). Tasks 5.10, 5.11 and 5.12 list these
three files.

## 5. Shortening three living specs by D-2

Run by a subagent in a throwaway worktree; its diffs and the list of sentences are in
`inputs/shortening-trial/`.

- Baseline under `2.4.2 validate --all --strict`: 55 of 81 specs fail, one error kind, 201 times:
  `Requirement text is very long (>500 characters)`. Under `1.4.1`: 82 of 82 pass.
- What is measured: the non-blank body lines of a requirement up to its first `####` heading,
  without the name line, fenced code and `**Key**:` lines. Lists and later paragraphs count.
- `workflow-definitions` (27 to 41 requirements), `subagent-dispatch` (18 to 43) and
  `epic-delivery` (42, the overflow moved into scenarios) were shortened with no sentence changed.
  All three still failed `2.4.2`, because of sentences longer than 500 characters on their own:
  23 such sentences in 16 specs (`long-sentences.tsv`).
- `1.4.1` reads `SHALL` or `MUST` on the first physical line of a requirement only: a wrapped new
  requirement failed until the lines were joined.
- Adding a scenario to a requirement that this change's delta modifies made the change fail
  `2.4.2` (`MODIFIED … omits scenario(s)`): the deltas are re-based before the whole-set check.
- The `epic-delivery` diff turns binding sentences into scenario text. It keeps every sentence and
  weakens the rules, so it is not to be reused: D-2 now keeps `SHALL` and `MUST` sentences in
  requirements.
- `repo_lint` exits 0 on the shortened specs; no test reads living spec text; original names
  survive, so citations resolve.

Owner's decision, 2026-12-23: a sentence over 500 characters is split at a clause boundary,
repeating only the subject and `SHALL`, and logged as `reworded` with both texts.

## 6. The real scaffold, applied to this repository

Run by a subagent with `scaffold.sh -p skillery -n Skillery -s skillery -a doc-only`, Antora
`3.1.14` and the three extensions.

- **Antora refuses a linked worktree**: `fatal: Local content source must be a git repository
  (url: ./..)`. A clone builds, also detached; a temporary copy with `git init` and one commit
  builds uncommitted files. This repository is developed in worktrees and `make validate` runs
  there, and the release job uses `git worktree add --detach`.
- With only the files task 5.1 listed, the build fails: `Could not resolve nav entry …
  modules/ROOT/nav.adoc`, `Start page … not found`, `target of xref not found:
  ROOT:requirements/index.adoc`. The template's ROOT nav and index fix the first two; the
  requirements link has no target here.
- The Node manifest is `docs/package.json`, apart from the root one; installs need
  `npm ci --prefix docs` and a committed `docs/package-lock.json`. `npm install` took 14 s; the
  build about 1.5 s. `npm audit` lists 12 vulnerabilities in the pinned packages.
- `repo_lint` walks `docs/node_modules` (over 250 `doc_register_complete` failures).
- `architecture/antora.yml` holds `version: '~'` too; both descriptors need the unquoted form, or
  the component splits and cross-links break.
- A use case file is published as it is: a Markdown link or table shows as literal text with no
  message, a mermaid fence as code. Skillery's 24 use cases hold none of the three. Step numbers
  that do not ascend warn (`list item index: expected 6, got 5`) and fail the strict build.
- `supplemental-ui/ui.yml` names `.nojekyll`; the template ships no such file, so none is built.
- The UI bundle is downloaded on a cold cache and on `--fetch`; a warm cache builds offline.
- Output: `docs/build/site` (relative to the playbook); `--to-dir` is relative to the current
  folder. Top level: `index.html`, `search-index.js`, `_/`, `skillery/`. Architecture pages:
  `skillery/architecture/{index,artefacts}.html`, `…/decisions/adr-0001-….html`,
  `…/use-cases/<folder>.html`.
- The collector step works without `use-cases.csv` and writes only the ignored
  `build/use-cases/`, with `nav-use-cases.adoc`.

Check scripts, run where they are:

| Script and arguments | Needs | Exit |
|---|---|---|
| `check_records.py architecture quality/architecture-records/records.yaml openspec/changes` | LinkML (`requirements-dev.txt`) | 0 |
| `render_records.py architecture <schema> <base> build/architecture.ttl` | LinkML | 0 |
| `check_page.py architecture openspec/architecture-read-back.txt` | standard library | 0 |
| `project_specs.py architecture openspec [--check]` | standard library | 1 before projection, 0 after |

The projected spec passes strict validation under both versions. The template's Make targets use
`uv run`, which here creates a `.venv` without LinkML: skillery's targets call `.venv`'s Python.

Not verified: CI and GitHub Pages runs, the version switcher, search in a browser, a real
converted UC-W18.

## 7. `kramdoc` on all 99 pages

Run by a subagent; the machine has no Ruby, so `kramdoc` 2.1.1 ran in a container (`ruby:3.3-slim`
plus the gem). Image, commands and the prototype script are in `inputs/kramdoc-trial/`.

With a step before `kramdoc` and one after it, all 99 pages built under Antora `3.1.14` with exit
0 and no message; two pages need a hand fix (`creating-skills`: wrapped prose holding `|` becomes
a false table; `upgrading-to-5`: `# -- <reason>` leaves a stray passthrough).

| Construct | Result | Pages | Fix |
|---|---|---|---|
| `.md` link | `xref:….adoc`; `../` forms fail in Antora | 76 | after: module-relative ids, `README` to `index` |
| `.md#anchor` | stays `link:x.md#a` | 67 | after |
| Anchor ids | 39 links differ (`from-2x`, Antora `from-2-x`) | 23 | after: map old to new |
| Link outside the site | a dead `xref` | 83 | after: GitHub address |
| Em dash | becomes `--` | not counted | after: restore |
| `<placeholder>` | garbled `+++` passthrough | 4 | before: escape, join wrapped code spans |
| `__` in a code span | underscores lost | 3 seen | after: `` `+…+` `` |
| `<<NAME>>` in code | becomes a cross reference | 1 seen | after: escape |
| Table followed by a comment | left as Markdown | bundle pages | before: blank lines round comments |
| Tables, mermaid, headings, fences, lists | correct | all | none |
| `GENERATED` comment | becomes `// GENERATED:…` | 20 | generators write that form |
| Admonition (`!!!`, `> [!NOTE]`) | not converted | 0 pages hold one | none |

Options: `--wrap preserve`, no `--auto-ids` (Antora makes the ids). Files outside `docs/` also link
to `docs/….md#anchor`; they follow the same anchor map. Not verified: how GitHub renders the
`.adoc` ids, and the mermaid diagrams in a browser.

## Not done

- A converted UC-W18 built by Antora (task 4.1 converts it; task 5.10 is the first strict build).
- A run of the release job against GitHub Pages.
