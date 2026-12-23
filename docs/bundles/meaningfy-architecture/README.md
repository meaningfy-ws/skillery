# meaningfy-architecture

<!-- GENERATED:bundle:summary -->
The design / modelling role: system architecture (C4, ArchiMate/UML, ADRs, contracts), the living conceptual model, the shared modelling conventions, and the LinkML craft (LinkML → typed artefacts + OWL/SHACL).

All bundles: [which one to install](../README.md).
<!-- /GENERATED -->

## What it is for

System design and the living conceptual (domain) model.

## What you can do

- Design a system: C4, ADRs and API contracts.
- Model a domain and decide its source.
- Author LinkML and generate typed artefacts.

<!-- GENERATED:bundle:reference -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-architecture@meaningfy-skillery
```

### External dependencies

How to set them up: [`setup.md`](../../environment/setup.md).

| Dependency | What it is | Install |
|---|---|---|
| **clingo** | the answer-set (ASP) solver run by formal-reasoning for finite rule sets; MIT, [potassco/clingo](https://github.com/potassco/clingo); its scripts need Python >= 3.11 | pip, as [`setup.md`](../../environment/setup.md#reasoning-engines-for-formal-reasoning-optional) says |
| **SWI-Prolog** | the Prolog engine (`swipl`, with tabling) run by formal-reasoning for closure and competency questions; BSD-2-Clause, [swi-prolog.org](https://www.swi-prolog.org); its scripts need Python >= 3.11 | a system package per OS, as [`setup.md`](../../environment/setup.md#reasoning-engines-for-formal-reasoning-optional) says |
| **agent-rules-books/meaningfy-architecture** | book rule sets from Meaningfy's fork of ciembor/agent-rules-books, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill domain-driven-design designing-data-intensive-applications patterns-of-enterprise-application-architecture release-it --agent claude-code --global --yes` |

## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`architecture`](../../../skills/architecture/SKILL.md) | System-level solution architecture: C4, ArchiMate and UML notations, ADRs and API contracts. | — |
| [`conceptual-modelling`](../../../skills/conceptual-modelling/SKILL.md) | Build a living conceptual model of a product project's domain and choose its source. | — |
| [`modelling-conventions`](../../../skills/modelling-conventions/SKILL.md) | Shared modelling craft: naming, anti-patterns, reusable properties, stable URIs. | — |
| [`linkml-engineering`](../../../skills/linkml-engineering/SKILL.md) | LinkML craft, downstream of an existing model or spec. | — |
| [`formal-reasoning`](../../../skills/formal-reasoning/SKILL.md) | Use when a question has an exact answer an engine can check and clingo or SWI-Prolog is installed: a quick test of facts and rules, a minimal fix. | — |
| [`living-specification`](../../../skills/living-specification/SKILL.md) | Use when deciding where a fact of a project lives and how it becomes true: one source the owner reads, one home per kind of fact, draft, planned and present, reading back what an agent derived, and the fit test of a new requirement. | — |

## Agents

| Agent | Type | What it does |
|---|---|---|
| [`system-architect`](../../../agents/system-architect.md) | `lead` | Ana the architect designs a new system with the user before code: use cases, decisions and diagrams. |
| [`conceptual-modeller`](../../../agents/conceptual-modeller.md) | `lead` | Doina the modeller builds and evolves a domain's conceptual model with the user, model-driven and data-centric. |

## Workflows

| Workflow | Skill | Lead | Phases |
|---|---|---|---|
| Architecture | [`architecture`](../../../skills/architecture/SKILL.md) | `system-architect` | drivers → use-cases → c4 → decide → domain |
| Conceptual modelling | [`conceptual-modelling`](../../../skills/conceptual-modelling/SKILL.md) | `conceptual-modeller` | elicit → model → generate → validate |
<!-- /GENERATED -->
