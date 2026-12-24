# design-by-contract Specification

## Purpose

State how a port's contract is written in code (preconditions, postconditions and invariants as executable checks) and how the design-by-contract skill, the review lens and the scaffold treat it.

## Requirements

### Requirement: Contracts have their own small building skill
The `design-by-contract` skill SHALL hold the contract practice for Python code: the eight rules of
contracts in code, the four catalogue entries it owns, and the literature rules that place a
contract and choose an invariant's home. It SHALL sit in the `meaningfy-building` bundle and
declare the six facets. Its body plus `references/` SHALL be at most 8,192 bytes, its body under
6,144. The per-layer contract table and the code examples SHALL be `assets/`.

#### Scenario: A task names an invariant
- **WHEN** a builder's task reads "add a precondition and a postcondition for INV-3 on the order repository port"
- **THEN** the builder loads `design-by-contract`, because its brief names it and its description fires on the request

#### Scenario: A layering question is a near miss
- **WHEN** a builder asks whether the order repository code belongs in adapters or services
- **THEN** `cosmic-python` fires and `design-by-contract` does not

#### Scenario: A legal contract is a near miss
- **WHEN** a person asks to review the liability clause of a supplier contract
- **THEN** `contract-practice` fires and `design-by-contract` does not

#### Scenario: The skill outgrows its cap
- **WHEN** the skill's body plus references exceed 8,192 bytes
- **THEN** `make validate` fails on the skill's prose budget

### Requirement: Enforced rules stay out of prose and contract rules out of cosmic-python
A rule a script or a hook enforces SHALL NOT be written as prose. `cosmic-python` SHALL hold no
contract rule or entry, and its prose SHALL NOT grow (contracts-in-code DEC-3, DEC-7; gap G3).

#### Scenario: A contract rule offered to cosmic-python
- **WHEN** a change adds a contract rule or entry to `cosmic-python`, or writes as prose a rule a script or a hook enforces
- **THEN** the change breaks this requirement

### Requirement: A contract states only what a row names
A function SHALL get a contract only when an `INV-` row, an error-matrix row or a port names it. A
concrete adapter or a fake SHALL inherit its port's contracts and SHALL add no precondition:
icontract joins an added precondition to the port's with OR, so a stricter one is never checked
and a weaker one lets a test pass a call the port refuses (`evidence/spike-report.md`, question a).
A private helper and a test SHALL carry none.

#### Scenario: A contract added for confidence
- **WHEN** a `design` review reads a postcondition on a private helper that no `INV-` row, error-matrix row or port names
- **THEN** it reports a finding citing the skill's rule

#### Scenario: A precondition on an implementation
- **WHEN** a fake adds a precondition, stricter or weaker than its port's
- **THEN** a `design` review reports it as a breach of `CC-LSP`, because no run-time check sees it

### Requirement: A contract does not repeat trust-boundary validation
A contract SHALL NOT duplicate the validation done once at the trust boundary (contracts-in-code
DEC-9, DEC-10).

#### Scenario: A contract that repeats boundary validation
- **WHEN** a contract duplicates the validation done once at the trust boundary
- **THEN** the contract breaks this requirement

### Requirement: Contracts are on in every test run
Contracts SHALL be checked in every test run of a scaffolded project. Whether they run in
production SHALL be a decision the project records as a `DEC-`; the skill SHALL describe the switch
the spike found (a contract is on while `__debug__` holds, so `python -O` turns it off unless it is
declared always on) and SHALL NOT state a production default (owner decision 6; contracts-in-code
DEC-5).

#### Scenario: A broken postcondition in a test
- **WHEN** a test calls a service whose postcondition its result breaks
- **THEN** the test fails at the broken condition, naming it and the offending values

#### Scenario: The production setting
- **WHEN** a project asks whether contracts should run in production
- **THEN** the skill names the switch and asks for a project `DEC-`, recommending neither setting

### Requirement: The scaffold pins the contract library after a spike
Before any pin, a spike SHALL show whether icontract, the contract library the seed chose, works:
on an abstract port method whose contract a fake inherits, on an async function, under the strict
type check, and with its production switch. It SHALL record the answers with running code in
the change's `evidence/`.

#### Scenario: The spike fails on ports
- **WHEN** the spike shows that a fake does not inherit its port's contract
- **THEN** no pin is added, and the EPIC is re-shaped to model invariants and the review regions, as a logged event

### Requirement: The scaffold template pins what the spike confirms
The `project-setup` template SHALL then pin icontract in the runtime
dependencies. It SHALL pin icontract-hypothesis in the test group only if the spike shows that it
works with the pinned Hypothesis (contracts-in-code DEC-2, DEC-6).

#### Scenario: The spike confirms the library
- **WHEN** the spike shows a fake failing its port's inherited postcondition, an async postcondition failing on `await`, a clean strict type check and a working switch
- **THEN** the template pins icontract, and a scaffolded skeleton passes `make check-all`

#### Scenario: The contract strategy plugin breaks the pinned Hypothesis
- **WHEN** the spike shows that installing icontract-hypothesis makes `import hypothesis` fail
- **THEN** the template does not pin it, and the skill names plain Hypothesis tests over contracted functions instead
