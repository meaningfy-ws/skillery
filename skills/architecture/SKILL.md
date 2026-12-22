---
name: architecture
description: "System-level solution architecture: C4, ArchiMate and UML notations, ADRs and API contracts. Use for system and solution design and architectural decisions. Not for code structure inside a service (cosmic-python)."
license: Apache 2.0
metadata:
  purpose: modelling
  area: coding
  subject: modelling
  type: methodology
  stage: design
  maturity: stable
---

# Solution architecture

Architecture here is contract-first and driver-first: no diagram before the drivers and the
contracts, no decision without a driver, one C4 question per diagram. State end states formally,
not drawing steps, and call out wrong notation semantics.

## Quick Start

Driver: "orders from web, mobile and API; under 2 s; 10,000 concurrent users at peak".

| Artefact | Content |
|---|---|
| Driver row | DR-1 *Peak load*, source: the sales lead, 2026-11-03, shapes ADR-0007 |
| Use case | `UC-W1: Place an order` (contract), refined by `UC-B1.1` (sync API) and `UC-B1.2` (async channel) |
| L2 view (ArchiMate) | API Gateway, Order Orchestrator, Order Repository, Event Broker; Flow orchestrator → broker marked async |
| ADR-0007 (L2) | async order events; rejected: synchronous calls; "we trade operational complexity for independent scaling" |

## Workflow

The navigator mod tracks these phases from `assets/workflows/architecting.workflow.json`.

External skills help here; `skill-orchestration` names them and the Meaningfy rule that wins.
What you derive is draft until read back (`living-specification`).

1. **Drivers.** Extract the drivers; the developer confirms them before any modelling. Read `references/business-requirements-to-architecture.md` when extracting
   drivers: it adds the questions per area, what is not a driver, the traceability chain and the
   twelve-box checklist.
2. **Use cases.** Write the White/Blue catalogue. Read `references/use-cases-cockburn.md` when
   writing or reviewing a use case: it adds the two levels, the DRY rule, the use case file and the
   derivation mapping to Gherkin. Copy the skeletons from
   `assets/use-case-template-white.md` and `assets/use-case-template-blue.md`.
3. **Contracts.** Specs first (OpenAPI, AsyncAPI, JSON Schema or Protobuf for internal messages,
   domain structures from the conceptual model), then ADRs, then diagrams that reference the specs;
   L1–L2 hold no contract detail.
4. **C4 views.** L1–L2 in ArchiMate (UML Component a second option at L2; UML Use Case at L1 only
   as a structural reference), L3 in UML Component (ArchiMate Application Structure second), L4 in UML Class/Sequence, only for stable public abstractions; no ArchiMate at
   L4. BPMN where business choreography matters. Every container traces to a driver. Read
   `references/diagram-checklists.md` while drawing or reviewing a diagram: it adds the per-notation
   checklist, what each level must not hold, and the size limits that say "split it".
5. **Decide.** An ADR per significant decision (below), from `assets/ADR_TEMPLATE.md`.
6. **Domain.** The domain model is `conceptual-modelling`'s; contracts and views name only concepts it holds.
   The adversarial read (`adversarial-reader`, as the engineer who must build on this architecture) runs once, at the exit of `domain` (or at the exit of the last phase the run reaches), on the views and ADRs, against the criteria of `use-cases`, `c4` and `decide`; inputs: the business context document (`guardrails` `references/adversarial-reader.md` §7).
7. **Verify and trace.** Each endpoint is realised by a container or component; the deployment view is `nodes.csv` and each component's `runs_on`; mark which decisions are stable and which may change. Read
   `references/architecture-index-page.md` when writing the architecture document or validating
   the design: it adds the index page's shape, a library's consumer needs, and the walkthrough and
   spike to pass before an ADR is Accepted.

## Rules

**ADRs.** One per irreversible architectural commitment, grouped by C4 level, never deleted, only superseded. Typical counts: L1
2–3, L2 3–5, L3 2–4 per container, L4 1–2 per system; 5–8 in all is usual, 14+ suggests conflated or
redundant decisions. Compress consequences that follow from one decision; split decisions with independent trade-offs.
Every consequence explicit and within the decision's scope: replace "best effort" or "appropriate"
with structure, and over-absolute claims with conditions. Each ADR states its Confirmation (a tool
or a reading) and where it appears in models, specs and code. The docs stage (`technical-writing`) brings the C4
views and the index page to as-built; it never changes an ADR's
status, and an as-built fact that contradicts an ADR goes to the lead.

