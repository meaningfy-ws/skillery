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
| L1 | `orders : billing` as one `layers` level | accepted |
| L2 | Unclaimed `pkg.stray` under `exhaustive = true` | broken: not listed as layers |
| L3 | `orders` imports `billing`, not in its `depends_on` | `forbidden` contract broken, naming the line |
| L4 | `billing` imports `orders`, listed | kept |
| L5 | `check_contracts.py` on the file | exit 0 |
| L6 | Absent `pkg.shipping` as a `forbidden` source | error: "Module 'pkg.shipping' does not exist" |
| L7 | Absent `pkg.shipping` as a `forbidden` target | same error |
| L8 | `(shipping)` optional in the `layers` level, absent | accepted |
| L9 | `forbidden` source `pkg.*.domain`, one match | accepted, checked |
| L10 | `forbidden` source `pkg.*.nothing`, no match | accepted |

A component whose `depends_on` lists every other one gives an empty `forbidden_modules`, which
import-linter rejects: the generator omits that contract.

## What this decides

- DEC-2: build-time copy by the collector; no committed page, no freshness gate for pages.
- DEC-3: the template rule also bans HTML comments (probe 9).
- D-2: planned rows appear only as optional layer names; present rows get the `forbidden` contracts.
  Replaced on 2026-12-22 by the owner's answer (fourth spike, below).

## 2026-12-20, second spike: the copy from `openspec/specs/`

Run by the main session after round 2 (R-A), as reported in `/tmp/claude-1000/single-source-cross-check-2.md`;
Antora 3.1.15 with `@antora/collector-extension` 1.0.3. Use case probes continue the first table.

| # | Probe | Result |
|---|---|---|
| 10 | The collector copies `openspec/specs/process-request/spec.md`, outside the start paths, into the component; build from the local worktree | page rendered |
| 11 | The same, from git objects (`worktrees: false`) | page rendered; the command runs in a temporary checkout of the whole repository at the ref, with the repository root as working directory, so relative `openspec/...` paths and a committed script work |

Not established: a remote git URL; Antora 3.1.14; a real UI bundle; a Markdown table or link.
Decides: RISK-6 shrinks to a git URL; task 2.1 builds from a `file://` URL.

## 2026-12-22, third spike: the scaffolded site, the contracts' edges, the queries

Run by the planner before deriving the new PLAN, in `/tmp/gv2`, outside the repository: a product
project written by `scaffold.sh` (`-p shop`), Antora 3.1.14, collector 1.0.3, the real UI bundle,
import-linter 2.16, rdflib 7.6.0. Two results overturn the dropped PLAN (probes 12 and 15).

