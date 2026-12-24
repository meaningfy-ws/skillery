# Cold read

The five tasks of the proposal's Success measure, answered from the home page by a cold reader
(`meaningfy-core:adversarial-reader`), with no hint. Target after the change: at most three pages
per task, the home page not counted.

## Baseline: the published 5.1.0 site

Run on 2026-12-23, before the first change. Input: the `5.1.0/` tree of `origin/gh-pages` at
`efd25bd2`, extracted to a temporary folder. Pages opened by following links only; no search.

| Task | Pages after home | Pages opened | Result |
|---|---|---|---|
| 1. As an engineer, how do I start the agent that shapes an EPIC, and when would a bot do it instead? | 3 | `practice/`, `bundles/meaningfy-building/`, `development/orca-bot-guide/` | answered |
| 2. As a business user, what can I ask for to get a proposal, and what do I get? | 1 | `bundles/meaningfy-sales/` | answered |
| 3. I work on Windows: which parts differ or are untested? | 6 | `environment/setup/`, `bundles/meaningfy-navigator/navigator/`, `bundles/meaningfy-core/`, `bundles/vault-assistant/`, `environment/mcp-setup/`, `bundles/vault-assistant/vault-assistant/` | partly answered: scattered facts, nothing said on what is untested |
| 4. Which bundle owns `executive-communication`, and what does devops install with it? | 2 | `skill-inventory/`, `bundles/meaningfy-devops/` | answered: owned by consulting, which devops also installs |
| 5. Which decision explains why skills are grouped into bundles, and who read it back? | 5 | `development/catalogue-architecture/`, `glossary/`, `development/governance/`, `development/`, `bundles/meaningfy-building/architecture-records/` | not found |

Limits: the reader read HTML source, not a rendered page, and did all five tasks in one session.

## After the change: the site built from the branch

Run on 2026-12-24 on the branch at task 7.2, built locally. Same reader and the same limits.

| Task | Pages after home | Pages opened | Result |
|---|---|---|---|
| 1 | 4 | Work Shaper playbook, working with agents, `bundles/meaningfy-building/`, bot guide | answered; over the target, fixed by D-52 |
| 2 | 1 | UC-W8, proposals and formal offers | answered |
| 3 | 1 | `environment/setup/` | answered |
| 4 | 3 | `bundles/meaningfy-devops/`, catalogue map, `bundles/meaningfy-core/` | answered |
| 5 | 3 | ADR-0003, the architecture page, ADR-0001 | partly: the decision is found, no reader is recorded until task 7.3 |

## Final run: after D-52 and task 7.3

Run on 2026-12-24 on the site built at `ea31113`. Same reader and limits.

| Task | Pages after home | Pages opened | Result |
|---|---|---|---|
| 1 | 1 | Work Shaper playbook | answered |
| 2 | 1 | UC-W8, proposals and formal offers | answered |
| 3 | 1 | `environment/setup/` | answered |
| 4 | 3 | Bundles, `bundles/meaningfy-devops/`, `bundles/meaningfy-core/` | answered |
| 5 | 2 | ADR-0003, the architecture page | answered, but the reason given is one sentence |

The Success measure's five checks on the same day: OpenSpec 2.4.2 strict validation 107 of 107;
`make check-records` and `make check-specs` exit 0 with 39 decisions, 19 drivers, 9 components,
3 stakeholders and 24 use cases `present`; Markdown pages under `docs/` outside the exempt folders:
**1, target 0** (`docs/modules/ROOT/examples/skill-template.md`, a file to copy, kept by D-46); the
strict Antora build and `no_opsx_commands` pass in the gates.

The owner accepted the delivered site on 2026-12-24, with the devops row fixed (D-54).

All five are within three pages. Under the floor: the ADR-0003 page does not name its reader, only
the architecture page's table does; the Bundles table shows no requirement for `meaningfy-devops`
while its page requires `meaningfy-core`; ADR-0003's context says little on why skills are bundled.
