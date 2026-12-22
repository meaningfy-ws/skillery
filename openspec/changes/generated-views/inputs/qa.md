# Shaping record: generated-views (2026-12-20)

Secondary input, never groomed. Shaped by a planner subagent, which cannot ask the owner: round 1
goes to the main session, which asks the owner and returns the answers.

## Input set

- `seeds/handover-living-specification.md`, `seeds/handover-modelling-architecture.md` (pointers;
  sections listed there), `seeds/session-brief.md` (verbatim).
- Parents, read only in their worktrees: `architecture-records` (`proposal.md`, `design.md`,
  `evidence/spike.md`), `use-case-requirements` (`proposal.md`, `design.md`, `evidence/spike.md`,
  `inputs/qa.md`), `living-specification` (`proposal.md`). `source-changes` has no files yet.
- Method: `epic-planning` and its `seed-intake.md`; `clarity-gate`; `bdd-gherkin`;
  `live-conversation`; `AGENTS.md`.
- What this EPIC would touch: `skills/project-setup/assets/templates/root/dot-importlinter.tmpl`,
  `.../quality/check_contracts.py`, `.../quality/check_test_integrity.py` (`K6_NAMES`),
  `.../root/Makefile.tmpl` (`check-architecture`, `build-docs`), `.../docs/` playbooks and
  `package.json.tmpl`, `skills/project-setup/references/architecture-guardrails.md`,
  `skills/assurance-profile/assets/tiers.tsv` (row `layers`), `skills/spec-stewardship/SKILL.md`
  (the orientation index section), `openspec/config.yaml` and its template.

## Facts found while reading (they correct or complete the brief)

