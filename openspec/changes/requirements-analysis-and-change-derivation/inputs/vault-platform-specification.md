# Vault platform specification

Dec 15, 2026 · @Eugeniu Costetchi

## Purpose, scope and principles

The vault platform makes an organisation's Markdown vault (or its Drive or SharePoint) a governed operational memory for people and AI agents: every note has a known kind and shape, every change is checked deterministically, and every agent recalls from an index that is rebuilt from the vault. It is built first for Meaningfy's own vault and then deployed for clients, as the [governed knowledge memory](https://claude.ai/artifact/WQ74545gebeVQjs1YRLQcJ) offer.

**In scope:** the note schema, the vault CLI and linter, the agent skills that call them, the ingestion flows (n8n), the knowledge index (Cognee), the rules register (NocoDB), the vault MCP server, deployment per tenant, and the move of the vault skills out of Skillery.

**Out of scope:** the bots that will use the vault (specified separately, each with its operating and memory ground), the content of Meaningfy's vault, and the client-facing user interface beyond Obsidian, Drive and SharePoint.

**Principles**

1. **The vault is the source of truth.** The index, the graph and every derived view are rebuilt from it; nothing is written into the index that has no note or source behind it.
2. **Machines check, agents judge.** Schema conformance, links, moves and deletes are code; agents decide content and propose changes.
3. **One schema, many outputs.** A single LinkML model generates the validator, the templates, the kinds documentation and the index ontology.
4. **Decisions in code, orchestration in flows.** n8n triggers and sequences; what to index and whether a note is valid is decided by the toolkit, which n8n calls.
5. **Opt-in to shared memory.** Only notes a person marks `memory: common` (and files a person places in `_shared/`) reach the company index.
6. **Short sessions, quiet tools.** Every command returns a verdict and exact failures; agents never read raw logs (Skillery handbook).

**Systems of record first (owner's hard rule, 2026-12-15).** The vault never manages what a running system holds: tasks, projects, work logs and OKRs stay in Jira; CRM, accounting, HR, campaigns and contracts in Odoo; rules in NocoDB. The vault holds prose and artefacts and links to those records; the linter flags vault lists that duplicate a system (task lists, trackers, registers).

## System context

People and agents work with the vault; the platform reads the organisation's storage and mail, uses a model provider for extraction, and ships its agent skills on Skillery core.

*Diagram: The platform sits between people, agents and the organisation's storage (System context (C4 level 1) · 2 actors, 4 external systems)*

The owner and the team write and approve; agents only recall, fetch rules and run CLI commands; storage and mail are read, never written by the platform except through the CLI.

## Three layers

Code, configuration and content live in three repositories, because they change at different speeds and for different owners (ADR-1).

*Diagram: One toolkit, a deployment per tenant, and each tenant's memory (Three layers · toolkit, tenant deployment, tenant memory)*

| Layer | Holds | Owner | Changes when |
| --- | --- | --- | --- |
| Toolkit (`vault-kit`) | Base schema, CLI, linter, MCP server, n8n templates, the plugin with the vault skills | Meaningfy product team | A release; tenants upgrade deliberately |
| Tenant deployment (`vault-deploy-<tenant>`) | Pinned toolkit version, schema extension, n8n flows, infrastructure, storage connector, rules seed, bot specifications | Meaningfy for each tenant, Meaningfy's own included | A tenant's configuration changes |
| Tenant memory (the vault or drive) | Notes and documents, a small pointer to its deployment | The tenant's people and bots | Every working day |

## Containers

Every decision sits in the vault CLI; n8n orchestrates, Cognee indexes, NocoDB holds the rules, and agents reach all of them through one MCP server.

*Diagram: Agents go through the MCP server; n8n asks the CLI what to index (Containers (C4 level 2) · one tenant deployment)*

| Container | Technology | Responsibility |
| --- | --- | --- |
| Vault CLI and linter | Python package from `vault-kit` | Schema checks, moves and deletes, promotion, tidy plans, the list of what to index |
| Vault MCP server | Python, from `vault-kit` | Agents' only door: scoped read and search, recall, rule lookup, CLI commands; quiet output |
| n8n flows | n8n, self-hosted | Triggers and sequencing: vault push webhook, daily mail, daily Drive files, re-index; Docling extraction step |
| Cognee index | Cognee with its graph, vector and relational stores, self-hosted | Incremental index of opted-in content with the generated ontology; recall with sources |
| Rules register | NocoDB, self-hosted | Rules with id, scope, owner, status, source; proposals from the rule learner |
| Langfuse | Langfuse, self-hosted | Traces, tokens and cost of flows, index runs and agent sessions |

## Use cases

| Id | Actor | Goal | Outcome |
| --- | --- | --- | --- |
| UC-1 | Owner | File a note of a given kind | A note created from its kind's template, valid against the schema |
| UC-2 | Agent | Write a note during a session | The note is valid or staged in `00 Inbox/proposed/`; never written outside the agent's project folder |
| UC-3 | Owner, agent | Move, rename or delete notes | Done through the CLI: inbound links reported or updated, deletes to `.trash/`, same-name collisions refused |
| UC-4 | Owner, agent | Promote a staged note | Moved into place only when its kind's properties and sections are present |
| UC-5 | Groomer bot | Find what is out of order | A linter report: invalid notes, broken links, orphans, duplicates, collisions |
| UC-6 | Owner | Tidy the vault from a plan | A written plan from the report; applied only after the owner's yes |
| UC-7 | n8n | Index what changed | Changed, opted-in notes and new files or mails indexed incrementally, with source and stable id |
| UC-8 | Agent | Recall what the organisation knows | An answer from the index with its source notes named, filtered by the agent's scope |
| UC-9 | Agent | Apply the organisation's rules | The rules for the activity fetched from the register; an unsatisfiable rule becomes a question |
| UC-10 | Owner | Approve a rule learnt from use | A proposed rule moves to approved in the register, with owner and scope |
| UC-11 | Maintainer | Change the schema | A new schema version, its migration of existing notes, and a regenerated validator, templates and ontology |
| UC-12 | Maintainer | Deploy for a new tenant | A tenant repository from the template, pinned to a toolkit version, with its storage connector configured |

## Functional requirements

### Schema (toolkit)

- **FR-1** The note kinds, their properties, required sections, folders and relations are defined in one LinkML model, versioned with semantic versions.
- **FR-2** From the model, a build generates: a JSON Schema per kind for frontmatter validation, one Obsidian template per kind, the kinds documentation, and an OWL or Cognee data model for the index.
- **FR-3** A tenant extends the base model (new kinds, extra properties) without editing it; the extension is validated against the base.
- **FR-4** A schema change ships with a migration that the CLI applies to existing notes, or a linter rule that lists the notes to fix by hand.

### Vault commands (toolkit, built from existing tools)

No custom vault CLI is built (ADR-12). The `vault` commands below are a thin wrapper, a task file in `vault-kit`, over existing tools: [hyalo](https://docs.rs/crate/hyalo-cli/0.14.0/source/README.md) for new, move, lint, link repair and search; [NotesMD CLI](https://github.com/Yakitrak/notesmd-cli) as the fallback for moves. Only promote, the index list and the custom rules are Meaningfy code, kept as small scripts.

- **FR-5** `vault new <kind> <title>` creates a note from its template in the folder its kind requires.
- **FR-6** `vault mv` and `vault rm` follow the move-and-delete procedure: list affected paths, report or update inbound wikilinks, refuse same-name collisions, delete to `.trash/`.
- **FR-7** `vault promote <note>` moves a staged note into place only when its kind's required properties and sections are present, and names the first missing one otherwise.
- **FR-8** `vault check [paths]` runs the linter; `vault plan` turns its report into a tidy plan; `vault apply <plan>` applies an approved plan.
- **FR-9** `vault index --since <ref>` lists the notes to index (changed, opted in, valid) with a stable id and source for each; it never calls the index itself.
- **FR-10** Every command prints a verdict line and exact failures, writes full output to a log, and returns a non-zero exit code on failure.
- **FR-11** The CLI refuses to set or remove `memory` and `private`; only a person changes them.

### Linter (toolkit)

The linter runs through [pre-commit](https://pre-commit.com) locally and as a required check on the protected main branch. It combines [remark-lint-frontmatter-schema](https://npmjs.com/package/remark-lint-frontmatter-schema) against the JSON Schema generated from the LinkML model, `hyalo lint` and `hyalo links`, [mdlint-obsidian](https://pypi.org/project/mdlint-obsidian/) for Obsidian syntax, optionally [mdschema](https://github.com/jackchuka/mdschema) for required sections, and one Meaningfy rules hook for checks no general tool knows: company notes never link to personal notes; no lists duplicating Jira or Odoo; Windows-safe names (no `: * ? " < > |`, paths under 260 characters, no names differing only by case).

- **FR-12** Checks frontmatter against the kind's schema, required sections, wikilinks that resolve, orphan notes, same-name collisions, likely duplicates (title and content similarity), table formatting, absolute paths, and binaries inside the vault.
- **FR-13** Each check cites its rule id, states its level (blocking or advisory) and has a passing and a failing fixture.
- **FR-14** Results are emitted as JSON for the groomer bot, the tidy plan and the anatomy view.

### Ingestion and index (deployment)

- **FR-15** n8n flows feed the index from four sources: vault pushes (GitHub webhook, calling `vault index`), daily mail, daily Drive files, and on-demand re-index.
- **FR-16** Binary files are extracted to Markdown sidecars (Docling) before indexing; the sidecar keeps a link to the original.
- **FR-17** Every indexed item carries a stable id, its source, its kind and its opt-in state; a re-run updates, never duplicates; the same document arriving by mail and by Drive is indexed once.
- **FR-18** Cognee indexes incrementally with the ontology generated by FR-2; a note removed or un-shared in the vault is removed from the index on the next run.
- **FR-19** Content from n8n that becomes operational knowledge (a decision, a task, a fact about a project) is written to `00 Inbox/proposed/` as a note, never only into the index.

### Agent access (deployment)

- **FR-20** A vault MCP server exposes read, search, recall, the CLI commands and rule lookup to agents; agents do not read the vault's folders directly.
- **FR-21** Recall is scoped: an agent sees only the projects and kinds its bot specification grants, and queries carry no note content.
- **FR-22** The NocoDB rules register holds each rule with id, text, scope, owner, status and source; agents fetch the rules for their activity; rule-learner proposals enter as `proposed` and become `approved` only by a person.

The MCP server is [markdown-vault-mcp](https://pypi.org/project/markdown-vault-mcp/1.22.0/) (MIT) in Git mode: read-only by default, writes committed to a branch and merged after review, never pushed straight to main. [Basic Memory](https://github.com/basicmachines-co/basic-memory) is the alternative; its AGPL licence must be cleared before it is used in a client deployment.

### Storage connectors (deployment)

- **FR-23** One connector interface for change detection and file access, with implementations for Git (commit diff), Google Drive (changes feed) and SharePoint (Microsoft Graph delta).

### Vault scopes and storage (deployment)

- **FR-24** Each person works with up to three vaults, each its own private repository: the company vault (`meaningfy-vault`, everyone at Meaningfy), a professional personal vault (`<name>-work-vault`, the person alone) and a life vault (`<name>-life-vault`, the person alone, never reached by work tools).
- **FR-25** A personal note may link to a company note; a company note never links to a personal one. The rules hook blocks such links.
- **FR-26** Knowledge moves from personal to company only by promotion: a merge request into the company repository, approved by a person.
- **FR-27** The company vault may appear inside a personal vault as a linked folder (`company/`, a symlink on Mac or Linux, a junction on Windows). That folder is in the personal repository's `.gitignore`, agents never write to the company vault through it, and the indexer reads each repository once, skipping `company/`.
- **FR-28** The deployment declares the tenant's vaults and who may read each; recall searches the company vault plus the asking person's own work vault.
- **FR-29** Git holds the Markdown; Google Drive or SharePoint holds attachments only. No Git repository lives inside a folder that Drive, Insync or OneDrive syncs. Repositories carry a `.gitattributes` with `* text=auto eol=lf`, and Windows clients enable `core.longpaths`.

## Non-functional requirements

| Id | Quality | Requirement |
| --- | --- | --- |
| NFR-1 | Determinism | The CLI and linter make no model call and no network call; the same vault gives the same result |
| NFR-2 | Speed | `vault check` on a changed set runs in seconds as a pre-commit hook; a full check of the vault runs within a nightly window |
| NFR-3 | Token economy | Agents get verdicts and exact failures only; recall answers return note ids and short excerpts, not whole notes; extraction for the index uses a low-cost model and runs only on changed, opted-in content |
| NFR-4 | Idempotence | Every n8n flow and index run can be repeated without duplicates (stable ids, upsert) |
| NFR-5 | Traceability | Every indexed fact and every recall answer names its source note or file; every vault change by a bot is a commit with the bot as author |
| NFR-6 | Privacy | `private: true` notes, `07 Perso/` and anything without `memory: common` never reach the shared index; mail indexing honours the same opt-in rules |
| NFR-7 | Data residency | All services self-hostable in the EU (Cognee, NocoDB, n8n, Langfuse, the MCP server); no tenant data leaves the tenant's deployment except to the chosen model provider |
| NFR-8 | Portability | Storage connectors behind one interface (FR-23); the same toolkit version runs on Git, Drive and SharePoint |
| NFR-9 | Upgradability | Tenants pin a toolkit version; upgrades come with release notes and schema migrations |
| NFR-10 | Recoverability | The index can be rebuilt from the vault and sources alone; the vault is recoverable from Git or the storage's version history |
| NFR-11 | Observability | n8n runs, index runs and agent sessions traced in Langfuse with tokens and cost per run |
| NFR-12 | Testability | The toolkit ships fixtures of good and broken vaults and scenario tests under `tests/scenarios/`, following Skillery's test-driven skill development |
| NFR-13 | Security | Least privilege per bot: write access only to its project folder; secrets in the deployment's secret store, never in a repository |

## Architectural decisions

| Id | Decision | Reason | Rejected |
| --- | --- | --- | --- |
| ADR-1 | Three layers in three repositories: toolkit, tenant deployment, tenant memory | Code, configuration and content change at different speeds and for different owners | One repository mixing notes and tooling |
| ADR-2 | The vault skills leave Skillery and ship from the toolkit repository as a plugin that requires Skillery core | Skills and the CLI they call change together; the toolkit becomes one sellable product; core still gives types, lint and scenarios | Skills in Skillery calling a toolkit released elsewhere |
| ADR-3 | LinkML as the single schema | Generates validator, templates, docs and ontology from one model; Meaningfy's own tool | Prose conventions; separate JSON Schema and ontology kept by hand |
| ADR-4 | Markdown in Git for Meaningfy's vault; binaries on Drive with text sidecars | History, bot authorship, rollback and a change feed; binaries do not bloat Git | Two-way Drive sync of the vault |
| ADR-5 | n8n owns all ingestion, Git included; the toolkit owns every decision | One place for retries, dedupe and monitoring; decisions stay testable code | Decision logic inside n8n flows; a second commit-diff indexer |
| ADR-6 | Cognee as a derived index, never written by agents | Two memories that can drift is the failure to avoid; agents recall, notes are written to the vault | Agents calling `remember` |
| ADR-7 | Rules in NocoDB, structured by Skillery's rule model | Structured, queryable, with owners and status; shared by people and agents | Rules only as Markdown notes; rules in prompts |
| ADR-8 | Agents reach the vault through one MCP server | One enforcement point for scope, quiet output and logging | Agents reading folders and calling services directly |
| ADR-9 | Storage connectors behind one interface | Same toolkit on Git, Drive and SharePoint; the client offer reuses Meaningfy's own stack | A fork per storage |
| ADR-10 | Obsidian plugins only as editing help | Plugins run only in the app and cannot guard bot writes | Metadata Menu or Linter as the enforcement layer; Dendron (maintenance mode) |
| ADR-11 | The company model is one modular LinkML model that lives in the Meaningfy tenant vault (meaningfy-vault) | It is Meaningfy's own vocabulary, and one home stops two copies drifting apart. It generates the vault frontmatter schema, templates and validator, the Cognee ontology, the wiki vocabulary and the model explorer, and it maps to Jira and Odoo by ID. Generalisations move to vault-kit later, only when a second tenant needs them | A copy in Skillery or vault-kit; the model in both places at once |
| ADR-12 | No custom vault CLI: compose existing tools (hyalo, remark-lint-frontmatter-schema, mdlint-obsidian, pre-commit with a protected branch, markdown-vault-mcp) plus one Meaningfy rules hook | The tools cover schema checks, link repair, moves with link updates, search and Git-aware agent access; only Meaningfy-specific rules need code. hyalo is young (v0.14), so it is piloted on one work vault first, with NotesMD CLI as fallback | Building and maintaining a vault CLI; the official Obsidian CLI (needs the app running) |
| ADR-13 | Privacy by repository: company, professional personal and life vaults are separate repositories, joined by promotion and by a linked folder | Git cannot hide part of a repository from someone who can read it; separate repositories make access control simple and auditable | A private folder or per-person branches inside the company repository; Git submodules |
| ADR-14 | Git, not Drive or SharePoint sync, is the store of record for vault Markdown; synced cloud storage holds attachments only | Sync tools can trigger bots but cannot gate, review, merge or roll back writes as a unit, and turn conflicts into duplicate files | Insync to Google Drive or OneDrive as the only store; an hourly snapshot commit of a synced folder |

## Repository structure and set-up

Names are proposals. The toolkit follows Meaningfy's project standard (`project-setup`: uv, cosmic-python layers with import-linter, TDD and BDD tests, `AGENTS.md`, OpenSpec, CI); the other two are configuration and content.

### 1. Toolkit: `vault-kit`

```text
vault-kit/
  schema/            base LinkML model, one file per kind group; generated/ (JSON Schema, templates, ontology, docs)
  src/vault_kit/
    domain/          note, kind, link, plan (no I/O)
    services/        new, move, delete, promote, check, plan, index-list
    adapters/        storage connectors (git, gdrive, sharepoint), Obsidian CLI, sidecar extraction
    entrypoints/     the vault task wrapper over hyalo and NotesMD CLI, the Meaningfy rules hook, markdown-vault-mcp configuration
  linter/rules/      one module per rule, each with its rule id and fixtures
  n8n/templates/     flow templates exported as JSON (vault push, mail, Drive files, re-index)
  plugin/            the Claude plugin: skills (vault-conventions card, vault-project, vault-resume, vault-capture, vault-promote, vault-tidy, vault-planning, vault-daily, vault-setup), agents, plugin.json requiring Skillery core
  tests/             unit, feature (Gherkin), fixtures/ (good and broken vaults), scenarios/
  openspec/          specs and changes
  AGENTS.md  pyproject.toml  CHANGELOG.md
```

### 2. Tenant deployment: `vault-deploy-<tenant>` (first: `vault-deploy-meaningfy`)

```text
vault-deploy-meaningfy/
  toolkit.lock       the pinned vault-kit version
  schema/            tenant extension of the base model
  rules/             seed rules and the NocoDB table definitions
  n8n/flows/         the tenant's flows, instantiated from the templates and exported
  infra/             docker compose or terraform for Cognee, NocoDB, n8n, Langfuse, the MCP server
  connectors.yaml    storage type and locations (Git remote, Drive folder ids, SharePoint sites)
  bots/              bot specifications using this deployment (operating ground, memory ground, scope)
  AGENTS.md  CHANGELOG.md
```

Secrets live in the deployment's secret store, never here.

### 3. Tenant memory: the vault itself

```text
meaningfy-vault/
  .vault/            deployment.yaml (points to vault-deploy-meaningfy and its version), local overrides
  00 Inbox/ ... 08 How to/   the layout from vault-conventions
  .githooks/pre-commit       runs vault check on staged notes
```

Binaries stay in `vault-files/` on Drive, outside the repository; sidecars live next to the notes that cite them.

For Meaningfy the memory repositories are `meaningfy-vault` (company), `eugen-work-vault` (professional personal) and `eugen-life-vault` (life); each colleague adds their own work and life vaults from the same template (FR-24).

### Set-up order for a tenant

1. Create the deployment repository from the template; pin the toolkit; add schema extensions.
2. Bring up the services from `infra/`; configure the storage connector.
3. Run `vault check` on the existing vault; the report is the grooming backlog.
4. Groom until blocking checks pass; then enable the pre-commit hook.
5. Import the n8n flows; run a first full index of opted-in content.
6. Install the plugin for agents; connect the MCP server; enable bots one at a time.

## Changes to Skillery, delivery order and open questions

### Changes to Skillery

- Remove the `vault-assistant` bundle (nine skills) from Skillery; it moves to `vault-kit/plugin/`, which declares Skillery core as a dependency.
- Bundles that touch the vault (sales, consulting, building's `epic-planning`, core's `rulebook` and `rule-learner`) declare `vault-kit` in `dependencies.yaml` instead of naming its skills directly.
- `vault-conventions` (13.2 KB today) becomes a short card; its rules move into the schema and the linter.
- The rulebook's storage gains the NocoDB register as a backend, owned by the rules work (Thomas).

### Delivery order

1. **Schema and linter.** Base LinkML model from today's kinds; `vault check`; first report on Meaningfy's vault. This alone gives the grooming backlog.
2. **CLI and plugin.** `new`, `mv`, `rm`, `promote`, `plan`, `apply`; skills rewritten as cards that call it; plugin released.
3. **Meaningfy deployment.** Vault in Git, pre-commit hook, `vault-deploy-meaningfy` with infra.
4. **Ingestion and index.** n8n flows calling `vault index`; Cognee with the generated ontology; MCP server with scoped recall.
5. **Rules register.** NocoDB tables from the rule model; agents fetch rules by activity.
6. **Drive and SharePoint connectors.** For the client offer.

Each item is a Skillery EPIC in the `vault-kit` repository, delivered under the stage-sessions rules.

### Open questions

- [ ] Repository names and the GitHub organisation for the toolkit.
- [ ] How Chuma's current Cognee and n8n work maps onto steps 4 and 6, and what is reused as is.
- [ ] Whether the rules register is part of `vault-kit` or its own product that `vault-kit` depends on (Thomas).
- [ ] Model provider and model for extraction, and whether it runs inside the tenant's deployment.
- [ ] Licence for `vault-kit`: open source like Skillery, or proprietary for the client offer.
