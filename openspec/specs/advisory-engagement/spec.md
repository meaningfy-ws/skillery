<!-- generated from architecture/use-cases/advisory-engagement/spec.md sha256:71f375d2fae38e8fa5977fda3068789073bebdb7311e9747087455fa3de38811; edit the use case -->
# UC-W22 Advisory engagement

## Purpose

**Brief Description:**

An advisory engagement: coaching a client through a decision, from discovery to a decision package and its executive framing. `semantic-consulting-coach` and `decision-package` are in the plugin `meaningfy-consulting` of the marketplace `vaultsmith`, whose repository is private; skillery keeps the executive framing. No agent leads the engagement.

**Trigger:** a client needs advice on a decision about their data, semantics or architecture

**Stakeholders and Interests:**

- **The consultant:** a safe path through the engagement without improvising method.
- **The client's decider:** decision-readiness: what to do next, why, what success looks like and
  what comes later.
- **The client's executives:** the recommendation in a form they can act on.
- **The owner:** the free and paid line held, the scope protected, no silent overrun.
- **The build tier:** a ready-to-contract execution brief.

**Out of Scope:**

Selling the engagement (UC-W10, UC-W8), pricing (UC-W12), a formal maturity assessment (a separate
service), and building or delivering the solution (UC-W18, UC-W23).

**Artefacts:**

- The Decision Package (Markdown; owned by `decision-package`): recommendation, in and out scope,
  pilot-to-scale roadmap, buy, build or defer decisions, execution brief; in the engagement's working
  folder, read by the client's decider and the build tier.
- The executive message or summary (`executive-communication`), read by the client's executives.
- Planned: the advisory lead agent (`add-advisory-agent`).

**Evidence:**

- Trigger probes for `executive-communication` in `tests/trigger_probes.yaml`, and the trigger set
  `tests/evals/triggers/executive-communication.json`.
- The package passes the five-part completeness check in `decision-package` (checked by reading);
  no consulting Definition of Done exists yet (`docs/modules/ROOT/pages/practice/ai-consulting/consulting-dod.adoc`).
- Planned: Gherkin scenarios and an outcome suite from a recorded engagement (`add-advisory-agent`).

**Feedback Loop:**

`decision-package` is provisional until the first real paid engagement; that engagement's lessons
refine it. A miss (a package the client could not act on, a step the agent skipped) becomes a Defect
issue and ends as a fix in the owning skill or a scenario in the agent's feature file.

**Slices:**

1. The consultant uses the skills directly: released (`executive-communication` here,
   `semantic-consulting-coach` and `decision-package` in `vaultsmith`).
2. An advisory lead agent runs the engagement along the advisory runbook: planned
   (`add-advisory-agent`).

**Open Points:**

**Confidence:** medium. The steps restate `docs/modules/ROOT/pages/practice/ai-consulting/advisory-runbook.adoc` and the
released skills; the agent's shape and its test material are not decided.

- Which past or current engagement can be recorded as the agent's test?
- Is the agent a lead that runs the whole runbook, or a partner the consultant calls step by step?
- Does the same agent serve the discovery workshop, or only the Proof of Value?

## Requirements

### Requirement: UC-W22 Advisory engagement
The catalogue SHALL ensure that the client has a decision package they can act on, framed for their executives.
**Level:** White · **Primary actor:** a Meaningfy consultant · **Scope:** the catalogue

#### Scenario: UC-W22.MS Main success
- **GIVEN** A paid Discovery & Onboarding engagement is agreed as a discovery workshop or a Proof of Value; presale is over. The
  deciding persona is known, and the consultant has access to the client's people and documents.
- **WHEN** 1. The consultant opens the engagement with its tier and the client's situation.
- **AND** 2. The agent runs intake: the deciding persona, the problem in the client's situation and the
  measurable outcome.
- **AND** 3. The agent reads the landscape: the data estate, governance maturity and legacy constraints.
- **AND** 4. The agent selects the methods; gap analysis is always in scope.
- **AND** 5. The agent runs the gap analysis, frames the options with their trade-offs, sequences the chosen
  one from pilot to scale and decides buy, build or defer per capability.
- **AND** 6. **[human]** The consultant and the client's decider choose the option.
- **AND** 7. The agent assembles the Decision Package and frames it for the executives.
- **AND** 8. **[human]** The consultant reviews the package and hands it, with its execution brief, to the
  client.
- **THEN** the client has a decision package they can act on, framed for their executives

#### Scenario: UC-W22.E1a The client is still asking "is this relevant to us?"
- **WHEN** at step 1 the client is still asking "is this relevant to us?"
- **THEN** this is presale; the agent holds the free
  and paid line and hands back to sales (UC-W10).
- **AND** Nothing reaches the client without the consultant. A technique with no owning skill (Wardley mapping,
  the maturity assessments, process modelling) is named as missing, never improvised under the Decision
  Package's name. If the agreed outcomes cannot be reached in time, one of the three safeguards is
  proposed: a scope reduction, a short extension, or a formal stop with partial delivery.

#### Scenario: UC-W22.E1b It is a discovery workshop
- **WHEN** at step 1 it is a discovery workshop
- **THEN** the engagement is the package's workshop stage, its length from the package document, and the output at 7 is an
  expert read and a strategic roadmap, not a full Decision Package.
- **AND** Nothing reaches the client without the consultant. A technique with no owning skill (Wardley mapping,
  the maturity assessments, process modelling) is named as missing, never improvised under the Decision
  Package's name. If the agreed outcomes cannot be reached in time, one of the three safeguards is
  proposed: a scope reduction, a short extension, or a formal stop with partial delivery.

#### Scenario: UC-W22.E4a Intake needs a technique with no owning skill
- **WHEN** at step 4 intake needs a technique with no owning skill
- **THEN** the agent says so plainly, and the consultant
  tells the client.
- **AND** Nothing reaches the client without the consultant. A technique with no owning skill (Wardley mapping,
  the maturity assessments, process modelling) is named as missing, never improvised under the Decision
  Package's name. If the agreed outcomes cannot be reached in time, one of the three safeguards is
  proposed: a scope reduction, a short extension, or a formal stop with partial delivery.

#### Scenario: UC-W22.E5a Stakeholders are unavailable or information arrives late
- **WHEN** at step 5 stakeholders are unavailable or information arrives late
- **THEN** the agent proposes the three
  safeguards, and the consultant decides at 6.
- **AND** Nothing reaches the client without the consultant. A technique with no owning skill (Wardley mapping,
  the maturity assessments, process modelling) is named as missing, never improvised under the Decision
  Package's name. If the agreed outcomes cannot be reached in time, one of the three safeguards is
  proposed: a scope reduction, a short extension, or a formal stop with partial delivery.

#### Scenario: UC-W22.E8a The client wants to build with Meaningfy
- **WHEN** at step 8 the client wants to build with Meaningfy
- **THEN** the execution brief goes to sales for a build
  proposal (UC-W8).
- **AND** Nothing reaches the client without the consultant. A technique with no owning skill (Wardley mapping,
  the maturity assessments, process modelling) is named as missing, never improvised under the Decision
  Package's name. If the agreed outcomes cannot be reached in time, one of the three safeguards is
  proposed: a scope reduction, a short extension, or a formal stop with partial delivery.
