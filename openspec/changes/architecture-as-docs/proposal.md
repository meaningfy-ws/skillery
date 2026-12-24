# EPIC: Skillery follows its own 5.x setup: architecture records, an Antora site for two readers, OpenSpec 2

**Parents:** `documentation-restructure` (archived 2026-12-23), UC-W19, specs `architecture-records`, `living-specification`, `documentation-site`, `user-documentation`, `catalogue-architecture`, `catalogue-model`
**Starts after:** none

## Why

Skillery asks every project to keep its architecture as checked records, to publish with Antora and to
pin a current OpenSpec. It does none of the three itself:

- **No architecture records.** There is no `architecture/` folder, no driver or decision record and no
  `make check-records`. The 24 use cases are not in the form `make check-specs` reads.
- **A different site.** The 5.1.0 site is MkDocs; `project-setup` gives every project Antora.
- **An old OpenSpec.** The pin is `1.4.1`, and the upgrade guide tells projects to set it. The latest is
  `2.4.2`. Under it 55 of the 81 living specs fail strict validation, and the `/opsx:*` commands that
  about 40 files name no longer exist.

The site is also hard to use, as the owner's feedback of 2026-12-23 says:

- Engineers and business users share one flat menu.
- The use-case and catalogue-map pages are maintainer inventories; the map draws 138 and 382 edges.
- The practice page does not say how or when to use an agent, a bot or a workflow.
- Old pages contradict the skills or are out of date.
- Installing devops also installs consulting, for one decision card.

Evidence: `inputs/analysis.md` (site) and `inputs/analysis-upgrade.md` (records, Antora, OpenSpec).

## Appetite

VERY LARGE

## Kind

development. The architecture records state what skillery already is; they decide nothing new
(spec `documentation-workflow`, *Architecture pages are recorded as built, never re-decided*).

## Solution outline

Upgrade OpenSpec first, so that every later stage validates with the new pin. Then add the records,
move the site, and reshape it. Delete or point to a skill before writing; generate from sources that exist.

| Concern | Outcome |
|---|---|
| OpenSpec | pinned `2.4.2` in the repository, the scaffold, the upgrade guide and the dependency register; `/opsx:*` names give way to the `openspec-*` skills; the 55 specs pass strict validation with their rules unchanged |
| Architecture records | `architecture/` in the scaffold's layout: index page, tables of drivers, decisions, components and use cases, decision pages, readers list; `make check-records`, `make check-specs` and `make page-read` run in `make validate` and CI |
| Use cases | the 24 files move to `architecture/use-cases/<name>/spec.md`, one `use-cases.csv` row each |
| Site | Antora: `docs/modules/ROOT/pages/` and the architecture component; MkDocs and mike are removed |
| Generators | the existing generators write AsciiDoc, the menu included; drift tests follow |
| Use-case views | one generated view for the user (when to use it, what you get, how to start it); the gap map moves to the development pages |
| Catalogue map | the two large diagrams give way to one small diagram per bundle |
| Practice page | a short "agents, bots and workflows: which do I use" text, and one generated diagram per workflow |
| Two audiences | each bundle declares its audience; the role list, bundle chooser, menu and use-case view group by it |
| Devops dependency | `executive-communication` moves to core; devops no longer requires consulting |
| Operating systems | one table on the setup page: what runs on both, what differs, what is untested |
| Removals | the philosophy page, future features, and the engineering standards pages except one pointer page |
| Glossary | moves under Bundles, out of the top menu |

## Success measure

**Checks**, each run on the branch:

| Check | Baseline on `develop` at `85849777` | Target |
|---|---|---|
| `npx @fission-ai/openspec@2.4.2 validate --all --strict` | 26 of 81 pass | 81 of 81 |
| `make check-records`, `make check-specs` | targets do not exist | both exit 0, with at least one `present` driver, decision, component and all 24 use cases |
| Markdown pages under `docs/`, outside `docs/rules/` and `usage-reports/` | 99 | 0 |
| Strict Antora build in `make validate` | no Antora build | passes |
| Files in which the lint rule `no_opsx_commands` finds `/opsx:` (prose of skills, agents, docs, mods and the registers; matchers, fixtures and history exempt) | 23 | 0 |

