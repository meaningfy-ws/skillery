# EPIC: Development styles

**Parked:** 2026-12-23. Resumes when the owner gives the go for the PLAN.

**Parents:** seed `inputs/seeds/2026-12-23-owner-seed.md`; failure case `inputs/failure-case.md` F-1, F-2; the owner's decisions of 2026-12-23 (`inputs/qa.md`, rounds 2 to 4)
**Starts after:** none. Shares `project-setup` (interview, `scaffold.sh`, `SKILL.md`), `assurance-profile` and `product-discovery` with any change that edits them: the second to land rebases.

## Why

The catalogue routes every project to one lifecycle: an architect designs, a planner shapes and
plans, an implementer builds, under the `cosmic-python` layers and tests first. `project-setup`
asks for an archetype and an assurance tier, and neither names a lifecycle (F-1).

Work now also starts another way: a business user tells the agent what they need and steers a
prototype live, in React, as static pages or on a low-code platform. Where that happened without a
method, the agent invented fields and data, and a separate demo drifted from the real interface
(F-2). Run through the engineered lifecycle, the same work gets checks it does not need; run
outside it, nobody decides when a prototype becomes a product.

The engineered lifecycle stays and gains from the new way: what the business user approved
becomes the architect's and the planner's input.

## Appetite

MEDIUM: one new small skill with its data, one question group and one flag in the scaffold, three
neighbours touched lightly, tests and docs.

## Kind

general: a change to the method and its assets, none of the three defined kinds.

## Solution outline

Work has two **layers**, and a **development style** is a path through them that a repository
takes.

- **Discovery** settles what to build: a business user tells the story, the agent asks, and the
  requirements, the model with its example instances and the approved screens come out. It is one
  activity with one set of owning skills; only the medium the user looks at varies. Prototyping a
  workflow (a process to automate) has no owning skill yet.
- **Realisation** builds and keeps it, in one of two crafts: **engineered realisation** (code in
  layers, by architect, planner and implementer, tests first) or **platform realisation**
  (configuration on a low-code platform, proven by functional demos and end-to-end checks).

| Style | Path | Ends in |
|---|---|---|
| `engineered` (default) | engineered realisation, its requirements written by an architect | the product |
| `prototype-first` | discovery, then the gate | the fate decision; a promotion hands the seed to engineered realisation |
| `low-code` | discovery, then platform realisation | a running application, then the re-assessment |

- A repository has one style. The setup interview proposes it from three questions, the person
  confirms, and the scaffold records it. A product with a low-code front and an engineered backend
  is two repositories.
- A style lists its phases; the first is always project setup. A phase names the existing skill
  that owns it, or is marked planned when no skill owns it yet. The discovery phases are the same
  list in every style that has them.
- The **promotion gate** is the only way a style ends or changes. For `prototype-first` it is the
  **fate decision**: discard the prototype, promote what was approved as a seed, or drop the idea.
  For `low-code` it is a re-assessment at named moments: harden, hand a part to engineered
  realisation, or carry on.
- A style gives the default assurance tier, so a person chooses one thing.
- Each realisation states its evidence in its own terms: other evidence, never less quality for
  more speed.

Direction, outside this EPIC: engineered realisation runs beneath a business user's session, by
agents, from the approved seed.

## Success measure

Measured: on the two cases of the failure record (a business user steering a live prototype; a
business user who wants a low-code application) and one engineered control case, the setup
interview resolves the style the owner expects, and a `prototype-first` project refuses to go on to
a build before the fate decision is recorded. Inputs: the three case prompts, written before the
skill. Baseline: the same prompts on the released catalogue (5.1.0), where the interview names no
style and no gate exists. Not used to reach it: wording in the prompts that names the style, or a
case prompt changed after the baseline run.

## Demo

The owner runs the setup interview on the two cases and sees each resolve to its style with its
phases and their owners; then asks a `prototype-first` project to start building and sees it ask
for the fate decision first.

## Key decisions

