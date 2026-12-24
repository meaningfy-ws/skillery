# EPIC: documentation restructure

Written after delivery, from the merged pull requests and the files on `develop`. The work was done
ad hoc on the owner's word, "start the fixes now and the rest as an adhoc implementation, we will
write the spec and plan postmortem", and released in 5.1.0 on 2026-12-23.

Parents: none. Starts after: none.

## Why

An analysis of `develop` at `9798c7ee` ([`inputs/seeds/docs-analysis.md`](inputs/seeds/docs-analysis.md))
found guides and bundle descriptions that stated false things, no page per bundle, no uninstall
command, install told in three places that pointed at each other, and developer pages mixed with user
pages.

## Appetite

`VERY LARGE`: many pages moved and the generator extended, delivered in stages. None was set before
delivery; this record assigns it.

## Kind

`development`, assigned by this record.

## Solution outline

`docs/` is organised by reader: one install page, one page per bundle under `docs/bundles/` with its
user guides, a cross-bundle practice page, one developer section under `docs/development/`, and a
glossary. Lists that follow the catalogue are generated and drift-checked. Each release publishes
`docs/` to GitHub Pages as its own version.

## Success measure

No target was set before delivery. What was measured: three cold reads of `develop` that scored it,
out of 10, for several kinds of reader. The first says that one reader simulated them.

| Read | Commit | Developer | Sales | Architect | Contributor |
|---|---|---|---|---|---|
| [1](inputs/seeds/cold-read-1.md) | `7bf50eed` | 6 | 3 | 6 | 7 |
| [2](inputs/seeds/cold-read-2.md) | `95f31993` | 7 | 4 | 7 | 6 |
| [3](inputs/seeds/cold-read-3.md) | `135bb059` | 6 | 4 | 6 | 6 |

The third read's fixes (#936) were not read again.

## Demo

<https://meaningfy-ws.github.io/skillery/>: the home page, a bundle page, the version switcher.
On 2026-12-23 the address answered 200 and `gh-pages` held version 5.1.0 as `latest`.

## Key decisions

Taken by the owner. Where no reason was recorded, none is given.

- **DEC-1** One install page, `docs/environment/setup.md`. Because: install was told in three places
  that pointed at each other. So: `setup-claude.md` is merged into it and deleted.
- **DEC-2** Bundle pages are generated, with a drift check. Because: hand-written bundle lists had
  drifted. So: `tools/skill_inventory.py` renders them and validation fails on a stale page.
- **DEC-3** User guides live under `docs/bundles/`, and each bundle page has First use and Way of
  working. Because: daily use was spread over folders none of which was organised by bundle. So: the
  guides move beside their bundle page.
- **DEC-4** One developer section. Because: developer pages sat in the user folders. So: they move
  under `docs/development/`.
- **DEC-5** A documentation site on GitHub Pages, deployed on every release, one version per release.
  Because: readers need the documentation of the release they installed. So: MkDocs with mike in the
  `releases` workflow. The analysis had recommended no site yet; the owner decided otherwise.
- **DEC-6** The published site excludes the usage reports and `docs/rules/`. So: `exclude_docs` in
  `mkdocs.yml`; the reason recorded for the usage reports is that they name a machine.
- **DEC-7** MCP and Odoo values are set per deployment by the operator of that computer. So:
  `mcp-setup.md` says so and gives no values.
- **DEC-8** The cold-read loop stops after three rounds, at scores of about 6 (sales 4). So: what the
  third read left is not worked on in this change.

## Rabbit-holes

- The site build needs pinned packages that must resolve together with the development ones: a `click`
  pin broke a fresh `make install` and was fixed in #937.
- Releases 5.0.0 and earlier fail the strict build on their own links, so they are not on the site.

## No-gos

- No Antora (the analysis, "Left alone").
- No backfill of the site for releases before 5.1.0.
- The ten missing Quick Starts are separate skill work.

## What Changes