**Cold read.** A cold reader, given only the built site, answers each task from the home page in at
most three pages:

1. As an engineer, how do I start the agent that shapes an EPIC, and when would a bot do it instead?
2. As a business user, what can I ask for to get a proposal, and what do I get?
3. I work on Windows: which parts differ or are untested?
4. Which bundle owns `executive-communication`, and what does devops install with it?
5. Which decision explains why skills are grouped into bundles, and who read it back?

- **Inputs:** the built site of the branch.
- **Baseline:** the same tasks on the 5.1.0 site, run before the first change.
- **Not allowed:** reading repository files outside the site, hints from an author, relaxing
  `--strict`, or marking a record `present` that no listed person has read.
- **Also:** no diagram on the site above 40 edges.

## Demo

The owner:

1. runs `make validate` and sees the records, the specs and the Antora build pass;
2. opens the built site, follows the technical path and the business path from the home page, and
   opens the architecture section to a decision page and a use case;
3. installs `meaningfy-devops` alone and sees that consulting does not come with it.

## Key decisions

DEC-2 to DEC-7 are the owner's decisions of round 1; DEC-1 and DEC-9 to DEC-15 those of rounds 2 and 3
(`inputs/qa.md`).

- **DEC-1** Skillery keeps its architecture as 5.x records in `architecture/`. Because: it must follow the method it ships. So: the scaffold's architecture component, tables and checks, used as shipped.
- **DEC-2** `executive-communication` moves to `meaningfy-core`. Because: devops needs only its decision card, and a skill shared by bundles that do not require each other belongs in core. So: move it in `bundles.yaml`, drop the devops requirement, mark the rename breaking.
- **DEC-3** One site, two labelled groups; devops is technical. Because: two sites would double the upkeep. So: an `audience` value per bundle, read by the generator.
- **DEC-4** The future features page is deleted; open items live in `openspec/roadmap.yaml`. Because: the page is out of date and the roadmap already holds open work. So: move the open rows, point the lint and the spec at the roadmap.
- **DEC-5** Engineering standards become one page mapping each concern to its owning skill. Because: the pages restate the skills or recommend replaced tools. So: delete the others and repoint their links.
- **DEC-6** The glossary stays, in the Bundles section. Because: bundle pages need its terms. So: move it and update the generated link.
- **DEC-7** The philosophy page is deleted. Because: it dates too fast. So: delete it and its four links.
- **DEC-8** No new page generator. Because: `tools/skill_inventory.py` already reads every source needed. So: extend it, and keep each view under its drift test; check scripts are copied from the scaffold.
- **DEC-9** One EPIC holds the OpenSpec upgrade, the records and the site. Because: the owner wants them delivered and released together. So: stages in the order of the outline, each releasable. Not: three EPICs, which the method prescribes at this size; the cost is a longer run on one branch.
- **DEC-10** OpenSpec is pinned at `2.4.2`, validation stays strict. Because: the guide must not tell a project to install a release 28 versions old. So: raise every stated pin, rename the commands, and shorten each long requirement by moving text into scenarios or splitting it, changing no rule.
- **DEC-11** The whole site moves to Antora. Because: skillery gives every project Antora and must use it. So: the scaffold's playbooks and layout; `mkdocs.yml`, the MkDocs hook and its requirements are deleted.
- **DEC-12** The pages convert in one scripted pass. Because: two site builders side by side double the link work. So: a Markdown to AsciiDoc converter run once, a link-fix pass, then hand edits only where the strict build fails.
- **DEC-13** Generators write AsciiDoc directly. Because: a build-time conversion is a second path to maintain. So: change each renderer and its drift test.
- **DEC-14** The next release publishes the Antora site as its own version; the 5.1.0 MkDocs version stays on `gh-pages` untouched. Because: readers of 5.1.0 keep their documentation. So: `latest` points to the Antora site; old page addresses under `latest` break and get no redirect.
- **DEC-15** Skillery adopts the architecture and its checks, not the Standard tier. Because: the other checks were written for product code. So: no `quality-profile.toml`, `QUALITY_VERSION`, layering or Semgrep check, and no `uv_build` move.
- **DEC-16** Records start as `draft` and become `present` when a person on `architecture/readers.txt` has read them back. Because: the records spec forbids an agent as reader. So: delivery writes the rows from the archived changes and the living specs, and stops for the owner's reading before the stage that needs `present` rows closes.