- **DEC-1** Two layers, discovery and realisation, and three styles as paths through them: `engineered`, `prototype-first`, `low-code`. Because: discovery is the same activity whoever builds afterwards, and only building on a platform is a different craft. So: the skill defines the layers once and each style as a path; React and static pages are media of discovery, never styles.
- **DEC-2** This EPIC is the frame of an initiative; discovery's workflow and media, and platform realisation, are later EPICs (No-gos). Because: the seed is larger than one appetite. So: the builder adds no platform knowledge and no prototype medium.
- **DEC-3** Every style's first phase is project setup, and `project-setup` records the style. Because: the owner asked for a setup stage in each style. So: the interview asks the style before the archetype, and the scaffold takes and writes it; `engineered` scaffolds as today.
- **DEC-4** A style lists its phases, each naming the existing skill that owns it, and the discovery phases are one list shared by the styles. Because: most phases already have an owner (`live-conversation`, `product-discovery`, `architecture`, `conceptual-modelling`, `linkml-engineering`, `ui-testing`, `epic-planning`, `epic-delivery`). So: the new skill holds the lists as data and restates no phase.
- **DEC-5** A phase no skill owns is marked planned, and the interview says which phases of the chosen style work today. Because: `low-code` reuses discovery as it is; only platform realisation (the platform's setup, the build on it and its operation) has no owner. So: `low-code` can be chosen, and its planned phases stop with a plain statement, never with improvised method. Not: leaving `low-code` out until its EPIC; the choice and the gate would then be shaped twice.
- **DEC-6** The style follows from three yes or no questions: is a business user steering the work live; is the first goal to learn what to build, more than to build it; will the result run on a low-code platform the organisation operates. All no gives `engineered`. The agent proposes, the person confirms. Because: the tiers are chosen the same way, and it is the practice of AWS AI-DLC scopes (`inputs/prior-art.md`). So: the questions are data beside the styles.
- **DEC-7** A style gives the default assurance tier, and a Critical project takes `engineered` unless a decision id says otherwise. Because: four axes (style, tier, archetype, appetite) confuse (RISK-1), and published selection criteria weigh criticality first (Cockburn; Power Platform's tiers). So: `assurance-profile` keeps the tiers and reads the default from the style. The Critical rule is the planner's assumption (`inputs/qa.md` A-1).
- **DEC-8** A practice taken from a published method goes into the skill that already owns its subject; the new skill holds only the layers, the styles, the questions and the gate. Because: one owner per fact, and the owner asked to integrate into the existing skills. So: the fate decision (BMAD) replaces `product-discovery`'s closing question about the prototype folder; each realisation's evidence cites `test-strategy`; setup stays in `project-setup`.
- **DEC-9** Rule P-0013 applies to engineered realisation in any style; a prototype that is thrown away is exempt, and so is configuration on a platform. Because: it is hard and has no exemption, so today it forbids discovery's prototypes and platform realisation. So: the builder changes the rule through the rulebook script in this EPIC, once the layer names exist; a business user cannot judge these rules, so checks hold them, never the user's review.
- **DEC-10** A repository has one style at a time, it changes only through the promotion gate with a decision id, and no prototype code enters engineered realisation without a promotion decision. Because: the published failure is a prototype that reaches production with no decision, and the owner's seed describes products that mix a platform front with an engineered service. So: these are the PLAN's invariants, each with a test; a mixed product is two repositories, each with its style.
- **DEC-11** A promotion hands over the seed in `product-discovery`'s seed form, and the gate adds no second form. Because: the layers compose only if what discovery hands over is defined once. So: the gate cites that form; what the form must hold for platform realisation is the low-code EPIC's question.
- **DEC-12** A promotion needs two approvals: the business user approves the content, the technical owner approves the promotion. Because: the business user can judge what they see, never the engineering effort and the architecture a promotion commits. So: the gate records both names; with one missing the style does not change.

## Rabbit-holes

- **The setup of the lighter styles.** What a `prototype-first` or `low-code` scaffold holds beyond the recorded style is each later EPIC's; here the style is asked, confirmed and written.
- **Where the style is recorded.** One place a check can read; which file is the PLAN's decision.
- **The moments of the low-code re-assessment.** Named here from the Script tier's re-assessment (second EPIC, first dependant, first deployment); the low-code EPIC may add its own.
- **Per-EPIC styles.** A style is chosen per project; a single EPIC keeps scaling by appetite.

## No-gos

- No Appsmith, NocoDB, n8n or Airflow knowledge, setup or tooling.
- No static-page medium and no change to the React prototype template.
- No workflow from a narrative to draft requirements and a LinkML model.
- No new agent and no change to an agent's skills.
- No change to engineered realisation's phases, gates or agents, and no running it unattended beneath a business user's session.
- No new assurance tier and no change to a tier's levels.

---

## What Changes

- New skill `development-style`, a policy skill in `meaningfy-building`: the two layers, the styles with their phases, the three questions, the promotion gate.
- `project-setup`: the interview asks the style first; `scaffold.sh` takes it and records it.
- `assurance-profile`: the default tier comes from the style.
- `product-discovery`: its closing question becomes the fate decision, cited from the new skill.
- Rule P-0013 scoped to engineered realisation (`docs/rules/`, through the rulebook script).
- `tests/ownership.yaml`, trigger probes, bundle, facets, inventory, a README row and a CHANGELOG line.
- `docs/practice/ai-coding/build-lifecycle.md` names the layers and the styles and points to the skill.

## Capabilities

### New Capabilities
- `development-styles`: the two layers, the styles as paths through them, how a project chooses one, the phases and their owners, the promotion gate and its invariants.

### Modified Capabilities
- `assurance-profile`: the default tier is the style's.
- `product-discovery`: the session ends in the fate decision.
- `build-lifecycle`: the lifecycle doc names the layers and the styles.

## Impact

- `skills/development-style/` (new), `skills/project-setup/`, `skills/assurance-profile/`, `skills/product-discovery/`.
- `docs/rules/` (P-0013), `docs/practice/ai-coding/build-lifecycle.md`, `README.md`, `CHANGELOG.md`.
- `bundles.yaml`, `facets.yaml`, `tests/ownership.yaml`, `tests/trigger_probes.yaml`, `docs/skill-inventory.md` (generated).
- Projects scaffolded before this EPIC have no recorded style and are read as `engineered`.
