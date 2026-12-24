# Analysis of the owner feedback

Secondary input, 2026-12-23, against `develop` at `85849777` and the published site. Each item gives the
reader, what they need, the findings and the smallest answer. **(inferred)** marks a conclusion that no
file states. Line numbers are those of that commit.

How the site is built: MkDocs reads `docs/` with no `nav` (`mkdocs.yml`), and the spec requires that
(`openspec/specs/documentation-site/spec.md`). So every file directly under `docs/` is a top-level page.
On the live site the top level is Home, Future features, Glossary, Catalogue map, Use cases, Bundles,
Development, Environment and Practice. `use-cases/` lies outside `docs/`, so its files are not site pages.

## 1. Architecture as docs, and whether skillery follows its own skills

Reader: the maintainer of skillery, who has to change the architecture and keep its documents true.

What the skills prescribe:

| Skill | Prescribes |
|---|---|
| `living-specification` | what the owner reads is the truth; a file nobody reads is a pointer or is generated; cite, never restate (`SKILL.md:34-35`); a `fit:` line per requirement (`:94`) |
| `architecture` | drivers, use cases, contracts, C4 views, ADRs with a Confirmation, domain, verify (`SKILL.md:41-69`); records as rows of the `architecture/` tables (`:79`); one index page that summarises and points (`references/architecture-index-page.md:3-29`) |
| `conceptual-modelling` | model page and glossary generated from the model, never hand-drawn (`SKILL.md:89-92`) |
| `technical-writing` | inventory, write, verify, cold read, publish; architecture pages go through `architecture` (`SKILL.md:81-93`); AsciiDoc/Antora or Markdown |
| `project-setup` | Antora (`SKILL.md:91`, D10); templates for the record tables; a registry of artefacts with owner, check and source (`assets/templates/architecture/modules/architecture/examples/artefacts.csv`) |

What skillery does:

| Practice | In skillery |
|---|---|
| Use cases, one file each | yes, White level, `use-cases/UC-W1..W24` (24 files) |
| Generated views with drift tests | yes: `tools/skill_inventory.py`, `tools/bundle_gen`, `tools/artefact_overview.py`, `tools/roadmap` |
| Decisions | `DEC-` entries inside change proposals; no decision records or table |
| Drivers, C4 views, index page | none; no `architecture/` folder; `docs/development/catalogue-architecture.md` with one class diagram |
| Antora | no: MkDocs, and `documentation-standard.md:5` still calls Antora "a tracked follow-up" while the released restructure has the no-go "No Antora" (`openspec/changes/archive/2026-12-23-documentation-restructure/proposal.md`) |

Smallest answer (inferred):

- One architecture section on the site, `docs/architecture/`: an index page in the shape of
  `architecture-index-page.md` (summary, scope, drivers, context and container diagrams, pointers to
  decisions), the use cases, the catalogue architecture and the catalogue map.
- No new generator. `tools/skill_inventory.py` already renders from the single sources (skill, agent,
  bundle, facet, workflow and use-case files); it gets new views.
- Full dog food (record tables, `make check-records`, Antora) is a separate, larger step: owner question 1.
- Maintenance stays cheap when each page is either generated and drift-tested or a short page of
  pointers. The documentation register already forces each file into one of the two kinds
  (`openspec/specs/catalogue-model/spec.md`, *The documentation register*).

## 2. Practice page: agents, bots, workflows

Reader: a user of the plugins who wants to know what to start, and when.

- `docs/practice/README.md:14-30` lists workflows as text arrows and 18 agents with a `Type` column
  (`lead`, `delegated`, `scheduled`) that the page never explains. It has no how-to-use and no "bot".
- The types are defined in `docs/development/agent-template.md:32-46`, a developer page: a **lead** is the
  session the person talks to; a **delegated** agent is dispatched by another agent; a **scheduled** one
  runs on a trigger and may also be started by hand.
- A person starts a lead with `claude --agent <bundle>:<agent>` (`docs/bundles/meaningfy-building/README.md:138`,
  `docs/bundles/meaningfy-legal/README.md:65`).
- A **workflow** is the ordered phases of one activity, owned by a skill; an agent walks it and never owns
  it (`agent-template.md:48-67`).
- "Bot" appears in the Orca bot pages only (`docs/development/orca-bot*.md`). A bot is a host that starts
  agent sessions on a trigger with no person watching; the person steers it through `develop` and pull
  requests **(inferred from `orca-bot-guide.md`)**. It is for people who develop skillery.
