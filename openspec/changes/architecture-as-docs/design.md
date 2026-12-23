> Derives from: EPIC `architecture-as-docs` (`proposal.md`)

## Records touched

- Use cases UC-W1 to UC-W24 (`use-cases/`), UC-W19 as parent.
- The specs of this change's deltas, and `use-case-requirements`, `living-specification`.
- Schema `quality/architecture-records/records.yaml`; the use case form
  `skills/architecture/references/use-cases-cockburn.md`.
- No driver or decision record exists yet; stage 3 writes the first.

## Context

Measurements: `inputs/analysis.md`, `inputs/analysis-upgrade.md`. What the design leans on:

- A spec delta reaches `openspec/specs/` only at archive; `make validate-spine` validates the
  living specs with the pinned OpenSpec (`1.4.1`).
- The scaffold ships the architecture component, the Antora site files and the check scripts
  (`skills/project-setup/assets/templates/`); the scripts need the standard library and LinkML only.
- A use case is one Cockburn file with YAML frontmatter, from which the lint and the generator read
  `served_by`, `area`, `status` and `change`. No use case has a `SHALL` sentence.
- CI (`validate.yml`) runs single commands, not `make validate`, on a shallow checkout with no tag.
- The code index stayed 594 commits behind after a re-index (impact lines: `tasks.md`).

## Goals / Non-Goals

**Goals:** the five checks and the cold read of the proposal's Success measure; INV-1 to INV-4.

**Non-Goals:** the proposal's No-gos; rewording a converted page.

## Decisions

### D-1 Long requirements are shortened in the living specs, in place
The 55 specs are edited directly, with no delta. Because: a delta lands only at archive, and DEC-10
needs strict validation under `2.4.2` to pass inside this change. So: stage 1 edits them while
`1.4.1` is pinned (a short requirement passes both) and INV-1 guards the meaning. This deviates from
"specs change by delta"; accepted in the closing round.

### D-2 Shortening keeps every sentence; only names and bare scenarios are new
A requirement over 500 characters keeps its first normative sentence; each further sentence moves,
unchanged, into a scenario of it or into a new requirement. Because: DEC-10 allows no rule change,
and OpenSpec asks every requirement for a name, a `SHALL` or `MUST` and a scenario. So: the only new
text is a requirement name and, where a new requirement has no example sentence, one scenario
restating its rule as WHEN and THEN. Each is a row of `evidence/spec-shortening.tsv`; the stage
check reads the rows against the baseline and stage 1's pull request shows them to the owner.

### D-3 The pin is raised after the specs pass
Stage 2 raises every pin and runs `openspec update`, which replaces the generated `openspec-*`
skills. Because: INV-2. So: stage 1 ends green under `2.4.2` while `1.4.1` is still the pin.

### D-4 Command names are mapped one to one, in prose
`/opsx:explore`, `propose`, `apply`, `archive`, `sync` become `/openspec-explore`,
`/openspec-propose`, `/openspec-apply-change`, `/openspec-archive-change`, `/openspec-sync-specs`;
a mention of `/opsx:verify` names the check it meant. Because: OpenSpec 2.0.0 removed the commands.
So: a lint rule `no_opsx_commands` fails `/opsx:` in `skills/`, `agents/`, `docs/`, `mods/`,
`README.md`, `hooks.yaml` and `dependencies.yaml`. Matchers, recorded fixtures, the guide's map and
history are exempt: the table "D-4 exemptions" of `inputs/task-batches.md`.

### D-5 Skillery runs the scaffold's check scripts where they are
`make check-records`, `page-read`, `records-rdf`, `check-specs` and `specs-project` call the scripts
in `skills/project-setup/assets/templates/quality/` with the schema in `quality/`. Because: INV-4
and DEC-15. So: no copy, no `QUALITY_VERSION`. CI runs `check-records` and `check-specs`;
`page-read` is the owner's act and runs in neither `validate` nor CI.

### D-6 A use case's catalogue facts move to a file beside it
`served_by`, `area`, `status` and `change` live in
`architecture/use-cases/<white-name-kebab>/catalogue.yaml`. Because: the form has no frontmatter
(line 1 is `# UC-W<n> <name>`) and the site copies the file as it is. So: the lint's three use-case
rules and `collect_use_cases` read `catalogue.yaml`; the other frontmatter values go into the body.

### D-7 A use case folder is named as the spec says
`<white-name-kebab>`, from the title on line 1, not from today's file name. Because: skillery
follows `use-case-requirements`. So: `programming-partner-and-team-lead`; where that name is already
a capability under `openspec/specs/`, the folder takes the suffix `-use-case`.

### D-8 The Cockburn file maps by the shipped table
Each section goes where `use-cases-cockburn.md` puts it; the guarantee line is
`The catalogue SHALL <success_guarantee>`, in the frontmatter's words. Because: the form needs a
`SHALL` line. So: no other sentence is written. Artefacts, Evidence, Feedback Loop, Slices and Open
Points (with its confidence rating) stay under bold labels in `## Purpose`. The lint and the
generator read each field there: a section by its bold label, the primary actor on the metadata
line, the trigger under `**Trigger:**`, the guarantee on the `SHALL` line.

