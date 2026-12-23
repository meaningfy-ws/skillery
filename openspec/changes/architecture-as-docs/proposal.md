# EPIC: The site serves its two readers, and skillery documents its architecture by its own method

**Parents:** `documentation-restructure` (archived 2026-12-23), UC-W19, specs `user-documentation`, `catalogue-architecture`, `catalogue-model`
**Starts after:** none

## Why

The documentation site released with 5.1.0 is hard to use, and the owner's feedback of 2026-12-23 names why:

- Engineers and business users share one flat menu.
- The use-case and catalogue-map pages are maintainer inventories; the map draws 138 and 382 edges at once.
- The practice page does not say how or when to use an agent, a bot or a workflow.
- Old pages (engineering standards, future features, the coding philosophy) contradict the skills or are out of date.
- Installing devops also installs consulting, for one decision card.

Skillery also has no architecture section, though its own `architecture` skill asks for one. Evidence for
each point: `inputs/analysis.md`.

## Appetite

LARGE

## Kind

development

## Solution outline

Delete or point to a skill first; generate from sources that already exist; write few new pages.

| Concern | Outcome |
|---|---|
| Architecture section | `docs/architecture/`: a short index page (scope, drivers, context and container diagrams, pointers to decisions), use cases, catalogue architecture, catalogue map |
| Use cases | one generated view for the user (when to use it, what you get, how to start it); the gap map moves to the development pages |
| Catalogue map | the two large diagrams give way to one small diagram per bundle |
| Practice page | a short "agents, bots and workflows: which do I use" text, and one generated diagram per workflow |
| Two audiences | each bundle declares its audience; the role list, bundle chooser and use-case view group by it |
| Devops dependency | `executive-communication` moves to core; devops no longer requires consulting |
| Operating systems | one table on the setup page: what runs on both, what differs, what is untested |
| Removals | the philosophy page, future features, and the engineering standards pages except one pointer page |
| Glossary | moves under Bundles, out of the top menu |

## Success measure

A cold reader, given only the built site, answers each task from the home page in at most three pages:

1. As an engineer, how do I start the agent that shapes an EPIC, and when would a bot do it instead?
2. As a business user, what can I ask for to get a proposal, and what do I get?
3. I work on Windows: which parts differ or are untested?
4. Which bundle owns `executive-communication`, and what does devops install with it?

- **Inputs:** the built site of the branch.
- **Baseline:** the same tasks on the 5.1.0 site, run before the first change.
- **Not allowed:** reading repository files outside the site, or hints from an author.
- **Also:** no diagram on the site above 40 edges; no top-level menu entry besides Home and the folders.

## Demo

The owner opens the built site, follows the technical path and the business path from the home page, and
installs `meaningfy-devops` alone to see that consulting does not come with it.

## Key decisions

DEC-1 to DEC-6 are recommendations until the owner answers round 1 (`inputs/qa.md`).

- **DEC-1** The architecture section is Markdown on today's MkDocs site. Because: record tables and Antora would double the work and reverse a release decision of the same day. So: no `architecture/` record tables, no `make check-records`, no Antora.
- **DEC-2** `executive-communication` moves to `meaningfy-core`. Because: devops needs only its decision card, and a skill shared by bundles that do not require each other belongs in core. So: move it in `bundles.yaml`, drop the devops requirement, mark the rename breaking.
- **DEC-3** One site, two labelled groups; devops is technical. Because: two sites or moved folders would break links for no gain. So: an `audience` value per bundle, read by the generator.
- **DEC-4** `docs/future-features.md` is deleted; open items live in `openspec/roadmap.yaml`. Because: the page is out of date and the roadmap already holds open work. So: move the open rows, point the lint and the spec at the roadmap.
- **DEC-5** Engineering standards become one page mapping each concern to its owning skill. Because: the pages restate the skills or recommend replaced tools. So: delete the others and repoint their links.
- **DEC-6** The glossary stays, under `docs/bundles/`. Because: bundle pages need its terms. So: move it and update the generated link.
- **DEC-7** The philosophy page is deleted (owner, 2026-12-23). Because: it dates too fast. So: delete it and its four links.
- **DEC-8** No new generator. Because: `tools/skill_inventory.py` already reads every source needed. So: extend it, and keep each new view under its drift test.

## Rabbit-holes

- Rewriting the engineering standards: point to the skill, and report a gap in a skill as feedback.
- Deriving C4 diagrams from code: the two diagrams are small and written by hand.
- Grouping use cases finer than audience and area.
- A new use-case level or format: the White files stay as they are.
- Claiming Windows support that no run has shown: write "untested".

## No-gos

- No Antora, no architecture record tables, no second site.
- No new generator and no new skill or agent.
- No new Windows scripts or Windows CI job.
- No other bundle moves or renames; sales keeps requiring consulting.
- No changes to skill content beyond links that the removals break.
- No rewrite of bundle pages, user guides or the development pages.

---

## What Changes

- **BREAKING** `bundles.yaml`: `executive-communication` moves to `meaningfy-core`; `meaningfy-devops` drops `requires`.
- `bundles.yaml`, `tools/skill_inventory.py`: audience value; user use-case view; per-bundle and per-workflow diagrams.
- `docs/architecture/` added; use-case view, catalogue architecture and catalogue map move there.
- Deleted: philosophy page, `docs/future-features.md`, engineering standards pages except one.
- `docs/glossary.md` moves under `docs/bundles/`; `docs/practice/README.md` and `docs/environment/setup.md` gain their text.
- `tools/repo_lint`, the documentation register, `openspec/roadmap.yaml`: follow the moves.

## Capabilities

### New Capabilities

none

### Modified Capabilities

- `user-documentation`: two audiences, practice page, operating systems, glossary place.
- `catalogue-architecture`: the two use-case views, the architecture section, where open features live.
- `catalogue-model`: the map's place and diagrams.

## Impact

- Installed users of `meaningfy-consulting:executive-communication` and of devops.
- `docs/`, `README.md`, `tools/`, `tests/`, one scaffold template in `project-setup`, generated bundle files.