- Easiest for a person: start a lead agent and talk to it; a bot needs the spine set up first **(inferred)**.
- The glossary defines Agent, Lead, Worker and Workflow, not Bot.
- The workflows are data: `skills/*/assets/workflows/*.workflow.json` carries title, skill, leads and
  phases, and the generator already reads them (`tools/skill_inventory.py`, `_workflows`). One small
  mermaid per workflow needs no new source and no new generator.

## 3. Why sales and devops depend on consulting

Reader: someone who installs devops and gets consulting with it.

- `bundles.yaml`: `meaningfy-sales` and `meaningfy-devops` both `requires: [meaningfy-consulting]`.
  Consulting holds `semantic-consulting-coach`, `decision-package`, `executive-communication`, no agent.
- **Devops uses one thing:** the decision card of `executive-communication`
  (`references/decision-request.md`): `skills/infrastructure-operations/SKILL.md:118-123`,
  `assets/consent-card.example.md:3`, `references/safe-change-protocol.md:17`;
  `skills/service-reliability/SKILL.md:99,103`. It uses neither of the other two skills, and no devops agent
  preloads a consulting skill.
- **Sales needs consulting:** `proposal-writing` delegates to all three, `estimation` to `decision-package`,
  and both sales agents preload consulting skills.
- Side effect today: `docs/bundles/meaningfy-devops/README.md` tells devops users to install consulting and
  its external strategy skills.
- Removing the dependency, smallest form: move `executive-communication` to `meaningfy-core`, drop the
  devops `requires`, run `make bundles` and `make skill-inventory`, correct `docs/environment/setup.md:64-65`.
  **Breaking:** the full name `meaningfy-consulting:executive-communication` becomes
  `meaningfy-core:executive-communication`; in this repo only `CHANGELOG.md` uses the old form. The rule
  "a bundle lists every bundle its skills depend on" (`openspec/specs/catalogue-governance/spec.md`) then holds.
- Alternative: move only the card into a core skill. Names stay, the card's ownership splits.

## 4. Two audiences

Reader: an engineer, or a person in operations, sales or management, landing on the home page.

| Audience | Bundles **(inferred)** |
|---|---|
| Technical | `meaningfy-architecture`, `meaningfy-building`, `meaningfy-devops`, `meaningfy-navigator` |
| Business and operations | `meaningfy-consulting`, `meaningfy-sales`, `meaningfy-legal`, `vault-assistant` |
| Everyone | `meaningfy-core` |

- The home page has one flat generated role list; `docs/practice/` is already split by activity; the
  Development pages sit beside user pages in the top level.
- Smallest split: an `audience` value per bundle in `bundles.yaml`, two headed groups in the generated
  role list, bundle chooser and use-case view. Folders stay, so no link moves and the "no hand-written
  navigation" requirement holds.

## 5. Use cases page

Reader: a user asking "what can I ask for?"; a second reader is the maintainer asking "what is missing?".

- Source: one file per use case with `trigger`, `success_guarantee`, `primary_actor`, `served_by`, `status`.
- `docs/use-cases.md` (131 lines) is rendered by `tools/skill_inventory.py`, `render_use_cases`: gap counts,
  then tables of actor, status, served-by, change and confidence (one cell lists 37 names), then open
  owner questions. It never shows the trigger or the success guarantee.
- So it is the maintainer's gap map, shown to users **(inferred)**. The specs require it
  (`openspec/specs/catalogue-architecture/spec.md:33-43`, `:68-78`).
- In an architecture section: one view for the user, grouped by audience and area (when to use it, what you
  get, which command starts it), and the gap map moved to the development pages. Both from the same files.

## 6. Two operating systems

Reader: a colleague on Windows deciding what will work.

- 5.0.0 made the **delivery-lead scripts** run on native Windows (`CHANGELOG.md:118`). It added no `.cmd`,
  `.bat` or `.ps1` file.
- Windows-specific command text is in two scheduler references: `skills/rule-steward/references/schedule.md:63-80`
  (says the Windows form of the read rule is not tested) and
  `skills/vault-setup/references/scheduler.md:35-49` (older than 5.x); `skills/rulebook/SKILL.md:81` says
  `python` instead of `python3`.
- No page states the supported operating systems. `docs/environment/setup.md:160` has one PowerShell note,
  repeated on bundle pages. Project pages use `make` and `python3` with no Windows note.
- No GitHub workflow runs on Windows (`.github/workflows/`), so Windows support is not checked
  automatically.
- Smallest answer: one "Operating systems" table in `setup.md`: what runs on both, what differs, what is
  untested. No second set of pages.

## 7. Future features