- **F-1 The components table holds what the contracts need.** `architecture-records` D-3 gives each
  `components.csv` row `id`, `package` and `depends_on` (space-separated `C-` ids). With
  import-linter 2.16 (the scaffold's pin), that is enough for: one exhaustive `layers` contract over
  the root package whose one level lists every component as non-independent siblings (`a : b`),
  and one `forbidden` contract per component naming the components it does not list. No tier column
  is needed, so `architecture-records`' no-go on a tier column stands (spike, below).
- **F-2 The template's `.importlinter` holds more than component edges:** the `domain-no-io`
  forbidden list of external packages, the cosmic-python layers, and `ignore_imports` or
  `exhaustive_ignores` entries that `check_contracts.py` requires to carry a decision comment. The
  generated file must still pass `check_contracts.py`; the spike's did (exit 0).
- **F-3 `.importlinter` is a protected file.** `check_test_integrity.py` lists it in `K6_NAMES`, so a
  regenerated file after a `components.csv` edit is an integrity-guard finding lifted by a decision
  line.
- **F-4 The scaffold is single-component by default.** With no component rows there is nothing to
  generate; the template's file stays as it is.
- **F-5 Use case pages need no committed generated file.** Antora's official collector extension
  (`@antora/collector-extension` 1.0.3) runs a command at build time and imports its output into the
  content catalogue; a nav file and an `antora.yml` in that output merge into the component. Nothing
  generated is committed, so nothing can go stale and no freshness gate is needed for these pages.
- **F-6 Asciidoctor renders the use case file as written.** Copied unchanged into a `.adoc` page,
  the `use-case-requirements` template (headings, bold labels, bullet lists, inline code) renders
  correctly. A Markdown link (bracketed text, then the address in parentheses) shows raw; Markdown pipe tables are not AsciiDoc either.
  Pandoc (`-f gfm -t asciidoc`) renders both, but demotes the title one level unless shifted, and
  is a system binary that CI and every developer would have to install.
- **F-7 Once includes are counted, one committed file is left to generate.** The index page's tables
  are plain includes (`architecture-records`), the requirements page is a pointer
  (`use-case-requirements` DEC-9), and use case pages would be built at build time (F-5). Only
  `.importlinter` is a committed generated file, so the freshness gate has one target. Nothing reads
  a page-type marker.
- **F-8 The orientation index's need is not proven.** `openspec/config.yaml` is about 1.5 KB in
  Skillery and in the scaffold template; `spec-stewardship` (section "The orientation index",
  lines 66 to 75) defers the generator until proven needed, and no recorded case shows an agent
  reading a whole document for three facts in a scaffolded project.
- **F-9 The pages-owed list needs the identifiers a change touches.** For use cases they are the
  delta headers; for records they are the record delta form that `source-changes` is shaping now.
  Building the list now would guess that form.
- **F-10 The freshness gate needs no new tier row.** `tiers.tsv` row `layers` (off, enforced,
  enforced) already gates `make check-architecture`.
- **F-11 The docs site pins Antora 3.1.14** (`package.json.tmpl`); the spike ran 3.1.15. The
  production playbook builds from the GitHub remote; the spike built from the local worktree and
  from local git objects (both passed), not from a remote.
- **F-12 `make build-docs` passes no `--log-failure-level`,** so a broken xref warns and does not fail
  the build today.

## Spike (run in phase A, 2026-12-20)

Scratch folder `/tmp/gv-spike`, outside the repository, deleted after planning; no spike code kept.

**Use cases in the site.** A two-start-path project (`start_paths: [docs, architecture]`, as
`architecture-records` DEC-1) with `architecture/use-cases/process-request/spec.md` in the
`use-case-requirements` form. `architecture/antora.yml` declares the collector: `run` executes a
ten-line shell script that copies each `spec.md` to
`build/uc/modules/architecture/pages/use-cases/<folder>.adoc` and writes a nav file and an
`antora.yml` naming it; `scan` imports `build/uc`.

| Probe | Result |
|---|---|
| Build from the worktree, Antora 3.1.15, collector 1.0.3 | exit 0; `architecture/use-cases/process-request.html` published |
| Rendering of the copied file | title, Purpose, requirement, both scenarios, bold labels and lists correct; Markdown link shown raw |
| Same file through pandoc 3 (`-f gfm -t asciidoc`) | all correct, link included; title demoted to a section |
| Generated nav merged from the scanned `antora.yml` | "Use cases" with one entry per folder |
| Build from git objects (`worktrees: false`) | exit 0; the collector made its own worktree |
| An xref to a page that no longer exists, at `--log-failure-level=warn` | build fails, naming the xref |

**`.importlinter` from the components table.** A package `pkg` with components `orders`, `billing`,
`commons` and an unclaimed `stray`; `orders` imports `billing`, which its row does not list. The
contracts written as the generator would write them (one `layers` level `orders : billing`, one
`forbidden` contract per component), run with import-linter 2.16:

| Probe | Result |
|---|---|
| `:` siblings in a `layers` level | accepted |
| Unclaimed module `pkg.stray` under `exhaustive = true` | broken: "not listed as layers" |
| `orders` imports `billing`, not in its `depends_on` | broken, naming the import and line |
| `billing` imports `orders`, listed | kept |
| `check_contracts.py` on the file | exit 0 |

A component whose `depends_on` lists every other component yields an empty forbidden list, which
import-linter rejects, so the generator must omit that contract.

## Round 1 (sent 2026-12-20)

Answers returned by the main session on 2026-12-20. Every answer below is a main session default,
shown to the owner; none is an owner answer.

| Q | Answer (main session default, shown to the owner) | Recorded as |
|---|---|---|
| Q1 scope cut | A: items 1 and 2 only, MEDIUM. The four deferrals (page-type marker, single-home lint, orientation index, pages-owed list) go in the proposal with their triggers in plain words; they cut three of the handover's packages, so they are listed for the owner at the close | Appetite, DEC-1 |
| Q2 use cases in the site | A: the collector copies each `spec.md` at build time; Asciidoctor reads it as written; the use case template gains "no Markdown links or tables; cite identifiers", a one-line edit of `use-case-requirements`' template planned here after its archive | DEC-2, DEC-3 |
| Q3 who owns `.importlinter` | A: wholly generated when `components.csv` has rows; hand-owned otherwise | DEC-4 |
| Q4 the integrity guard | A: accept the finding; no guard change | DEC-6 |
| Q5 proof | A: pytest on a fixture, one Antora build skipped without `npx` or network, template text tests, no paid run | DEC-8 |
| Q6 risks | The four accepted or mitigated as listed | RISK-1 to RISK-4 |
| Q7 invariants | The three accepted | INV-1 to INV-3 |
| Confirmations 1 to 6 | Confirmed as written | proposal |

Sibling facts from the main session (`source-changes`, being shaped): git is the merge for records,
with no delta form; a change edits CSV rows on its branch, a new row is planned and names the change
in `realised_by`, one archive step makes those rows present. So the pages-owed trigger reads: the
identifiers a change touched come from the diff of the tables, after `source-changes` is archived.
Planned rows sit in the source while a build is in flight; the guard will watch `architecture/` and
`model/`, consistent with Q4.

## Spike additions (phase B, 2026-12-20)

Run in `/tmp/gv-spike` before deriving the PLAN; recorded in `evidence/spike.md`: import-linter
fails on an absent module named in a `forbidden` contract (as source or target), accepts a wildcard
`<root>.*.domain` that matches some or no modules; the collector merges a scanned `antora.yml`
holding only `nav:`, and an empty scanned folder builds; an HTML comment renders as visible text.

## Owner answers, 2026-12-22

Given in the lead's question round and passed on by the lead. The option texts are what the owner chose.

| Asked | Chosen | Recorded as |
|---|---|---|
| "INV-1: the freshness check passes only on exactly the rendered `.importlinter`. INV-2: its `layers` line names each kept component row once. INV-3: the docs site has one page per distinct existing use case file. INV-4: a hand-written file is changed only with `--overwrite`. Do you confirm them?" | "Confirm all four: INV-1 to INV-4 stand as written, each with its one property test." | Invariants |
| "generated-views generates the import contracts from the present component rows. A change that adds a new import therefore turns `make check-architecture` red on its branch until that change is archived. How should that be handled?" | "Also allow planned rows: the generated contracts also allow the imports that the change's planned row lists, so the branch stays green. This changes DEC-4 of the EPIC; it is the planner's recommendation." | DEC-4, D-2, RISK-6 |

## Amendment round, 2026-12-22

Owner decision of 2026-12-22, passed on by the lead: conflicts are fixed "by small amendments to
source-changes, product-discovery and generated-views, each re-gated".

| Amendment or point | Source | Recorded as |
|---|---|---|
| Queries for `guarded_by` and `mitigated_by` | `architecture-coverage`, `evidence/amendments.md`, AM-2 | DEC-11, D-10, tasks 3.3, 3.5 |
| The derived files are registry rows | `artefact-governance`, `evidence/amendments.md`, AM-4 | DEC-12, D-11, task 4.4 |
| A query for `serves` | re-check | DEC-11, D-10, task 3.4 |
| `use-case-requirements` is delivered | re-check | A-1 to A-4, DEC-3, D-9 |
| Items handed over and not built are named | re-check | DEC-1 |
| An include that does not resolve | re-check | DEC-9, D-7, task 2.7 |

Assumed by the planner, not the owner's words: the query for `serves` and its question; the three
changes added to `Starts after`; that a deferred or cut item returns as a new change.
