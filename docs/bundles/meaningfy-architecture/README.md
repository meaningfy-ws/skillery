# meaningfy-architecture

<!-- GENERATED:bundle:summary -->
The design / modelling role: system architecture (C4, ArchiMate/UML, ADRs, contracts), the living conceptual model, the shared modelling conventions, and the LinkML craft (LinkML → typed artefacts + OWL/SHACL).

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

System design and the living conceptual (domain) model. [`meaningfy-building`](../meaningfy-building/README.md) is optional, for keeping decision records: they need a repository scaffolded by its `project-setup` skill. Install it too for that, then ask Claude Code to *"scaffold a repo"*.

## What you can do

- Design a system: C4, ADRs and API contracts.
- Model a domain and decide its source.
- Author LinkML and generate typed artefacts.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-architecture@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External dependencies

#### Required

| Dependency | What it is | Install |
|---|---|---|
| **agent-rules-books/meaningfy-architecture** | book rule sets from Meaningfy's fork of ciembor/agent-rules-books, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill domain-driven-design designing-data-intensive-applications patterns-of-enterprise-application-architecture release-it --agent claude-code --global --yes` |

#### Optional

| Dependency | What it is | Install |
|---|---|---|
| **clingo** (optional) | the answer-set (ASP) solver run by formal-reasoning for finite rule sets; MIT, [potassco/clingo](https://github.com/potassco/clingo); its scripts need Python >= 3.11 | pip, as [the architecture bundle page](../meaningfy-architecture/README.md#reasoning-engines-for-formal-reasoning-optional) says |
| **SWI-Prolog** (optional) | the Prolog engine (`swipl`, with tabling) run by formal-reasoning for closure and competency questions; BSD-2-Clause, [swi-prolog.org](https://www.swi-prolog.org); its scripts need Python >= 3.11 | a system package per OS, as [the architecture bundle page](../meaningfy-architecture/README.md#reasoning-engines-for-formal-reasoning-optional) says |

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |

[`meaningfy-building`](../meaningfy-building/README.md) is optional, for keeping decision records: they need a repository scaffolded by its `project-setup` skill. Install it too for that, then ask Claude Code to *"scaffold a repo"*.
<!-- /GENERATED -->

## Prerequisites

[`meaningfy-building`](../meaningfy-building/README.md) is optional, for keeping decision records: they need a repository scaffolded by its `project-setup` skill. Install it too for that, then ask Claude Code to *"scaffold a repo"*. Nothing else is needed beyond the install above.

### Reasoning engines (for `formal-reasoning`, optional)

The `formal-reasoning` skill runs rules on two engines. It never installs them; install the one you need, on any CLI. Its scripts need Python 3.11 or later, and `python scripts/check_env.py` in the skill folder reports what is present.

| Engine | Used for | Install |
|---|---|---|
| clingo (MIT) | rule sets: conflicts, dead rules, minimal fixes | `pip install "clingo>=5.8"` into the Python that runs the scripts (any OS) |
| SWI-Prolog (BSD-2-Clause) | closure, lineage, competency questions | a system package that puts `swipl` on PATH: `sudo apt-get install swi-prolog-nox` (Debian/Ubuntu), `brew install swi-prolog` (macOS), `conda install -c conda-forge swi-prolog` (linux-64), or the installer from [swi-prolog.org](https://www.swi-prolog.org/download/stable) (Windows) |

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

In the repository you want to design, start a session with Ana the architect and describe the system in your own words:

```
claude --agent meaningfy-architecture:system-architect
```

The first session extracts the drivers and agrees the use cases and system diagrams; a second one records the decisions and sketches the domain. To work on the domain model itself, start `claude --agent meaningfy-architecture:conceptual-modeller` and name the domain.

Each phase leaves its output in the repository (paths of a repository scaffolded by `project-setup`):

| Session | Phase | What it leaves |
|---|---|---|
| Architect, first | drivers | `architecture/modules/architecture/examples/drivers.csv` |
| | use-cases | the use case files in `architecture/use-cases/`, one row each in `use-cases.csv` beside `drivers.csv` |
| | c4 | the views in `architecture/modules/architecture/pages/index.adoc` |
| Architect, second | decide | decision records in `architecture/modules/architecture/pages/decisions/`, rows in `decisions.csv` |
| | domain | the domain model in `architecture/model/` |
| Modeller | elicit, model | the model in `architecture/model/` |
| | generate, validate | the generated artefacts; example instances in `architecture/model/instances/`; the domain expert's review in the change's `evidence/` |

Start the second architect session with the same command.

## Worked examples

| To | Type | What happens |
|---|---|---|
| Design a system | to the architect: `orders from web, mobile and API; under 2 s; 10,000 concurrent users at peak` | [`architecture`](../../../skills/architecture/SKILL.md) records the driver, a use case for it and a container view in the first session, and the decision record with the alternative it rejected in the second. |
| Model a domain | `model the tendering domain for the new procurement service` | [`conceptual-modelling`](../../../skills/conceptual-modelling/SKILL.md) elicits the concepts with you, decides the model source with the team, puts the model in `architecture/model/` and validates it on real examples. |
| Author LinkML | `derive a LinkML schema` from your model | [`linkml-engineering`](../../../skills/linkml-engineering/SKILL.md) drafts from the model, refines the slots and enums, generates the typed artefacts and runs the model checks. |

<!-- GENERATED:bundle:reference -->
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

## Way of working

1. **Shape the architecture** with [`system-architect`](../../../agents/system-architect.md), who follows [`architecture`](../../../skills/architecture/SKILL.md) from drivers to use cases, diagrams, decisions and a domain sketch. The [`modelling-conventions`](../../../skills/modelling-conventions/SKILL.md) apply to every artefact, and [`living-specification`](../../../skills/living-specification/SKILL.md) says where each fact lives and how it is read back.
2. **Model the domain** with [`conceptual-modeller`](../../../agents/conceptual-modeller.md): [`conceptual-modelling`](../../../skills/conceptual-modelling/SKILL.md) covers eliciting, modelling, generating and validating, and [`linkml-engineering`](../../../skills/linkml-engineering/SKILL.md) derives typed artefacts from the model. [`formal-reasoning`](../../../skills/formal-reasoning/SKILL.md) is for a question an engine can settle exactly.
3. **Keep the records** as the system changes: [how to keep, check and query them](../meaningfy-building/architecture-records.md). They need a repository scaffolded by `project-setup`, which ships with [`meaningfy-building`](../meaningfy-building/README.md#install): install it too. `project-setup` can also modernise an existing repository; for one scaffolded before the current layout, see [Move an existing project](../meaningfy-building/architecture-records.md#move-an-existing-project).
4. **Hand over to building**: the [building bundle](../meaningfy-building/README.md) takes the architecture into EPICs and code.

For the role that holds this work, see the [Solution Architect playbook](../../practice/ai-coding/playbooks/solution-architect.md). How this bundle chains with the others is in [working across bundles](../../practice/README.md).