- Purpose: the backlog of what the catalogue does not yet serve. Hand-written table of 19 lines
  (`docs/future-features.md:8-26`).
- **Not current:** it still lists finished work ("DevOps agents", "Legal documents" as partly done,
  "Evaluation"), and `openspec/changes/` holds no open change, so none of the `add-*` names exists as one.
- Why it exists: the lint requires each `partial` or `missing` use case's `change` to be listed there
  (`tools/repo_lint/lint.py:482-486`; spec `catalogue-architecture/spec.md:95-105`). Also linked from
  `README.md:225`, the use-case template and four `meaningfy-voice` channel files.
- `openspec/roadmap.yaml` already holds open work and has an `issues:` list for work with no change folder.
- Smallest answer: delete the page, keep the backlog in `roadmap.yaml`, point the lint and spec there.

## 8. Catalogue map

Reader: a maintainer asking which skill owns what, and what a bundle pulls in. Users are sent there once,
for requirements (`docs/environment/setup.md:66`).

- `docs/skill-inventory.md`: 1215 lines, about 100 KB of Markdown, generated (`render`, `render_map`).
- Three diagrams: `## Map` with 138 edges, a 3-edge requirements one, `## Relations` with 382 edges. Both
  large ones draw every bundle at once; the Map also mixes containment, classification and agent loads.
  The generator's own comment notes that about 90 edges was already unreadable.
- Through the architecture-as-docs lens this is a component view, so it belongs in the architecture section,
  one diagram per question **(inferred)**: bundle requirements (exists), and per bundle its agents, skills
  and loads. Classification is already in the facet tables; delegation is in the per-bundle tables.
- "Type work list" is a maintainer to-do list, not a reference.

## 9. "The Art of Coding with an LLM Agent"

`docs/practice/philosophy/art-of-coding-with-an-llm.md` (48 lines). Linked from `README.md:216`, the register
(`docs/development/README.md:289`), `engineering-standards/coding-prompt.md:28-29` and
`skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl:101`. Removal: delete the page and edit those
four; the template edit needs `make bundles`.

## 10. Engineering standards

Reader: an engineer, or a person pasting the standard into an agent.

| Page | Against the skills today | Verdict |
|---|---|---|
| `coding-prompt.md` (524 lines) | restates `cosmic-python`; recommends `tox`, `pylint` (`:345,387-388`) against `project-setup` D4 and D12; SonarQube, Codecov, Jira (`:391-392`, `:462`) | outdated and duplicated |
| `testing-standard.md` | points to `project-setup`, `cosmic-python`, `bdd-gherkin`, `test-strategy`; still names `tox` (`:44`) | duplicated, partly outdated |
| `architectural-guardrails.md` | CodeQL in CI (`:39`); `project-setup` does not scaffold CodeQL; the skills use import-linter and Semgrep | outdated **(inferred)** |
| `documentation-standard.md` | Antora follow-up contradicts the MkDocs site; `project-setup` D10 carries Antora for projects | outdated for this repo |
| `project-structure.md` | restates `cosmic-python`, `project-setup` | duplicated |
| `git-and-collaboration.md` | a pointer to `meaningfy-git-workflow` | redundant |
| `worked-examples.md` | code examples; linked from the testing standard | no skill equivalent checked |
| `references/strategic-blueprint-checklist.md` | says "superseded" | dead |
| `references/stream-coding-notes.md` | notes on an external method | not a standard |

- Missing topics (assurance tiers, design by contract, architecture records, security, release) each have a
  skill or check, so pointing covers them without new pages **(inferred)**.
- External rule-book skills (`dependencies.yaml`, `agent-rules-books`) cover refactoring, legacy code,
  design, architecture, DDD, data and production reliability.
- `docs/environment/global-prompt.md:30` calls `coding-prompt.md` the "Full constitution"; it must be
  repointed. Also `README.md:227`, `build-lifecycle.md:242`, `AGENTS.md.tmpl:101`.
- Smallest answer: one page, "Engineering standards", a table of concern to owning skill; delete the rest.

## 11. Glossary

Reader: someone new who meets a term.

- 43 terms (`docs/glossary.md`), mixing sales, vault and development words. Linked from `README.md:9`,
  `docs/index.md:5` and every bundle page; the spec requires the README and bundle links
  (`openspec/specs/user-documentation/spec.md`, *Terms have one glossary*); added after a cold read
  (`CHANGELOG.md:39`).
- It is prominent only because it sits directly under `docs/` with no `nav`.
- Smallest answer: keep it, move it under `docs/bundles/`, update the generated link and the spec.
