# Skillery documentation: what is, findings, proposal

Basis: `origin/develop` at `9798c7ee`. Findings are observed in the files; inferences are marked. No repo file, commit, branch or PR was made.

## Part 1. What is

There is no docs site or navigation config (the only `antora.yml` is a scaffold template under `skills/project-setup/`). `README.md` is the only front door.

| Surface | Audience | Purpose | Made |
|---|---|---|---|
| `README.md` (254 lines) | both | catalogue, bundle table, install, "I want to…", build loop, repo layout | hand |
| `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `.github/ISSUE_TEMPLATE/` | developer / agents | entry to contributing, operating rules | hand |
| `CHANGELOG.md` (1997 lines) | both | changes, required actions | hand |
| `docs/environment/` (21 pages) | mostly user; some developer | install, per-bundle setup, MCP, tokens, Langfuse, Orca bot, navigator | hand, with generated dependency tables |
| `docs/development/` | developer; some user | method, authoring, governance, release, spine, upgrade | hand; `agent-roles.md`, `architecture-artefacts.md`, `roadmap.html` generated |
| `docs/practice/` | user | runbooks, DoDs, playbooks, services, standards, essays; also usage reports | hand |
| `docs/skill-inventory.md`, `docs/use-cases.md` | user and developer | per-skill map; use-case coverage | generated (`make skill-inventory`) |
| `use-cases/` (24), `docs/future-features.md` | owner, developer | what is served and planned | hand |
| `docs/rules/` (18 notes), `docs/navigator/` | agents | repo rules, workflow overrides | script / hand |
| `skills/*/SKILL.md` (65), `references/`, `agents/*.md` (18) | agents, then users | the method itself; no skill has a README | hand |
| `bundles.yaml`, `.claude-plugin/marketplace.json`, `bundles/` | installer | bundle descriptions, plugin roots | yaml by hand, the rest generated |
| `quality/README.md`, `tools/roadmap/README.md`, `tests/**/README.md`, `THIRD_PARTY_NOTICES.md` | developer | local notes | hand |

### Coverage per bundle (1 = what for, 2 = install, 3 = how to apply)

| Bundle (skills/agents) | 1 | 2 | 3 | Where 3 lives today |
|---|---|---|---|---|
| core (17/2) | one line | yes | partial: rules and voice are good, the rest has none | `environment/rules.md`, `communication.md` |
| consulting (3/0) | one line | yes | partial | `practice/ai-consulting/`, `ai-sales/sales-runbook.md` |
| sales (7/2) | partial | prerequisites good | good for the sales agent, thin for proposals and estimates | `environment/sales-agent.md`, `practice/ai-sales/` |
| architecture (6/2) | one line | yes | weak: no bundle guide, no way of working | README rows; `development/architecture-records.md` |
| building (18/8) | yes | yes | rich but scattered over three folders | README loop, `practice/ai-coding/`, `development/{workflows,spine,upgrading-to-5}.md` |
| devops (4/3) | yes | missing from the install table | good for agents | `environment/devops-agents.md` |
| legal (1/1) | one line | missing from the install table | **none**: no page | a README row only |
| vault-assistant (9/0) | yes | yes | good, closest to the target | `environment/vault-assistant.md` |
| navigator (mod only) | yes | missing from the install table | good but long (491 lines), mixed | `environment/navigator.md`, `workflow-engine.md` |

**Develop-this-repository section:** the method is strong (`docs/development/README.md`, `creating-skills.md`, `agent-template.md`, `releasing.md`, `mods.md`, `quality.md`, `hooks.md`). Missing: a first-steps path. `make install`, the environment setup, is not mentioned in `CONTRIBUTING.md`; contributor facts are split between `AGENTS.md`, `CONTRIBUTING.md`, `README.md` and `development/`. I found no page on developing `tools/` (not every developer page was read).

### Upgrade documentation
- **Lives in** `docs/development/upgrading-to-5.md` (293 lines, project upgrade from 2.x to 4.x), the CHANGELOG 5.0.0 "Action required" notes, the `README.md` "Uninstall & conflicts" row for ≤ 2.11, and `setup-claude.md` (no update step).
- **Unmerged: nothing.** `gh pr list` shows no open PR; `docs/upgrade-gaps` (PR #914, merged) and `docs/upgrade-to-5` are contained in develop; the workspace on `docs/upgrade-gaps` is clean. Other unmerged branches (`feature/product-discovery`, two backup/rescue branches) carry no upgrade docs.
- **Still open (PR #914 body):** `make build-docs` and the upgrade steps were never run. That work may edit the guide, so move it without content changes, after or in agreement with that run.

## Part 2. Findings

### Stale or contradictory
1. `environment/setup-claude.md` Step 9 expects core 6/0, building 9/3, sales 2/1, architecture 4/2; actual 17/2, 18/8, 7/2, 6/2. A correct install looks broken.
2. Same file, Step 3 table omits devops, legal and navigator.
3. Same file says `develop` "has no bundles" (Step 2) and that every branch carries `bundles/` (Step 9). The second is true.
4. `environment/setup.md`: "Other bundles need only core"; `bundles.yaml` makes sales and devops require consulting.
5. `setup.md` says `team-lead` runs GitNexus at stage start and before commit; `AGENTS.md` and `skills/epic-delivery/references/stage-loop.md` say it does not.
6. Scenario sign-off: `practice/ai-coding/playbooks/developer.md`, `working-with-agents.md`, `dod-quality-gates.md` require it; `development/README.md` §3, `build-lifecycle.md` and `epic-planning` say there is none (R-0033).
7. `README.md`: "7 role bundles and 1 workflow bundle" (there are 9 bundles); core row omits `skill-orchestration`; agent paragraph omits `adversarial-reader`, `verifier`, `plan-attacker`, `gate-runner`; "Who it's for" names only builders, architects, consultants.
8. `bundles.yaml` descriptions (shown in the marketplace) are behind: sales says only proposals and estimates; building omits delivery, discovery, testing; core omits TDD and debugging.
9. Four broken anchors: `development/README.md` → `AGENTS.md` (two), `setup.md` → `AGENTS.md`, `openspec-setup-guide.md` → `epic-change-memory-mapping.md`. No broken file links.

### Gaps
10. No page per bundle; nothing answers "what can I do with legal / architecture / consulting and how".
11. No uninstall command, although the README heading says "Uninstall & conflicts". No general "update my installed bundles" page (`/plugin update` is only mentioned in passing in `setup.md`).
12. No first-use step after install, except for sales, devops and vault.
13. Ten skills lack the Quick Start that `development/README.md` §5 requires: `assurance-profile`, `meaningfy-code-review`, `meaningfy-voice`, `spec-stewardship`, `stage-check`, `vault-capture`, `vault-project`, `vault-promote`, `vault-resume`, `vault-tidy`.

### Duplicates
14. The bundle list is hand-written in `README.md`, `setup.md` §1, `setup-claude.md` Step 3, `bundles.yaml` (and `catalogue-architecture.md` "Target structure" in part). Items 2, 4, 7 and 8 are the resulting drift.
15. Install is told in `README.md`, `setup.md` and `setup-claude.md`, which point at each other.
16. The agent roster appears in `catalogue-architecture.md`, `README.md` and generated `skill-inventory.md`.
17. "Spine is a capability, not a bundle" is in `README.md`, `setup.md` and `development/meaningfy-spine.md`.

### Misplaced
18. User pages under `development/`: `upgrading-to-5.md`, `meaningfy-spine.md`, `architecture-records.md`, `conformance-and-drift.md`, the usage half of `workflows.md`.
19. Developer pages under `environment/`: `external-dependencies.md` (says "skillery contributors"), `orca-bot.md`, `orca-bot-guide.md`, `orca-bot-new-project.md` (inference: running a delivery bot is maintainer work), `workflow-engine.md`. `setup.md` also carries contributor method tables.
20. `README.md` lists `engineering-standards/` under "Develop" the catalogue; `practice/ai-coding/usage-reports/` (internal telemetry, a machine name) sits among user practice.

### Unlinked (no Markdown link in)
21. `upgrading-to-5.md` has none outside the CHANGELOG; also `use-case-template.md`, `context-commands.md`, `token-setup.md`.
22. Four of five `ai-coding` playbooks, both sales and consulting playbooks, `semantic-layer-services.md`, `usage-reports/README.md`.
23. `engineering-standards/` and `philosophy/` pages are mostly reachable only through a folder link.

### Where a new reader gets lost
- **Install:** README → `setup.md` → `setup-claude.md` → back to `setup.md` for versions. Every user, legal and sales included, is told to install Node, OpenSpec, ponytail and stream-coding, then to confirm `AGENTS.md` "in the repo you're working in" (Step 5).
- **First use:** the README table mixes all roles in one list; nothing says "you installed X, now type this".
- **Daily use:** how to work is in `practice/` (by domain `ai-*`), setup in `environment/`, mechanics in `development/`; none of these is organised by bundle.

## Part 3. Proposal

One new folder, `docs/bundles/`; developer pages move out of the user folders and user pages out of `development/`; everything else stays.

```
README.md                      all users: what it is, bundle table (generated), 3-line install, three doors
docs/
  environment/                 USER: machine setup only
    setup.md                   the one install page: install, verify, update, uninstall, conflicts
    mcp-setup.md, token-setup.md, context-commands.md, langfuse-setup.md, global-prompt.md, openspec-setup-guide.md, opencode-retired.md
  bundles/                     USER: one folder per bundle
    README.md                  chooser and requirements (generated)
    <bundle>/README.md         the same skeleton, nine times
    meaningfy-core/            + rules.md, communication.md
    meaningfy-sales/           + sales-agent.md
    meaningfy-building/        + upgrading-to-5.md, architecture-records.md, conformance-and-drift.md
    meaningfy-devops/          + devops-agents.md
    vault-assistant/           + vault-assistant.md
    meaningfy-navigator/       + navigator.md
  practice/                    USER: the cross-bundle home
    README.md                  new: how bundles chain (architecture → building; consulting → sales → legal), all workflows and agents (generated)
    roles-and-raci.md, ai-coding/, ai-consulting/, ai-sales/, engineering-standards/, philosophy/
  development/                 DEVELOPER: one section
    README.md, creating-skills.md, …, releasing.md, orca-bot*.md, workflow-engine.md, external-dependencies.md, usage-reports/
  skill-inventory.md, use-cases.md, future-features.md, rules/, navigator/   unchanged
