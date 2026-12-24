# Glossary

Terms the pages use before they explain them. Each links to the skill or page that defines it; when the two differ, that source wins.

| Term | Meaning | Defined in |
|---|---|---|
| **ADLC** | The architecture and system design loop, run once per project. | [build lifecycle](practice/ai-coding/build-lifecycle.md) |
| **ADR** | An architecture decision record. | [architecture records](bundles/meaningfy-building/architecture-records.md) |
| **Agent** | An LLM given specific instructions plus access to data and tools, operating under guardrails. Meaningfy agents are thin wrappers: role, model tier, scoped tools and a skill list. | [build lifecycle](practice/ai-coding/build-lifecycle.md#6-agents-and-model-tiering) |
| **Appetite** | The EPIC's size (`TINY`, `SMALL`, `MEDIUM`, `LARGE` and above), which sets how much review and checking a stage gets. | [`epic-planning`](../skills/epic-planning/SKILL.md) |
| **Binding** | A root agentic file (`AGENTS.md`, `CLAUDE.md`) or its template, which mandates and routes to skills and never carries the standard. | [governance](development/governance.md) |
| **Brownfield** | The mode for an existing repository: `project-setup` uses it to gap-check and modernise it. | [setup](environment/setup.md) |
| **Bundle** | What you install, organised by the role you wear; every skill and every agent is in exactly one. | [README](../README.md#whats-inside) |
| **Company memory** | The company's memory outside your vault: from a vault it takes only what a person opted in. | [`vault-conventions`](../skills/vault-conventions/SKILL.md#the-company-memory) |
| **Decision card** | The form of a decision the reader takes later and alone: question, deadline, recommendation, options with consequences, graded facts, what "yes" writes. | [`executive-communication`](../skills/executive-communication/SKILL.md) |
| **Decision Package** | The deliverable of a paid stage whose package names it: what to do next, why, what success looks like and what comes later. | [`decision-package`](../skills/decision-package/SKILL.md) |
| **Dossier** | The record of a deal in the Odoo opportunity's description, from which briefs, meeting plans and emails are drawn. | [`sales-qualification`](../skills/sales-qualification/SKILL.md) |
| **Driver** | A requirement that shapes the structure of the system. | [drivers](../skills/architecture/references/business-requirements-to-architecture.md) |
| **EPIC** | The OpenSpec `proposal.md` of a change, a Shape-Up bet: appetite, why, solution, decisions, rabbit-holes and no-gos. | [spine](development/spine.md) |
| **`evidence/`** | The folder of a change, archived with it, that holds what validation leaves, the clarity-gate run log (`clarity-gate.md`) and the decisions log (`decisions-log.md`). | [verification and validation](../skills/epic-delivery/references/verification-validation.md), [`epic-planning`](../skills/epic-planning/SKILL.md) |
| **Five Ps** | The verdict derived from MEDDPICC: is this deal worth pursuing now? | [five Ps](../skills/sales-qualification/references/five-ps.md) |
| **Forked schema** | The thin Meaningfy fork of the OpenSpec schema that the spine is built with. | [spine](development/spine.md) |
| **Gated PLAN** | An EPIC's `design.md` and `tasks.md` once they pass the clarity gate at 9/10 or more. | [`epic-planning`](../skills/epic-planning/SKILL.md) |
| **Gherkin** | The language of the `.feature` scenarios: the executable form of the use cases, in business words. | [`bdd-gherkin`](../skills/bdd-gherkin/SKILL.md) |
| **Golden thread** | The chain that answers "why does this code exist?": each artefact cites its parent. | [golden thread](../skills/epic-planning/references/golden-thread.md) |
| **HALT** | A line the guardrail auditor writes in a run note; while one from the last 14 days is not cleared with `Owner: resume`, a run writes nothing and only reports. | [write rules](../skills/sales-pipeline-custody/references/write-rules.md) |
| **Hat** | The role you wear; bundles are organised by it. | [README](../README.md#who-its-for) |
| **Hook** | What a rule that must hold every time is written as, instead of skill prose. | [development method](development/README.md) |
| **Lead** | The one agent that talks to you: it runs the work, briefs other agents, checks what they bring back and commits. | [working with agents](practice/ai-coding/working-with-agents.md) |
| **Lens** | One of the review's three viewpoints: correctness, design or security. | [`meaningfy-code-review`](../skills/meaningfy-code-review/SKILL.md) |
| **Marketplace** | What you add to Claude Code once, from the `releases` branch, and then install bundles from. | [setup](environment/setup.md#step-2--add-the-skillery-marketplace) |
| **MDLC-lite** | The conceptual and data modelling loop, run once per project. | [build lifecycle](practice/ai-coding/build-lifecycle.md) |
| **MEDDPICC** | The one bank of questions Meaningfy asks prospects, and the qualification spine for every deal with an end client. | [MEDDPICC](../skills/sales-qualification/references/meddpicc.md) |
| **Mod** | A Claude Code hooks module that watches session events, runs commands a person could type, or denies a command; it carries no method. | [mods](development/mods.md) |
| **Odoo** | The ERP system that holds the sales pipeline. | [MCP setup](environment/mcp-setup.md), [`sales-operations`](../skills/sales-operations/SKILL.md) |
| **OpenSpec** | The artifact-lifecycle engine the spine is built on; it provides the `/openspec-*` skills. | [OpenSpec setup](environment/openspec-setup-guide.md) |
| **Package document** | The document that holds a package's own stages, durations and prices. | [reading a package document](../skills/semantic-consulting-coach/references/commercial-offerings.md) |
| **Presale** | The only free stage, which produces no deliverable. | [engagement lifecycle](../skills/semantic-consulting-coach/references/engagement-lifecycle.md) |
| **Rot** | A deal rots when its rot clock, the days since its last stage change, exceeds the stage's days to rot. | [`sales-pipeline-custody`](../skills/sales-pipeline-custody/SKILL.md), [goal loop](../skills/sales-operations/references/goal-loop.md) |
| **Run note** | The note a sales run writes or continues in the vault; it opens with the decisions it needs from you. | [`sales-operations`](../skills/sales-operations/SKILL.md), [answering the agent](bundles/meaningfy-sales/sales-agent.md#answering-the-agent) |
| **Seeds** | The inputs to an EPIC, not its spec: any brief, note, codebase analysis or ticket. | [the OpenSpec runbook](practice/ai-coding/openspec-runbook.md) |
| **Skill** | Reusable knowledge or method, loaded on demand. | [governance](development/governance.md) |
| **SoW** | Statement of Work: the contractual companion of a proposal, which pins scope, deliverables, price and exclusions. | [`proposal-writing`](../skills/proposal-writing/SKILL.md) |
| **Spine** | The durable, traceable specification backbone, built on OpenSpec. | [spine](development/spine.md) |
| **Stage** | A group of tasks that ends in one pull request. | [`epic-delivery`](../skills/epic-delivery/SKILL.md) |
| **Vault** | A personal Obsidian vault. | [`vault-conventions`](../skills/vault-conventions/SKILL.md) |
| **White / Blue use case** | White is the black-box contract of a use case; Blue is how that value is fulfilled through internal responsibilities. | [use cases](../skills/architecture/references/use-cases-cockburn.md) |
| **Worker** | An agent of this catalogue with a persona name. | [agent template](development/agent-template.md#workers) |
| **Workflow** | The phases of an activity as data: one file per activity, kept in the skill that owns it. | [workflow files](development/workflows.md#workflow-files) |
