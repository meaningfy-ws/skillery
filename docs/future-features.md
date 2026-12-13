# Future features

What the catalogue will add, and what each addition needs before it can be built. A use case that is
`partial` or `missing` in [`use-cases.md`](use-cases.md) names its change here (`make validate`
checks it). A feature becomes a change in `openspec/changes/` only when its material is in hand; an
empty bundle is never created to reserve a place.

| Feature | Use cases | Bundle | Agents to build | Skills to build | Material needed | Material in hand? | Change |
|---|---|---|---|---|---|---|---|
| DevOps agents | UC-W6 | `meaningfy-devops` | done: `devops-engineer`, `ops-watch`, `infra-reviewer` | done: `infrastructure-operations`, `stack-operations`, `service-reliability`, `infrastructure-security`; left: the unattended runtime and its allow-listed operations, in `infrastructure-stacks` | the owner's hand-runs IT-1..IT-4 | yes | `add-devops-bundle` |
| Commercial chain | UC-W8 (company-style PDF), UC-W9, UC-W10, UC-W11, UC-W12 | `meaningfy-sales`, `meaningfy-business` | `qualifier`, `market-researcher`, `offer-designer`, `negotiation-partner` | partnership criteria and live qualification in a call (the method is `sales-qualification`), market research, offer design and pricing, the company PDF style | offer examples, the PDF template, a call transcript source | no | `add-commercial-chain` |
| Negotiation routing | UC-W13 | `meaningfy-core`, `meaningfy-sales` | — | `skill-orchestration` | — | yes | `orchestrate-external-skills` |
| Demo builder | UC-W21 | `meaningfy-sales` | `demo-builder` | demo scaffolding | demo examples and the target stack | no | `add-demo-builder` |
| Personal assistants | UC-W2, UC-W3, UC-W4, UC-W5 | `vault-assistant` | `life-coach`, `secretary`, `planner`, `companion` | to scope per assistant | the owner's routines and a runtime for scheduled and mobile use | no | `add-personal-assistants` |
| Vault local config | UC-W1 | `vault-assistant` | — | colleagues' local variations over one shared spine | a colleague's vault variation | no | `add-vault-local-config` |
| Visual design | UC-W17 | `meaningfy-design` | `graphic-designer` | brand and visual design | the brand guide and design examples | no | `add-visual-design` |
| Business partners | UC-W14, UC-W15 | `meaningfy-business` | `business-coach`, `internal-comms` (scheduled) | business planning and pitches, internal briefings | the employee handbook, Odoo access, pitch examples | no | `add-business-partners` |
| Legal documents | UC-W16 | `meaningfy-legal` | done: `lawyer`; left: Odoo access | done: `contract-practice`, `corpus-repository`; left: the live trial in the contract repository | the owner's contract repository (`meaningfy-ws/legal-agreements`) | yes | `named-workers-and-legal` |
| Advisory agent | UC-W22 | `meaningfy-consulting` | an advisory lead agent | — (the skills exist) | a recorded advisory engagement to test against | no | `add-advisory-agent` |
| Delivery management | UC-W23 | to decide | a delivery lead agent | project planning, status reporting, delivery hand-over | the delivery method and report examples | no | `add-delivery-management` |
| Content creation and voice channel profiles | UC-W24 | `meaningfy-core` | a content agent | the channel profiles in `meaningfy-voice` (LinkedIn, blog, offer, internal message); LinkedIn and blog hold the post profile, their tone is still to write | voice samples per channel and audience | no | `add-content-creation` |
| Odoo memory skill | — | to decide | — | how to store and find things in Odoo | the Odoo model and access | no | `add-odoo-memory-skill` |
| Config items | — | — | — | rules and settings a bundle or project may ship | a first bundle that needs one | no | `add-config-items` |
| Agent aspects | — | — | — | the agent template's runtime, memory, dependency and tool-policy aspects | the needs of the scheduled and mobile agents above | no | `extend-agent-template` |
| Docs site | — | — | — | — | the durable docs migrated to AsciiDoc + Antora and published on GitHub Pages (owner, HQ-UX.1: propose the migration as dogfood, execute later) | no | `add-docs-site` |
| Architecture standards and the golden thread | UC-W19 | `meaningfy-architecture` | — | architecture documentation standards and templates, with the golden-thread decision and its variants for agile projects without architecture (owner, HQ-02.1) | the standards' examples | no | `define-architecture-standards` |
| Installed scaffold paths | — | `meaningfy-building` | — | `project-setup` copying the `meaningfy` schema when installed (today `scaffold.sh` reaches `../../../openspec/`, which an installed skill lacks) | a decision: ship the schema in the skill or pass its folder | no | `fix-installed-scaffold-paths` |
| Evaluation | every skill and agent | — | — | — (trigger sets and outcome suites) | the approved per-batch estimates | yes, parked | `evaluate-catalogue` |

## Open questions

Parked decisions from the v2 work, kept verbatim in
[`hard-questions-v2.md`](../openspec/changes/archive/2026-10-26-rebundle-by-activity/inputs/hard-questions-v2.md); each
becomes a row above when it is answered: HQ-02.2 (EPIC and change, one artifact or two), HQ-02.3 (a
generated orientation index), HQ-02.4 (the `core` or expanded `/opsx` profile), HQ-02.5 (fork
housekeeping), HQ-04.1 (a trigger-precision harness), HQ-08.1 (the commercial layer), HQ-00.1 (the
dogfood gate).