CONTRIBUTING.md                DEVELOPER: first steps (make install, lint, validate, bundles, release), then the method
```

**Bundle page skeleton:** What it is for · What you can do · Install (command, requirements, externals, prerequisites) · First use · Skills (and which are typed commands) · Agents · Workflows · Way of working · Limits and troubleshooting.

**Generate** (extend `tools/skill_inventory.py`, between `GENERATED` markers, drift-tested): description and install command and `requires` (`bundles.yaml`); skills and typed-only flags (SKILL.md frontmatter); agents (`agents/*.md`); workflows, phases and lead (`skills/*/assets/workflows/*.json`); use cases served (`use-cases/`, `facets.yaml`); external dependencies (`dependencies.yaml`); README and chooser tables; verify counts.
**By hand:** what it is for beyond one line, prerequisites, first use, way of working, limits. Way of working narrates and links to skills; it restates no rule.

### Disposition of existing pages
| Page | Action |
|---|---|
| `README.md` | keep, shrink: tables generated; build loop → building page; "Uninstall & conflicts" → `setup.md` |
| `CONTRIBUTING.md` | keep, add first steps |
| `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, licence files | keep |
| `environment/setup.md` | keep **at this path** (`rulebook` links it by GitHub URL); move contributor tables to `development/`; drop §6 history |
| `environment/setup-claude.md` | merge into `setup.md`; delete (change `DEPENDENCY_DOCS` in the generator) |
| `environment/{rules,communication,sales-agent,devops-agents,vault-assistant,navigator}.md` | move to the bundle folder |
| `environment/{mcp-setup,token-setup,context-commands,langfuse-setup,global-prompt,openspec-setup-guide,opencode-retired}.md` | keep |
| `environment/{external-dependencies,orca-bot,orca-bot-guide,orca-bot-new-project,workflow-engine,langfuse-deployment-spec}.md` | move to `development/` |
| `development/{upgrading-to-5,architecture-records,conformance-and-drift}.md` | move to `bundles/meaningfy-building/` |
| `development/meaningfy-spine.md` | merge into the building page; delete |
| `development/workflows.md` | keep for developers; its pattern and workflow tables are generated on the user pages |
| `development/catalogue-architecture.md` | keep; replace the roster with a link to the generated one |
| other `development/` pages | keep |
| `practice/**` | keep; link playbooks and runbooks from bundle pages; fix sign-off text |
| `practice/ai-sales/semantic-layer-services.md` | merge into `services/index.md` |
| `practice/ai-coding/usage-reports/` | move to `development/` |
| generated files, `use-cases/`, `future-features.md`, READMEs beside code | keep |

**Left alone:** SKILL.md bodies, agent files, `bundles/` layout, `openspec/`, `docs/rules/`, `tests/`, the content of runbooks and standards. No Antora now.

Constraint on every move: `doc_register_complete` needs a row in `development/README.md` §8, and several tests and scripts name `docs/` paths.

### Steps, one PR each
1. **Fix what is false**, no moves: findings 1 to 9 (except counts that step 3 removes, if 3 follows at once).
2. **Bundle pages:** generator, nine skeleton pages with generated blocks and purpose, register row, a check that every bundle has a page; README and chooser tables generated.
3. **One install page:** merge `setup-claude.md` into `setup.md`; per-bundle prerequisites to bundle pages; add update and uninstall.
4. **Move user guides and write the way of working:** the moves into `bundles/`, `practice/README.md`, legal and architecture first. Move the upgrade guide as a pure rename once its steps have been run. Split by bundle if the diff is too large.
5. **One developer section:** moves into `development/`, first steps in `CONTRIBUTING.md`. The ten Quick Starts are separate skill work, not part of this.

### Open questions for the owner
1. A published site now? **Recommend no:** plain Markdown first; `add-docs-site` stays a later change.
2. Are readers outside Meaningfy in scope? **Recommend colleagues first**, externals as best effort.
3. Are Node, OpenSpec, ponytail and stream-coding mandatory for every bundle? **Recommend no:** list them under the bundles that need them (building, probably architecture).
4. Is a bundle page per bundle right for navigator (no skills)? **Recommend yes**, same skeleton, empty sections omitted by the generator.
5. Should usage reports stay in the repo? **Recommend moving to `development/`**, or out if they are personal data.
6. Delete `engineering-standards/references/` (notes that seem superseded; inference from headers only)? **Recommend deciding after a read**, not in this restructuring.

## Not read
Most SKILL.md bodies and `references/` (checked only for Quick Start headings and links); agent bodies; `openspec/` (including changes); CHANGELOG beyond headings and matches; `navigator`, `rules`, `communication`, `workflow-engine`, `mcp-setup`, `token-setup`, `langfuse-*`, `orca-bot*`; most other `development/` and `practice/` pages; the use-case files; `tools/`, `quality/`, `tests/`. External URLs were not checked and no `make` target was run; the link check skipped `bundles/`, `tests/` and `openspec/changes/`.
