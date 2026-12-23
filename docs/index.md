# Meaningfy Agent Skills (Skillery)

Skillery is Meaningfy's company-wide catalogue of plugins for **Claude Code**. You install bundles of
**skills** (reusable knowledge) and **agents** (workers), by the role you wear, to work with agents
consistently. Terms: [glossary](glossary.md).

## Pick your role

Install `meaningfy-core` and the bundles for your role; [the bundle chooser](bundles/README.md) compares them.

<!-- GENERATED:bundle:roles -->
- [`meaningfy-core`](bundles/meaningfy-core/README.md): Cross-cutting basics everyone installs
- [`meaningfy-consulting`](bundles/meaningfy-consulting/README.md): The advisory role
- [`meaningfy-sales`](bundles/meaningfy-sales/README.md): The commercial role (also needs `meaningfy-consulting`)
- [`meaningfy-architecture`](bundles/meaningfy-architecture/README.md): The design / modelling role
- [`meaningfy-building`](bundles/meaningfy-building/README.md): The delivery / developer role (also needs `meaningfy-architecture`)
- [`meaningfy-devops`](bundles/meaningfy-devops/README.md): The operations role (also needs `meaningfy-consulting`)
- [`meaningfy-legal`](bundles/meaningfy-legal/README.md): The legal role
- [`vault-assistant`](bundles/vault-assistant/README.md): The workflow bundle for people who keep a personal Obsidian vault
- [`meaningfy-navigator`](bundles/meaningfy-navigator/README.md): Keep Claude Code on the workflow: hooks that guard actions by the workflow's checks (not a role)
<!-- /GENERATED -->

**Install:** [Setup](environment/setup.md): install, verify, update, uninstall and conflicts.

**How the bundles work together:** [Working across bundles](practice/README.md).

**Develop skillery:** [CONTRIBUTING](../CONTRIBUTING.md), then [the method](development/README.md).

Pick a release with the version switcher at the top. Source:
[the repository on GitHub](https://github.com/meaningfy-ws/skillery). The opening summary is derived
from the [README](../README.md), which is authoritative.