### D-9 One Antora build per release, placed in mike's folder layout
The release job builds the release's worktree with the local playbook and copies the output to
`gh-pages` as `<version>/`, moves `latest/` and adds the version to `versions.json`. Because: DEC-14
keeps the 5.1.0 folder, and earlier tags hold no Antora sources. So: `publish.py` keeps
`source-ref`; `deploy` copies a built folder; publishing an older release again never moves
`latest`. Neither layout was read at planning: task 5.12 records both first.

### D-10 The menu is generated, and it reaches the architecture
`tools/skill_inventory.py` writes `docs/modules/ROOT/nav.adoc` from the page tree, with entries for
the architecture index, decisions and use cases. Because: the site spec forbids hand-written
navigation. So: one more output under the drift test; task 6.2 groups it by audience.

### D-11 The conversion is a run, not a kept tool
`kramdoc` (the `kramdown-asciidoc` gem) converts each page; a throwaway script moves files and
rewrites links. Because: DEC-8. So: commands and script go verbatim to `evidence/conversion.md`.

### D-12 Paths after the move
| Today | After |
|---|---|
| `docs/<section>/<page>.md` | `docs/modules/ROOT/pages/<section>/<page>.adoc` |
| `docs/<section>/README.md` | `docs/modules/ROOT/pages/<section>/index.adoc` |
| `docs/<page>.md` | `docs/modules/ROOT/pages/<page>.adoc` |
| images, `.puml`, `.svg` beside a page | `docs/modules/ROOT/images/<section>/` |
| `docs/rules/`, `docs/development/usage-reports/` | unchanged, Markdown, outside the component |
| `opsx-runbook.md` | `openspec-runbook.adoc` |

### D-13 Markdown files link to pages by repository path, and the lint reads AsciiDoc
`README.md`, skills and specs keep relative links, now to `.adoc` paths, because they are read on
GitHub. So: `broken_links` checks that an `.adoc` target exists, and `_iter_text_files` yields
`.adoc`, so every rule that read the pages still does. Links between pages are `xref:`, checked by
the strict build; a page's link to a file outside the site is a GitHub address, as today.

### D-14 Records are written from named sources and start as draft
Each table's rows come from the sources of the table "D-14 sources" of `inputs/task-batches.md`;
decisions are the archived ones the owner picks (task 3.5). Because: DEC-16 and "never invent". So:
every row is `draft` until the owner's reading in stage 7.

### D-15 `executive-communication` moves with its tests and probes
The skill folder stays; `bundles.yaml` changes its bundle. Because: DEC-2. So: a breaking CHANGELOG line.

### D-16 The audience is a key of the bundle
`bundles.yaml` gains `audience: technical | business | all`; `tools/bundle_gen` rejects another
value. Because: DEC-3. So: the generator groups by it. A use case takes the audience of the bundle
of its first `served_by` agent, or of its first skill, and its start line names that agent or
skill; a `missing` one shows "not yet available".

### D-17 The deltas are re-based after stage 1
Because: a `MODIFIED` delta replaces by requirement name, so a part split off in stage 1 would keep
its old words. So: task 1.31 adds a `MODIFIED` entry for each split part the EPIC changes.

### D-18 The scaffold comparison is evidence, not a kept test
After stages 2, 5 and 6 a project is scaffolded from `v5.1.0` and from the branch, and the diff goes
to `evidence/scaffold-diff.md`. Because: CI has no tag, and the next release changes template lines
of its own. So: INV-3 is checked three times by a recorded command.

### D-19 The shortening guard lives as long as the change
`tests/test_spec_shortening.py` reads this change's table and is deleted in the last task. Because:
the table moves at archive, and later spec edits are legitimate.

### D-20 A page path in a living spec is repointed in place
The 21 living specs that name a `docs/….md` path are edited directly in stage 5. Because: until
archive they would name files that no longer exist. So: only path tokens change
(`git diff --word-diff`); the same deviation as D-1, accepted with it.

## Algorithm / approach

Each stage ends with `make validate` green (INV-2) and merges by its own pull request.
Every step is safe to run again: generators and `specs-project` overwrite their outputs, and the
conversion starts from a clean tree.

The stages are the sections of `tasks.md`, in order: specs, OpenSpec 2.4.2, records, use cases,
Antora (it holds the riskiest task, 5.3, and merges with no other stage), reshape, close.

