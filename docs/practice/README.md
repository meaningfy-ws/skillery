# Working across bundles

Each [bundle](../bundles/README.md) has its own page with its way of working. This page says how they chain, and lists every workflow and agent in one place.

## How the bundles chain

**Architecture to building.** [`meaningfy-architecture`](../bundles/meaningfy-architecture/README.md) agrees the drivers, use cases, diagrams, decisions and domain model; [`meaningfy-building`](../bundles/meaningfy-building/README.md) shapes them into EPICs and delivers the code.

**Consulting to sales to legal.** [`meaningfy-consulting`](../bundles/meaningfy-consulting/README.md) coaches which paid path fits; [`meaningfy-sales`](../bundles/meaningfy-sales/README.md) qualifies the deal and writes the offer; [`meaningfy-legal`](../bundles/meaningfy-legal/README.md) drafts and aligns the contract that follows an accepted offer. Inside the paid stage, consulting produces the decision package where the package document names one, and its execution brief leads into a build contract.

[`meaningfy-core`](../bundles/meaningfy-core/README.md) sits under all of them. Who is accountable for each activity is in [roles and RACI](roles-and-raci.md).

<!-- GENERATED:bundle:catalogue -->
## Workflows

| Workflow | Bundle | Skill | Lead | Phases |
|---|---|---|---|---|
| Documentation | [`meaningfy-core`](../bundles/meaningfy-core/README.md) | [`technical-writing`](../../skills/technical-writing/SKILL.md) | `technical-writer` | inventory → write → verify → cold-read → publish |
| Sales (simple) | [`meaningfy-sales`](../bundles/meaningfy-sales/README.md) | [`sales-operations`](../../skills/sales-operations/SKILL.md) | `sales-agent` | research → meet → offer → pipeline |
| Architecture | [`meaningfy-architecture`](../bundles/meaningfy-architecture/README.md) | [`architecture`](../../skills/architecture/SKILL.md) | `system-architect` | drivers → use-cases → c4 → decide → domain |
| Conceptual modelling | [`meaningfy-architecture`](../bundles/meaningfy-architecture/README.md) | [`conceptual-modelling`](../../skills/conceptual-modelling/SKILL.md) | `conceptual-modeller` | elicit → model → generate → validate |
| EPIC shaping | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | [`epic-planning`](../../skills/epic-planning/SKILL.md) | `epic-planner` | explore → variants → decide → propose → design → revise |
| EPIC delivery | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | [`epic-delivery`](../../skills/epic-delivery/SKILL.md) | `team-lead` | ready → apply → accept → archive |
| Release | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | [`meaningfy-release`](../../skills/meaningfy-release/SKILL.md) | `release-manager` | branch → bump → validate → merge → publish → back-merge |
| DevOps | [`meaningfy-devops`](../bundles/meaningfy-devops/README.md) | [`infrastructure-operations`](../../skills/infrastructure-operations/SKILL.md) | `devops-engineer` | read → triage → check → plan → dry-run → card → apply → verify → record |
| Contract | [`meaningfy-legal`](../bundles/meaningfy-legal/README.md) | [`contract-practice`](../../skills/contract-practice/SKILL.md) | `lawyer` | intake → draft → align → review → negotiate → sign → harvest |

## Agents

| Agent | Bundle | Type | What it does |
|---|---|---|---|
| [`technical-writer`](../../agents/technical-writer.md) | [`meaningfy-core`](../bundles/meaningfy-core/README.md) | `lead` | Viorica the technical writer writes and improves documentation with the person, with a cold reader test. |
| [`adversarial-reader`](../../agents/adversarial-reader.md) | [`meaningfy-core`](../bundles/meaningfy-core/README.md) | `delegated` | Toma the adversarial reader reads one draft in a named role and reports where it breaks, with quotations; read-only. |
| [`proposal-writer`](../../agents/proposal-writer.md) | [`meaningfy-sales`](../bundles/meaningfy-sales/README.md) | `delegated` | Mariana the proposal writer writes a sendable proposal or offer email from client requirements, with estimate and executive framing. |
| [`sales-agent`](../../agents/sales-agent.md) | [`meaningfy-sales`](../bundles/meaningfy-sales/README.md) | `scheduled` | Costel the sales agent keeps Meaningfy's Odoo sales pipelines true and moving, with logged, reversible writes and decision cards. |
| [`system-architect`](../../agents/system-architect.md) | [`meaningfy-architecture`](../bundles/meaningfy-architecture/README.md) | `lead` | Ana the architect designs a new system with the user before code: use cases, decisions and diagrams. |
| [`conceptual-modeller`](../../agents/conceptual-modeller.md) | [`meaningfy-architecture`](../bundles/meaningfy-architecture/README.md) | `lead` | Doina the modeller builds and evolves a domain's conceptual model with the user, model-driven and data-centric. |
| [`epic-planner`](../../agents/epic-planner.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `lead` | Vasile the planner runs two kinds of session: a shaping session turns the person's seeds into an EPIC, then its clarity-gated PLAN (≥9/10), as an OpenSpec change; a portfolio review, a session of its own, reads all open EPICs against the facts and applies the person's merge and deferral decisions. |
| [`team-lead`](../../agents/team-lead.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `lead` | Radu the team lead delivers a gated PLAN with a lean agent team: runs the epic session, briefs the workers, checks each stage. |
| [`implementer`](../../agents/implementer.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `delegated` | Ionut the implementer implements one task of an OpenSpec change, or a bundle of small tasks, as tested production code, test-first. |
| [`code-reviewer`](../../agents/code-reviewer.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `delegated` | Mircea the reviewer reviews a change through one review lens (correctness, design or security) and reports prioritised findings; read-only. |
| [`verifier`](../../agents/verifier.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `delegated` | Paula the verifier checks one finished stage of an OpenSpec change against its briefs, decisions and spec scenarios; read-only. |
| [`plan-attacker`](../../agents/plan-attacker.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `delegated` | Lazar the plan attacker attacks one PLAN as the planner's opponent and reports counterexamples; read-only. |
| [`gate-runner`](../../agents/gate-runner.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `delegated` | Dorin the gate runner reads one PLAN as the independent reader, scores it against the clarity gate and reports the gaps; read-only. |
| [`release-manager`](../../agents/release-manager.md) | [`meaningfy-building`](../bundles/meaningfy-building/README.md) | `lead` | Nelu the release manager cuts a release: chooses the version, prepares the changelog, runs the release or hotfix branch and publish steps. |
| [`devops-engineer`](../../agents/devops-engineer.md) | [`meaningfy-devops`](../bundles/meaningfy-devops/README.md) | `lead` | Sandu the devops engineer changes the infrastructure with a non-devops person, asking consent by card. |
| [`ops-watch`](../../agents/ops-watch.md) | [`meaningfy-devops`](../bundles/meaningfy-devops/README.md) | `scheduled` | Petrica the infra operator watches the infrastructure unattended: runs the daily check-up and answers alerts with allow-listed operations. |
| [`infra-reviewer`](../../agents/infra-reviewer.md) | [`meaningfy-devops`](../bundles/meaningfy-devops/README.md) | `delegated` | Lilia the infrastructure reviewer reviews one infrastructure plan or PR and reports findings and blast radius; read-only. |
| [`lawyer`](../../agents/lawyer.md) | [`meaningfy-legal`](../bundles/meaningfy-legal/README.md) | `lead` | Tolic the lawyer drafts, revises and aligns contracts and proposes clause changes, each on a branch with a PR the owner approves. |
<!-- /GENERATED -->