| # | Probe | Result |
|---|---|---|
| 12 | The scanned folder holds an `antora.yml` with only `nav:` (the dropped PLAN's D-6) | exit 0, no warning, but **the site's own navigation is gone**: only "Use cases" is left. The collector assigns the scanned `nav` over the component's. Probes 4 and 5 had no other navigation to lose |
| 13 | No scanned `antora.yml`; `docs/antora.yml` lists `modules/architecture/nav-use-cases.adoc` as its second `nav` entry and holds the `ext.collector` block; the copy step always writes that file | exit 0 at warn level; all 20 entries of the site kept, then "Use cases" and the page's title |
| 14 | The same with no `use-cases.csv`, the navigation file empty | exit 0 at warn level; no page, no entry, the site's own entries kept |
| 15 | A content source URL `file:///...` | fatal: "Content source uses an unsupported transport protocol" |
| 16 | The production playbook with an `http://` URL served by `git http-backend` on localhost | exit 0; the page and its entry are there |
| 17 | A page linking `use-cases/gone.adoc`, at warn level | "target of xref not found", exit 1 |
| 18 | The copy step exits 1 with one line | the line is shown, then the collector's "Command failed with exit status 1"; exit 1 |
| 19 | `npx antora` in `docs/` with no `npm install`, as `ci/docs.yaml.tmpl` runs it today | fatal: "Cannot find module '@sntke/antora-mermaid-extension'": the publishing workflow lacks the install step |
| 20 | A Markdown table in a use case | shown raw, as text |

| # | import-linter probe | Result |
|---|---|---|
| L11 | `forbidden` sources `shop.*.domain` and `shop.domain` (a component named `domain`), which imports `http` | broken, naming `shop.domain -> http`; the wildcard alone does not cover it |
| L12 | `orders` imports `commons`, which imports `billing`; `orders` forbids `billing` with `allow_indirect_imports = True` | kept |
| L13 | A plain module `billing.py` as a `containers` entry of the per-component layers | kept |
| L14 | What a broken contract prints | its `name` and the import; never the id in its section header, so the id must stand in the `name` |

### The queries

Texts of 2026-12-22, second version: the first counted draft rows (plan attack, A8). Run on the output
of `render_records.py` over a copy of `tests/fixtures/sample-project/` with three seeded rows: present
`C-3` (`depends_on` `C-2`), present `ADR-0002` (`supersedes` `ADR-0001`), present `UC-W2`, which nothing
refines. Each file is line 1 the question, line 2 the run line of D-10, line 3
`PREFIX rec: <https://github.com/meaningfy-ws/skillery/quality/architecture-records/>`, line 4 the text.

Which rows count: every record returned is present. For `shapes` and `refines` the linking row counts
unless it is a draft: planned work closes the gap. For `depends_on` and `supersedes` both ends are
present; a row between two present ones on a `depends_on` path is not filtered.

| File | Question (line 1) | Line 4 | Returned |
|---|---|---|---|
| `records-unshaped-decisions.rq` | `# Which decision does no driver shape?` | `SELECT ?decision WHERE { ?decision a rec:Decision ; rec:status "present" . FILTER NOT EXISTS { ?driver rec:shapes ?decision ; rec:status ?s . FILTER(?s != "draft") } } ORDER BY ?decision` | `ADR-0002` |
| `records-unrefined-use-cases.rq` | `# Which White use case does no Blue one refine?` | `SELECT ?white WHERE { ?white a rec:UseCase ; rec:status "present" . FILTER REGEX(STR(?white), "UC-W[0-9]+$") FILTER NOT EXISTS { ?blue rec:refines ?white ; rec:status ?s . FILTER(?s != "draft") } } ORDER BY ?white` | `UC-W2` |
| `records-dependent-components.rq` | `# Which components depend on each component, directly or through others?` | `SELECT DISTINCT ?component ?dependent WHERE { ?component rec:status "present" . ?dependent rec:status "present" ; rec:depends_on+ ?component } ORDER BY ?component ?dependent` | `C-1 C-2`, `C-1 C-3`, `C-2 C-3` |
| `records-superseded-decisions.rq` | `# Which decision does a later one supersede?` | `SELECT DISTINCT ?decision WHERE { ?decision rec:status "present" . ?later rec:supersedes ?decision ; rec:status "present" } ORDER BY ?decision` | `ADR-0001` |

Three more, amendment round of 2026-12-22. Run with rdflib 7.6.0 on a hand-written Turtle file in the
shape `render_records.py` gives (status and `kind` as plain strings), as the schema does not hold
these relations yet; tasks 3.3 and 3.4 run them on real renderings. The linked record counts unless it
is a draft; for `serves` neither the screen nor the use case it names may be one.

| File | Question (line 1) | Line 4 | Seeded, then returned |
|---|---|---|---|
| `records-unguarded-contracts.rq` | `# Which contract does no rule guard?` | `SELECT ?contract WHERE { ?contract a rec:Contract ; rec:status "present" . FILTER NOT EXISTS { ?contract rec:guarded_by ?rule . ?rule rec:status ?s . FILTER(?s != "draft") } } ORDER BY ?contract` | contracts with no rule, a present, a draft and a planned one, and a planned and a draft contract; the first and the third |
| `records-unmitigated-threats.rq` | `# Which threat does nothing mitigate?` | `SELECT ?threat WHERE { ?threat a rec:Risk ; rec:kind "threat" ; rec:status "present" . FILTER NOT EXISTS { ?threat rec:mitigated_by ?by . ?by rec:status ?s . FILTER(?s != "draft") } } ORDER BY ?threat` | a risk, a debt and a threat with no mitigation, a threat each with a present rule, a draft rule, a contract, and a planned and a draft rule; the bare threat and the one with only the draft rule |
| `records-unserved-use-cases.rq` | `# Which White use case does no screen serve, itself or through a Blue one?` | `SELECT ?white WHERE { ?white a rec:UseCase ; rec:status "present" . FILTER REGEX(STR(?white), "UC-W[0-9]+$") FILTER NOT EXISTS { ?screen rec:serves ?case ; rec:status ?s . ?case rec:refines? ?white ; rec:status ?c . FILTER(?s != "draft" && ?c != "draft") } } ORDER BY ?white` | White ones reached through a Blue one, directly, by a draft screen, through a draft Blue one, and not at all; the last three |

For the first four: a draft row added for each relation changed no answer; a planned driver shaping `ADR-0002` emptied the
first; a planned component and a planned decision changed nothing. Requiring the driver to be present
was wrong: in the fixture DR-2, planned, shapes the present `ADR-0001`.

`uv run sparqlquery build/architecture.ttl --queryfile <file>` runs one: `sparqlquery` comes with
rdflib, which LinkML installs, so no tool is added.

## 2026-12-22, fourth spike: the contracts on a real scaffold

Run by the planner after gate run 1 and the plan attack, in `/tmp/gv2`, outside the repository. The
earlier import-linter probes used a package without the scaffold's own folders; these use a project
written by `scaffold.sh`, its real Makefile and a stub `uv` that runs import-linter 2.16.

| Run | Result |
|---|---|
| The 33 cases of `evidence/contract-cases.md` through `make check-architecture` | 33 as expected |
| A scaffolded library with one present row | 5 contracts kept; `check_contracts.py` exit 0 |
| `OVERWRITE` as `0`, `no`, `yes`, `11`, `1 0`, empty and unset, as argument and environment | no `--overwrite`; only exactly `1` gives it |
| The fixture's `architecture/` with ADR-0002 seeded, in a scaffolded product, `quality/` in `.quality/` with `.version` set to the Makefile's `QUALITY_VERSION`; `make records-rdf`, then the first query's run line | no download, both exit 0, the answer is ADR-0002 |

Not run: the Antora builds were not repeated; `records-flip` does not exist yet, so its derive line
is unproven until task 1.6.