Worked examples of D-2 and of D-6 to D-8 (UC-W18): `inputs/task-batches.md`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Reword a requirement while shortening it | Move whole sentences (D-2) | INV-1 |
| Copy the check scripts into `scripts/quality/` | Run them from the templates (D-5) | INV-4 |
| Edit a template so that skillery's site builds | Change skillery's own copy | INV-3 |
| Replace `/opsx:` in a matcher or a fixture | Leave D-4's rows | installed projects type it |

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | For each shortened spec, every baseline sentence is found verbatim (a `docs/` path token compared as a placeholder, D-20), no baseline scenario name is missing, and each new name or written scenario is a row of `evidence/spec-shortening.tsv` | history | holds: a requirement split in two, all sentences found; breaks: an "except …" sentence dropped | create: none; update: 1.2 to 1.29, 1.31, 5.52 to 5.58 (paths only); replace: none; delete: none (a removal is by delta, at archive); bulk or import: `make specs-project` (new folders only); internal: none | service: `tests/test_spec_shortening.py` (D-19) | one property over the table, `test_spec_shortening_keeps_rules`; the bulk path by `test_projection_leaves_foreign_specs` (task 3.2) |
| INV-2 | At each stage's last commit `make validate` and the pinned strict validation exit 0 | history | holds: stage 1 ends green under `1.4.1`; breaks: the pin raised with a long requirement left | create, update, replace, delete: every task; bulk or import: 5.3; internal: `openspec update` (2.1) | service: CI `validate.yml` and the stage check | the two commands at each stage check; CI on the pull request |
| INV-3 | A project scaffolded at this branch differs from one at `v5.1.0` only in the lines of `evidence/scaffold-diff.md`: the OpenSpec pin, the command names, the two removed links (philosophy, engineering standards) | state | holds: `Makefile` differs in `OPENSPEC_VERSION` only; breaks: `antora-playbook.yml.tmpl` edited for skillery | create: none; update: 2.3, 2.6 to 2.8; replace: none; delete: 6.13 to 6.28; bulk or import: none; internal: `make bundles` | service: the stage check (D-18) | the recorded scaffold-and-diff command covers every path: task 2.16, repeated by the stage checks of stages 5 and 6 |
| INV-4 | Each use case, decision and driver has one source file; no hand-written page under `docs/` defines its id (a heading or the first cell of a table row starts with a value of the `id` column of the three tables) | state | holds: the use-case view is generated from `spec.md`; breaks: a page keeps a typed decisions table | create: 3.4 to 3.7, 4.1 to 4.24; update: 3.8; replace: 6.3; delete: none; bulk or import: 5.3; internal: the generators | service: `tools/repo_lint` | lint rule `record_single_source` (5.17): a fixture for a page that defines an id (create, update, bulk), one that cites an id, and a generated view (replace, internal) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A requirement cannot go under 500 characters by D-2 | `2.4.2` strict | stop that spec, list the sentence for the owner; never reword |
| `openspec update` rewrites a file skillery edited | `git status` after 2.1 | restore it, log it |
| `2.4.2` rejects the `meaningfy` schema | `schema validate` in 2.1 | fix the schema and the scaffold's copy in one task; the line joins `scaffold-diff.md` |
| A converted use case fails the form check | task 4.1, on UC-W18 | fix D-8's mapping before 4.2 |
| A projected spec name is already a capability | `specs-project` prints `conflict` | D-7's suffix; never rename the capability |
| `kramdoc` mangles a table, admonition or mermaid block | strict build; page count | hand-fix that page; list it in `evidence/conversion.md` |
| A link target is missing after the move | Antora strict; `broken_links` | fix the link; never lower the log level |
| Antora passes a broken anchor | task 5.10's test | the lead asks: drop "or anchor" from the delta, or add an anchor check to `broken_links` |
| A release tag holds no `docs/antora.yml` | `publish.py source-ref` | exit 1 naming the tag; the release stays published |
| An older release is published again | `publish.py deploy` | its folder is rebuilt; `latest` does not move |
| The owner's reading is not available at stage 7 | lead | stop before the merge and ask |

## Risks / Trade-offs

- **RISK-1** Some specs cannot be shortened by D-2. Likely for a few; stage 1 stalls. Mitigation:
  the trial (1.2), the error-matrix stop, the owner decides.
- **RISK-2** The conversion leaves many pages to fix by hand. Likely; stage 5 outgrows its size.
  Mitigation: the trial (5.2); above 30 hand-fixed pages the lead asks.
- **RISK-3** Bookmarked addresses under `latest` break. Certain; low. Accepted by DEC-14.
- **RISK-4** Installed projects still type `/opsx:*`. Likely; a command not found. Mitigation: the
  upgrade guide's section, a breaking CHANGELOG line, the kept navigator matcher.
- **RISK-5** `develop` moves under seven stages. Likely; conflicts on generated pages. Mitigation:
  each stage merges on its own.
- **RISK-6** In-place spec edits (D-1, D-20) bypass the delta trail. Certain; no archive record per
  requirement. Mitigation: the table, INV-1, the pull request.
- **RISK-7** The Antora default UI has no version switcher. Likely; 5.1.0 not reachable from the
  menu. Mitigation: task 5.13's partial, else a home-page link.
- **RISK-8** `kramdown-asciidoc` is a Ruby gem, new to the repository. Certain; one more runtime on
  the converting machine. Accepted for a one-off run; not installed in CI.

## Open Questions

- Which archived changes become decision records: the owner marks the list of task 3.5.
- Whether Antora fails on a broken anchor: task 5.10 finds out.
