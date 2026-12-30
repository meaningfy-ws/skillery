# build-lifecycle Specification

## Purpose
The one build-plane lifecycle doc, `docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc`: the PROJECT and
EPIC tiers with one owning skill per step, requirements and use cases as one capability at two
depths, and a diagram and responsibility table in the current vocabulary.

## Requirements

### Requirement: PROJECT-tier steps each name their owning skills
Every PROJECT-tier step in `docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc` (Requirements & UC, ADLC, MDLC-lite, project/repo setup) SHALL cite its owning skill(s) by name and path; the doc SHALL NOT restate those skills' rules.

#### Scenario: ADLC step names its owner
- **WHEN** a reader reads the PROJECT-tier ADLC step
- **THEN** the step names `architecture` as its single owning skill (ADRs, C4, UC White/Blue) and
  does not restate `architecture`'s internal rules

#### Scenario: MDLC-lite step names its owners
- **WHEN** a reader reads the PROJECT-tier MDLC-lite step
- **THEN** the step names `conceptual-modelling` and `linkml-engineering` as owners, cross-checked by
  `modelling-conventions`, and names MDLC-standalone as a one-line known gap with no owning skill

### Requirement: EPIC-tier steps each name exactly one owner
Every EPIC-tier step (shape the EPIC, derive the PLAN, clarity-gate the PLAN, BDD, TDD, review, archive) SHALL cite exactly one owning skill per step. The archive step SHALL state that a change is archived only with no open plan drift, or with each deviation recorded in the change, as `spec-stewardship` requires.

#### Scenario: Clarity-gate step names its owner
- **WHEN** a reader reads the "clarity-gate the PLAN" EPIC-tier step
- **THEN** the step names `clarity-gate` as the sole owner of the ≥9/10 scoring gate

#### Scenario: Archive with open plan drift
- **WHEN** a reader reads the archive step
- **THEN** it names `spec-stewardship` as owner and says an open plan drift is reconciled or recorded as a deviation before archive

### Requirement: Requirements & UC is documented as one capability at two depths, not a pipeline stage
The doc SHALL present Requirements & UC elicitation as a single capability invoked at two depths
(deep: White + Blue, feeding ADLC; shallow: White only, feeding the paid decision stage of the
package in hand) rather than as a sequential pipeline stage, and SHALL cite the shallow invocation to
the engagement lifecycle of `semantic-consulting-coach` (plugin `meaningfy-consulting`, marketplace
`vaultsmith`) rather than restate its commercial framing.

#### Scenario: Deep invocation is documented in this doc
- **WHEN** a reader looks for the deep Requirements & UC invocation
- **THEN** the doc describes White + Blue use-case elicitation feeding ADLC, owned by `architecture`

#### Scenario: Shallow invocation is a citation, not a restatement
- **WHEN** a reader looks for the shallow (White-only) invocation
- **THEN** the doc names the engagement lifecycle for the commercial framing and does not
  restate Discovery & Onboarding packaging content

### Requirement: The doc states its governance model in one named, up-front principle
`docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc` SHALL open with a single named principle — "Light steering, heavy
agents, cheap verification" — stating that agents execute and verify while humans steer and decide,
and that every gate offers a low-effort artifact-based check. The principle SHALL cite `guardrails`
and `stream-coding` and SHALL NOT expand into a per-step column, maturity model, or approval workflow.

#### Scenario: Governance principle appears once, up front
- **WHEN** a reader opens `build-lifecycle.adoc`
- **THEN** the "Light steering, heavy agents, cheap verification" principle appears as one paragraph
  before the tier narrative, citing `guardrails` and `stream-coding`, and no per-step governance
  column or approval matrix appears anywhere else in the doc

### Requirement: The diagram and responsibility table reflect the current artifact vocabulary and agents
The Mermaid lifecycle diagram and the developer-vs-agent responsibility table SHALL represent EPIC as
`proposal.md`, PLAN as `design.md` + `tasks.md`, and the build-loop agents as `epic-planner` (the
shaping lead), `team-lead` (the delivery lead), `implementer`, `code-reviewer` and `release-manager`
(named-workers-and-legal DEC-11). Neither artifact SHALL reference a single-file `EPIC.md`, a
retired agent (`gherkin-writer`, `documenter`), `.claude/memory/epics/`, or `MEMORY.md`-as-truth.

#### Scenario: Diagram uses current artifact vocabulary
- **WHEN** a reader inspects the lifecycle diagram
- **THEN** its EPIC node is labelled `proposal.md` and its PLAN node is labelled `design.md` +
  `tasks.md`, with no node referencing a single-file `EPIC.md`

#### Scenario: Responsibility table names no retired agent
- **WHEN** a reader inspects the responsibility table
- **THEN** no agent other than `epic-planner`, `team-lead`, `implementer`, `code-reviewer` and
  `release-manager` is named, and neither `gherkin-writer` nor `documenter` appears

### Requirement: One build-plane lifecycle doc in docs/practice/ai-coding/
`docs/modules/ROOT/pages/practice/ai-coding/` SHALL contain exactly one build-plane lifecycle narrative doc
(`build-lifecycle.adoc`), and no file under `docs/modules/ROOT/pages/practice/ai-coding/` SHALL reference a retired agent
(`gherkin-writer`, `documenter`) or a single-file `EPIC.md` model.

#### Scenario: v1 files are absent
- **WHEN** the repository is inspected
- **THEN** `docs/modules/ROOT/pages/practice/ai-coding/` holds no `ai-coding-methodology.md`, `ai-coding-runbook.md`,
  `ai-coding-setup-guide.md` or `two-tier-methodology.md`

#### Scenario: No live doc names a retired agent
- **WHEN** `repo_lint`'s `orphan_agent_references` check runs against `docs/modules/ROOT/pages/practice/ai-coding/`
- **THEN** it reports zero references to `gherkin-writer` or `documenter` in that directory

### Requirement: The lifecycle doc names the layers and the styles
`docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc` SHALL name the two layers, discovery and realisation,
and the three development styles, SHALL say that the lifecycle it narrates is engineered
realisation, and SHALL cite the skill `development-style` without restating its phases or its gate.

#### Scenario: A reader looks for the other styles
- **WHEN** a reader opens `build-lifecycle.md`
- **THEN** it names `engineered`, `prototype-first` and `low-code` and points to `development-style`
