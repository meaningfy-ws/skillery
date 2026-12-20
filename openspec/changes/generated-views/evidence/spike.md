# Spike: use cases in the site, and `.importlinter` from the components table

Run 2026-12-20 by the planner, in phase A and before deriving the PLAN. Scratch folder
`/tmp/gv-spike`, outside the repository, deleted after planning; no spike code kept.

## Questions

1. What is the least machinery that shows the Markdown use case files (`use-case-requirements` D-1,
   in `architecture/use-cases/<name>/spec.md`) in the Antora site as written?
2. Does a `components.csv` row as `architecture-records` D-3 shapes it (`id`, `status`, `package`,
   `depends_on`) hold what import-linter contracts need?

## Verdicts

| Question | Verdict |
|---|---|
| 1 | The official `@antora/collector-extension` runs a copy step at build time and imports its output: one page per use case, a generated nav, nothing committed. Asciidoctor reads the file as written, except Markdown links, tables and HTML comments |
| 2 | Yes, with no tier column: one exhaustive `layers` level of non-independent siblings (`a : b`) and one `forbidden` contract per component. Only rows whose package exists may appear in a `forbidden` contract |

## Environment

```
npm i @antora/cli@3.1 @antora/site-generator@3.1 @antora/collector-extension   # 3.1.15, 1.0.3
uv pip install "import-linter==2.16"
pandoc 3 (system), for comparison only
```

## Use cases in the site

A git repository with `docs/` and `architecture/` as two start paths (`architecture-records` DEC-1).
`architecture/antora.yml` declares `ext.collector.run.command` (a copy script) and `scan.dir`
(`build/uc`). The script copies each `architecture/use-cases/<name>/spec.md` to
`build/uc/modules/architecture/pages/use-cases/<name>.adoc` and writes a nav file and an `antora.yml`.

| # | Probe | Result |
|---|---|---|
| 1 | Build from the worktree, `--log-failure-level=warn` | exit 0; `architecture/use-cases/process-request.html` |
| 2 | The copied file rendered | title, Purpose, requirement, scenarios, bold labels, lists, inline code correct; a Markdown link shown raw |
| 3 | The same file through `pandoc -f gfm -t asciidoc` | all correct, link included; title demoted to a section |
| 4 | Scanned `antora.yml` with `name`, `version`, `nav` | nav "Use cases" with one entry per folder |
| 5 | Scanned `antora.yml` with only `nav` | same as 4 |
| 6 | Build from git objects (`worktrees: false`) | exit 0; the collector made its own worktree |
| 7 | Scanned folder empty | exit 0; no use case page, no warning |
| 8 | An xref to a page that does not exist | `target of xref not found`, exit 1 at warn level |
| 9 | `<!-- a comment -->` in a page | rendered as visible text |

Not established: a build from a remote git URL; Antora 3.1.14 (the scaffold's pin) with collector
1.0.3; a Markdown pipe table (known to be outside AsciiDoc, not run).

## `.importlinter` from the components table

Package `pkg` with `orders`, `billing`, `commons`; `orders` imports `billing`, which its row does
not list; `billing` imports `orders`, which its row lists.

| # | Probe | Result |
|---|---|---|
| 1 | `orders : billing` as one `layers` level | accepted |
| 2 | Unclaimed `pkg.stray` under `exhaustive = true` | broken: not listed as layers |
| 3 | `orders` imports `billing`, not in its `depends_on` | `forbidden` contract broken, naming the line |
| 4 | `billing` imports `orders`, listed | kept |
| 5 | `check_contracts.py` on the file | exit 0 |
| 6 | Absent `pkg.shipping` as a `forbidden` source | error: "Module 'pkg.shipping' does not exist" |
| 7 | Absent `pkg.shipping` as a `forbidden` target | same error |
| 8 | `(shipping)` optional in the `layers` level, absent | accepted |
| 9 | `forbidden` source `pkg.*.domain`, one match | accepted, checked |
| 10 | `forbidden` source `pkg.*.nothing`, no match | accepted |

A component whose `depends_on` lists every other one gives an empty `forbidden_modules`, which
import-linter rejects: the generator omits that contract.

## What this decides

- DEC-2: build-time copy by the collector; no committed page, no freshness gate for pages.
- DEC-3: the template rule also bans HTML comments (probe 9).
- D-2: planned rows appear only as optional layer names; present rows get the `forbidden` contracts.

## 2026-12-20, second spike: the copy from `openspec/specs/`

Run by the main session after round 2 (R-A), as reported in `/tmp/claude-1000/single-source-cross-check-2.md`;
Antora 3.1.15 with `@antora/collector-extension` 1.0.3. Use case probes continue the first table.

| # | Probe | Result |
|---|---|---|
| 10 | The collector copies `openspec/specs/process-request/spec.md`, outside the start paths, into the component; build from the local worktree | page rendered |
| 11 | The same, from git objects (`worktrees: false`) | page rendered; the command runs in a temporary checkout of the whole repository at the ref, with the repository root as working directory, so relative `openspec/...` paths and a committed script work |

Not established: a remote git URL; Antora 3.1.14; a real UI bundle; a Markdown table or link.
Decides: RISK-6 shrinks to a git URL; task 2.1 builds from a `file://` URL.
