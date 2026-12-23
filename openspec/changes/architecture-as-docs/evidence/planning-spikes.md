# Planning spikes

Run on 2026-12-23, after the gate, in throwaway folders under `/tmp` (removed afterwards). Each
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

## Not done

- The ten-page `kramdoc` trial (task 5.2) and the trial shortening of `workflow-definitions`
  (task 1.2): both are the first tasks of their stages and write delivery evidence.
- A build of the real scaffold with its three extensions (mermaid, lunr, collector).
