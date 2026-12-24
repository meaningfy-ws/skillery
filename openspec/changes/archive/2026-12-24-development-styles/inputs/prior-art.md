# Prior art, searched 2026-12-23 (secondary, never groomed)

Read through a summarising fetch tool: check the exact wording at the source before quoting. "Not
found" means not found in this search.

## Closest

| Name | What it says | How the mode is chosen | Source |
|---|---|---|---|
| AWS AI-DLC scopes | Named scopes (enterprise, feature, mvp, poc and others) each set the stages run, the document depth and the test strategy; a project default; custom scopes | Named, defaulted, or proposed by the agent and confirmed | https://awslabs.github.io/aidlc-workflows/guide/05-scopes-and-depth/ |
| BMAD, prototype to product | Decide the prototype's fate (discard the code, formalise it, drop the idea), record the lessons, then plan, architect and rebuild | A decision at the handover | https://docs.bmad-method.org/scenarios/turn-a-prototype-into-a-product/ |
| BMAD routes | Quick build, Product Owner, full planning | Scope, coupling and stakes, mainly per piece of work | https://docs.bmad-method.org/start/how-bmad-works/ |
| AWS Kiro | Requirements-first, design-first, quick and bugfix specs, and a lighter vibe mode | Known behaviour, existing design, strict non-functional needs | https://kiro.dev/docs/specs/best-practices/ |
| OpenSpec schemas | A schema defines a workflow's artifacts; custom schemas, chosen per change or project | Flag, change, project config, default | https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/customization.md |
| Shape Up | R&D mode, production mode, cleanup mode | Maturity of the product | https://basecamp.com/shapeup/2.3-chapter-09 |
| Cockburn | Heavier methodology for larger teams and more critical systems; weight is costly | People, criticality, priority | https://www.rose-hulman.edu/class/cs/csse372/201310/Readings/SelectProjMethodology.pdf |
| Power Platform | Three risk tiers; lifecycle management required at the enterprise tier; fusion teams pair makers with developers; manual testing may suffice for small apps, then end-to-end automation of stable, high-impact features | Risk tier | https://learn.microsoft.com/en-us/power-platform/guidance/adoption/environment-strategy, https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/test-studio |

## Criticism to answer

- Bimodal IT: trading quality for speed is a false trade. https://martinfowler.com/bliki/BimodalIT.html
- Generated code in production without review. https://www.thoughtworks.com/radar/techniques/complacency-with-ai-generated-code
- Spec-driven development in Assess, with a warning about elaborate workflows. https://www.thoughtworks.com/radar/techniques/spec-driven-development
- Low-code lock-in, hard maintenance and debugging. https://arxiv.org/pdf/2107.07482

## Constraints for the low-code style

- n8n: Git-backed environments need a paid plan; credential values are not synced.
  https://docs.n8n.io/source-control-environments/understand/environments/
- Appsmith: Git branches, protected branches, separate staging and production instances.
  https://docs.appsmith.com/advanced-concepts/version-control-with-git/environments-with-git
- NocoDB: snapshots are backups on paid plans; no documented promotion between environments found.
  https://nocodb.com/docs/product-docs/bases/snapshots
- LinkML: `linkml-openapi` generates OpenAPI (pre-1.0, one maintainer); no sample-data generator or
  React prototyping path found. https://pypi.org/project/linkml-openapi/

## Not found

1. A project-level choice between an engineered style and a business-user prototyping style, each
   with its own setup, tools and testing level.
2. An interview that derives requirements and a LinkML model and drives a live prototype from it.
3. A choice of prototype medium (React, low-code, static HTML), each with a defined exit.
4. An agentic lifecycle for an Appsmith, NocoDB and n8n stack, including hardening.

## Not verified

PMI Citizen Developer, Gartner's bimodal and pace-layering pages (blocked); Boehm and Turner, DSDM
and pace layering (secondary sources only).
