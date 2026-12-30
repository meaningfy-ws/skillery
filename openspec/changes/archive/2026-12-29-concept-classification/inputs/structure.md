# Structure: the bundle, the home of the method, the shipping of the script

Secondary input, written on 2026-12-29. The owner left the bundle question to the planner ("or not,
your call"); the recommendations below are that call, open to the owner's correction.

## The bundle

Today `meaningfy-architecture` holds six skills (`architecture`, `conceptual-modelling`,
`modelling-conventions`, `linkml-engineering`, `formal-reasoning`, `living-specification`) and two
agents (`system-architect`, `conceptual-modeller`). Its own description names two roles, "the design
/ modelling role", and it serves two use cases, UC-W19 and UC-W20.

| | Leave as it is | Split: architecture, and modelling |
|---|---|---|
| Content | Six skills, plus the new one | `meaningfy-architecture`: `architecture`, `living-specification`, `system-architect`. A modelling bundle: `conceptual-modelling`, `modelling-conventions`, `linkml-engineering`, `formal-reasoning`, the new skill, `conceptual-modeller` |
| What a user installs | One bundle for both roles | A modeller installs the modelling bundle alone. An architect and every developer install both |
| Dependencies | None inside | One way only: `system-architect` loads `conceptual-modelling` and `modelling-conventions`, so architecture requires modelling; `conceptual-modeller` loads no architecture skill. `meaningfy-building` requires architecture and so receives both |
| Breaking change | None | The agent `meaningfy-architecture:conceptual-modeller` and four skills change their prefix. Global prompts, the role inventory, the docs pages, the catalogue map and two use-case specs name the bundle |
| Fit with roles | One bundle, two roles | One bundle per role, as in the rest of the catalogue |

**Recommendation: split, in a separate EPIC, released in the coming major version.** The reasons:

- The dependency runs one way, so the split is clean.
- With the new skill the modelling side holds five skills and an agent: it is a role of its own.
- The cost is the renamed agent and skills. A major version is already planned (the deferred row
  `remove-vault-assistant`), so one breaking release carries both.
- It is a separate EPIC because it moves a boundary and breaks installs, while this EPIC adds a
  capability. This EPIC must not wait for that major version: it puts the new skill in
  `meaningfy-architecture`, and the skill moves with its neighbours later.

Where `formal-reasoning` belongs after a split is left to that EPIC.

## The home of the method

| | A step of `conceptual-modelling` | A new skill |
|---|---|---|
| Size | `conceptual-modelling` grows by the frameworks, the reading of a result, the review checklist, the run record and the script | `conceptual-modelling` gains one step that points to it |
| Trigger | "Model the domain" also loads the classification method | "Classify these classes under DOLCE" loads only it |
| Script and data | A modelling skill that ships a package and six framework files | They sit with the method that owns them |

**Recommendation: a new skill**, working name `concept-classification`, loaded by `conceptual-modeller`.
`conceptual-modelling` keeps the question "when is a model classified" as one step. The recorded
failure the repository asks for is the run of 19 December: most results uncertain, and no way to
tell whether the rest are right.

## The shipping of the script

skillery's scripts are plain files inside a skill, most with the standard library only. Two precedents
bend that: `skills/platform-realisation/scripts/platform_state` and
`skills/epic-portfolio-review/scripts/portfolio` are packages inside a skill, and
`skills/linkml-engineering/scripts/linkml_neo4j` needs LinkML installed by the project. The classifier
is a package of about 1,400 lines that needs `linkml` and, for one of its answerers, `anthropic`.

| Way | How a project runs it | For | Against |
|---|---|---|---|
| **A package inside the skill**, with its dependencies declared beside it | `uv run` with the skill's folder as the project; uv builds the environment in its own cache | Ships with the plugin, one version with the skill, under the own-code gate; nothing is added to the user's project | Needs `uv`; a first for a skill script with third-party dependencies, so the lint and the gate must accept it |
| A second installable package of this repository | Installed from a git tag, as `skillery-roadmap` is | A known route | The root `pyproject.toml` is taken by `skillery-roadmap`; a package in a subfolder is not part of the plugin; two versions to keep in step |
| A repository and a PyPI package of its own | `uvx`, or a dependency of the project | Clean for other users | A new repository and a release line for one tool; the method and the script drift apart |

**Recommendation: a package inside the skill.** The frameworks ship beside it as data, each with its
licence and source (`survey.md`). The answerer through the `claude` command stays the default for a
person with a subscription; the API answerer is the one for unattended use.

## What stays in the source repository

Its classification reports, its cache, its gold set and its run records. Whether that repository then
drops its copy of the tool and runs skillery's is its own change, named here and not planned here.