## Rabbit-holes

- Rewriting pages while converting them: convert, then fix only what the build rejects.
- Promoting every past `DEC-` to a decision record: only those that still shape the catalogue.
- Rewording a spec while shortening it: move sentences, do not improve them.
- Rewriting the engineering standards: point to the skill, and report a gap in a skill as feedback.
- Deriving C4 diagrams from code: the two diagrams are small and written by hand.
- A second level of use case: the 24 stay White; no Blue use case is written.
- Claiming Windows support that no run has shown: write "untested".
- OpenSpec presets, lifecycle actions and stores (new in 2.x): not adopted.

## No-gos

- No Standard-tier adoption beyond DEC-15, and no second site builder after the move.
- No redirects for 5.1.0 page addresses, and no rebuild of the 5.1.0 site.
- No change to what a scaffolded project receives, except the OpenSpec pin and the command names.
- No new page generator and no new skill or agent.
- No new Windows scripts or Windows CI job.
- No other bundle moves or renames; sales keeps requiring consulting.
- No change to a skill's rules: skill edits are command names, links and the pin.
- No rewrite of bundle pages, user guides or the development pages beyond conversion.

---

## What Changes

- **BREAKING** `bundles.yaml`: `executive-communication` moves to `meaningfy-core`; `meaningfy-devops` drops `requires`.
- **BREAKING** OpenSpec `2.4.2`: the pin files, `dependencies.yaml`, `quality/setup-manifest.json`, the `project-setup` scaffold and templates, the upgrade guide; `/opsx:*` names in skills, `mods/navigator`, docs, specs, `hooks.yaml`.
- `openspec/specs/`: 55 specs shortened.
- `architecture/` added; `use-cases/` moves into it; `Makefile`, CI and `tools/repo_lint` follow.
- `docs/` becomes an Antora component; `mkdocs.yml`, `tools/docs_site/`, `requirements-docs.txt` removed; `.github/workflows/validate.yml` and `releases.yml` build and publish with Antora.
- `tools/skill_inventory.py`, `tools/bundle_gen`, `tools/artefact_overview.py`: AsciiDoc output, audience value, user use-case view, per-bundle and per-workflow diagrams, the menu.
- Deleted: philosophy page, future features page, engineering standards pages except one.

## Capabilities

### New Capabilities

none

### Modified Capabilities

- `documentation-site`: Antora instead of MkDocs; versions; the strict build.
- `user-documentation`: two audiences, practice page, operating systems, glossary place, page paths.
- `catalogue-architecture`: where use cases live and their two views; the architecture section; where open features live.
- `catalogue-model`: the map's place and diagrams; the documentation register's paths.
- `architecture-records`: skillery keeps its own records under the same check.
- `distribution`: the command names in skill bodies; the bundle's `audience` key.
- `ai-domain-model`: the command names.
- `catalogue-governance`: the top-level folders; devops without consulting; the command names.
- `sales-method-ownership`: where use cases live.
- The other specs among the 55: shortened in place, no rule changed; page paths repointed in place.

## Impact

- Installed users of `meaningfy-consulting:executive-communication` and of devops.
- Projects on the spine: the upgrade guide gains the step to OpenSpec `2.4.2`.
- Readers with a bookmarked 5.1.0 page under `latest`.
- `docs/`, `architecture/`, `use-cases/`, `openspec/specs/`, `README.md`, `CONTRIBUTING.md`, `tools/`, `tests/`, `skills/`, `mods/navigator`, `.github/workflows/`, generated bundle files.
