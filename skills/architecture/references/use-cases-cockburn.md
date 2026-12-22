# Use cases: Cockburn White and Blue

The conventions of a use case catalogue, after Cockburn's *Writing Effective Use Cases*, as a
reviewed catalogue (the Entity Resolution System, ERSys) settled them. Copy
`assets/use-case-template-white.md` and append `assets/use-case-template-blue.md`.

## What the catalogue is

The authoritative specification of externally observable behaviour: what the system guarantees to
its actors, under which conditions, with which limits. A behavioural contract, not an API, a schema
or an implementation guide; it cross-references the contracts, ADRs and C4 views and never inlines
schemas or code.

## Two levels only

| | Cockburn label | States | Audience | Specified at |
|---|---|---|---|---|
| **White** | Summary | the contract: value and guarantees that always hold, degraded conditions included | reviewers, stakeholders | the C4 L1 boundary |
| **Blue** | User-goal | the realisation: how the value is fulfilled through internal responsibilities | implementers, integrators | the C4 L2–L3 responsibility boundaries |

This is a black-box/white-box split, not Cockburn altitude: White and Blue describe the same goal,
White as the black-box contract, Blue as its white-box realisation. A catalogue that needs altitude
aggregation (one summary over many user goals) adds that structure explicitly instead of overloading
White/Blue. Skip the subfunction and very-high-summary levels unless a shared sub-goal is referenced
by three or more use cases. Both levels stay technology-agnostic: Blue names responsibility
boundaries, idempotency rules and failure paths, never frameworks, protocols or wire formats.

## White states the contract, Blue realises it (DRY)

- A White use case is self-contained: the full contract.
- A Blue use case refines exactly one White parent and states only the realisation deltas.
- One White may fan out to several Blue, one per realisation surface (sync API, async integration,
  bulk sync).
- A Blue use case that repeats the White guarantees means the split failed: collapse or re-cut it.

## The use case file

One White use case and its Blue ones are one file,
`architecture/use-cases/<white-name-kebab>/spec.md`: line 1 `# UC-W<n> <name>`, then `## Purpose`
and `## Requirements`. Each use case is one `### Requirement: <use case id> <name>`: its guarantee
as SHALL statements on the first line, a metadata line, then scenarios. White is `UC-W<n>`; Blue,
`UC-B<n>.<m>`, refines `UC-W<n>`.

| Cockburn section | Place |
|---|---|
| Level, Primary Actor, Scope; Blue: Supporting Actors | the metadata line |
| Success Guarantee; Special Requirements | the first line, one SHALL each; the THEN of `MS` |
| Preconditions; Trigger | the GIVEN of `MS`; its step 1 |
| Main Success, Alternate Scenarios, Extensions | scenarios `MS`, `A<n>`, `E<step><letter>` |
| Minimal Guarantees | the THEN of the `E` scenarios |
| Stakeholders and Interests, Brief Description, Out of Scope, Notes and Business Rules, Technology and Data Variations, Frequency | bold labels in Purpose |

- Each scenario is `#### Scenario: <scenario id> <name>`. The scenario id is `<use case id>.<key>`,
  e.g. `UC-W1.E2a`; it is never reused.
- Steps are never renumbered: an inserted step takes the next unused number.
- A requirement's text before its first scenario holds at most 500 characters, and no `####`
  heading appears but a scenario.
- Every use case id, White and Blue, has its row in `use-cases.csv`, whose `file` names this file;
  what a Blue one refines is its row's `refines`, not a line here.

## Conventions

- Actor names are glossary preferred terms (the system itself may be primary where a large use case
  is split); a conflict resolves in the glossary's favour.
- Guarantees, not steps, carry the contract: observable outcomes independent of the flow.
- Name the degraded-mode guarantee in an `E` scenario (ERSys: a deterministic provisional
  identifier on engine timeout).
- Idempotency, authority and lineage are stated once in White and only realised in Blue.
- A reading guide opens the catalogue: stakeholders read White; implementers read Blue with the ADRs.

## Derivation mapping: the catalogue is the source for BDD

Gherkin is the executable projection of the catalogue, not a second specification; `bdd-gherkin`
writes the `.feature` files from it.

| Use case element | Gherkin |
|---|---|
| Main Success Scenario | the happy-path `Scenario` |
| Alternate Scenarios | one `Scenario` each |
| Extensions | one `Scenario` each, keyed back to the step |
| Preconditions | `Given` / `Background` |
| Trigger | `When` |
| Success Guarantee | `Then` |
| Minimal Guarantees | `Then` of the failure and degraded scenarios |
| Technology and Data Variations | `Scenario Outline` + `Examples:` axes |

- Coverage floor: every Main Success Scenario, Alternate Scenario and Extension has at least one
  Gherkin scenario.
- Gherkin invents no behaviour: a scenario with no use case (or, without a catalogue, no EPIC
  acceptance criterion) is a catalogue gap; fix the use case first, then project.
- Gherkin adds data, not behaviour: `Examples:` rows, boundary values, edge-case data.
- Project from Blue where it exists (it names the error codes and boundaries); else from White.
- Tag each scenario with its scenario id (`@UC-W1.E2a`).

## Building a catalogue

- Each user-visible goal from the drivers is a candidate White use case (typically 3–7 per service);
  each realisation surface of a White becomes one Blue.