**Presenting a decision.** Recommend one option with a one- or two-sentence rationale, name
exactly one rejected alternative and why, and state the trade-off in one sentence ("we gain X, we
accept Y"). If premature, say so and list what must be decided first. House defaults, each an ADR: the consumer or orchestrator owns an interface contract and the
provider realises it; entity evolution is tracked by monotonic versions, not status fields.

**The architecture shape.** A shape of kind `architecture` (`epic-planning`) answers its drivers with decisions. Its PLAN states the drivers with numbers, the decisions as questions, the use cases in scope and the constraints; it produces drivers, use cases, contracts, ADRs with Confirmation, walkthrough evidence and spike results, never production code. Done when the walkthrough passes every use case step and every driver has a decision with its Confirmation; the developer validates it there; `system-architect` runs it.

**Records.** Stakeholders, drivers, decisions, contracts, components, nodes, rules, and risks with debts and threats are rows of the `architecture/` tables in `quality/architecture-records/records.yaml`, checked by `make check-records`; their links are relation cells, not prose; `read_by` is a person on `architecture/readers.txt`, never an agent. Fill or change a present row's cell by a planned row beside it. A development change does not edit `risks.csv`: a `RISK-n` that outlives the archive is written as an `RK` row, then its only home, by a follow-up change after it. An Enterprise Architect model is a view of them.

**Diagrams.** Draw one only if it answers one C4 question and backs a decision; skip one that
mixes levels or carries meaning in prose labels; unclear scope → an ADR instead. Review a diagram
by its C4 level, notation, semantic misuse, what to remove or add, the corrected end state.

**Common mistakes**

| Mistake | Why it fails | Do instead |
|---|---|---|
| Mixing L2 with L3: pipeline steps in a container view | Hides what deploys where | Steps go to L3; L2 keeps containers and contracts |
| Over-labelled relationships ("validates, transforms, stores") | Capabilities hide in prose | One Application Service each; one relationship per modality |
| Structure as behaviour ("Request Validation" component) | Not deployable | Model components; behaviour emerges from them |
| Technology first ("Kafka container") | Infrastructure drives design | Abstract services; technology in the Technology layer |
| "Pluggable" with no interface | Replaceability unproven | Interface owned by the orchestrator, realised by the service, specified in OpenAPI/AsyncAPI |

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Does every ADR trace to a driver, and every driver to an ADR? | A gap or an unjustified decision | Add the driver or drop the decision |
| Does each diagram answer exactly one C4 question in its level's notation? | Mixed levels | Split it per the checklist |
| Does every Blue use case refine one White and restate nothing? | DRY broken | Cut the repeated contract |
| Does each ADR have options, consequences and a Confirmation? | Not reviewable | Complete it from the template |
| Has the walkthrough passed every ADR marked Accepted? | Premature acceptance | Set it back to Proposed |

## Boundary & Related Skills

**This skill owns** system and solution design: C4 levels, ArchiMate/UML/BPMN notation, ADRs, the
use case catalogue, the architecture index page and the external contracts (OpenAPI/AsyncAPI/LinkML
as a notation). Any other skill or doc
that needs an ADR uses `assets/ADR_TEMPLATE.md`.

**It does not own** code structure inside a service (`cosmic-python`), where architecture files live
in a repo (`project-setup`), the living conceptual model and its source (`conceptual-modelling`), or
the LinkML craft and generated artefacts (`linkml-engineering`).

**Related:** `stream-coding` (doc-first delivery method), `epic-planning`, `writing-antipatterns` (genre failure modes for ADRs and contracts), `bdd-gherkin` (projects the use case catalogue into `.feature` scenarios), `conceptual-modelling`, `linkml-engineering`, `epic-delivery`, `technical-writing`, `test-strategy` (answers `VAL, VER, ADQ, CLR, RSK` in its matrix, `references/architecture.md`).