| PR | What it delivered |
|---|---|
| #916 | False statements in guides and bundle descriptions corrected |
| #917 | Developer pages moved into `docs/development/`; First steps in `CONTRIBUTING.md` |
| #918 | One generated page per bundle, and the chooser |
| #926 | One install page; `setup-claude.md` deleted |
| #927 | User guides beside their bundle page; First use and Way of working; `docs/practice/README.md` |
| #928 | Documentation site published per release |
| #929 | First cold-read findings |
| #930 | Who sets the MCP and Odoo values |
| #931 | One-screen landing page of the site |
| #932 | Second cold-read findings; glossary |
| #933 | BDD order in `epic-planning`; commit authority in the `project-setup` template |
| #936 | Third cold-read findings |
| #937 | `click` pin, so that `make install` resolves |

## Capabilities

- New: `documentation-site`, `user-documentation`.
- Modified: `external-dependency-register` (bundle-page grouping added; two requirements renamed
  paths), `distribution`, `session-retrospective`, `stage-automation` (renamed paths only). #917 and
  #926 had already edited those path strings in the living specs, with no change folder; the MODIFIED
  deltas record that text and change nothing. For `distribution` the delta holds only the superpowers
  requirement: #926 also renamed paths in "Claude install runbook" and "Single-home authoring rule",
  which no delta restates because their text is listed under Open.

## Impact

`docs/`, `README.md`, `CONTRIBUTING.md`, `mkdocs.yml`, `requirements-docs.txt`, `Makefile`,
`tools/skill_inventory.py`, `tools/docs_site/`, `tools/repo_lint/`, `.github/workflows/`,
`bundles.yaml`, `dependencies.yaml`, `hooks.yaml`, `use-cases/`, `CHANGELOG.md`, and tests. Under
`skills/`: `epic-delivery`, `epic-planning`, `formal-reasoning`, `project-setup`, `sales-operations`,
`service-reliability`, `session-retrospective` and `spec-stewardship`. The generated
`bundles/*/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. Contributors run
`make install` once.

## Proposed by the analysis and not delivered

- `upgrading-to-5.md` stays in `docs/development/`; the analysis moved it to the building bundle after
  its steps had been run.
- `semantic-layer-services.md` was not merged into `services/index.md`.
- `catalogue-architecture.md` keeps its agent roster.
- No bundle page has the "Limits and troubleshooting" section of the proposed page skeleton.
- No bundle page lists the use cases it serves.

## Open

None of these is fixed by this change.

| Where | What is wrong |
|---|---|
| `openspec/specs/distribution/spec.md`, lines 76-78 (and 79-80, 98-99) | The runbook rules still read as if the runbook and the page it links were two files |
| `openspec/specs/distribution/spec.md`, lines 148-149 | The install hierarchy names `setup.md` twice |
| `openspec/specs/skill-crafting-method/spec.md`, line 35 | Looks for `skill-creator` in `setup.md`; the methods table is in `external-dependencies.md` |
| `dependencies.yaml`, OpenSpec `used_by` | Names no devops skill, so the devops page's dependency table omits OpenSpec |
| `hooks.yaml`, `docs/development/hooks.md`, `project-setup` templates | Still say GitNexus runs at stage start |
| `pyproject.toml`, `package.json` | Python and Node floors lower than `CONTRIBUTING.md` says the tests need |
| `skillery_roadmap.egg-info` | Left at the root by a run, it fails a first `make validate` |
| Ten skills | No Quick Start: `assurance-profile`, `meaningfy-code-review`, `meaningfy-voice`, `spec-stewardship`, `stage-check`, `vault-capture`, `vault-project`, `vault-promote`, `vault-resume`, `vault-tidy` |

Left by the third cold read, apart from the site being absent (answered by the 5.1.0 publish): sales
setup names nobody to ask (5), commands that do not work off Linux (12), no update or removal command
for external skills (13), which application to use (14), two role sets with no mapping (16).
