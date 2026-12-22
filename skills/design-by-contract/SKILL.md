---
name: design-by-contract
description: "Use when a task names an INV- row or a port, or its fake, and a Python contract must be placed or kept: 'add a postcondition for INV-3', 'where does this invariant live', 'a fake returns the wrong object, which contract catches it', 'an adapter adds a precondition'. Not for layers (cosmic-python) or legal contracts."
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: python
  type: practice
  stage: build
  maturity: experimental
---

# Design by contract

An agent asked to keep an invariant adds a check inside the function, or a contract on every
function "for confidence". Wrong: the check hides the breach in one body and the ceremony buries the
contracts that matter. This skill puts each contract where its caller sees it, in the cheapest form
that can express it: a type, then a model constraint, then a pre- or postcondition, then a property test.

## Quick Start

Task: "INV-2: the order repository returns the order asked for, or nothing."

1. INV-2 relates input to output on a port, so it is a postcondition: `@icontract.ensure` above
   `@abc.abstractmethod` on `OrderRepositoryABC(icontract.DBC)`, its description starting `INV-2:`.
2. The fake and the real adapter add nothing; both inherit it. A fake returning another order fails
   with INV-2, at the broken condition.
3. A plain `@given` test drives the contracted function and shows the failure.

## Rules

- **Rule 1, type before contract.** A constraint a type can carry (`Enum`, `Literal`, `Annotated`) is a type. A contract states a relation between values, or between input and output.
- **Rule 2, one home per invariant.** Each `INV-` row maps to one model validator or one contract, and to its property test. A cross-aggregate row lives in the service that spans them; the aggregate's own row, in its model. The description starts with the id.
- **Rule 3, what, never how.** A condition does no I/O, has no side effect and calls queries only (`BP-COMMAND-QUERY`). Keep it constant time, or mark it slow.
- **Rule 4, blame.** A broken precondition is the caller's bug, a broken postcondition the supplier's. Input is validated once at the trust boundary (`BP-VALIDATE-AT-BOUNDARY`); a contracted body never re-tests its own precondition, and a precondition names only arguments and public queries of the port, so the caller can check it.
- **Rule 5, contracts are inherited.** The port carries them; an implementation adds no precondition. icontract ORs an added precondition with the port's, so a stricter one is never checked and a weaker one lets a test pass a call the port refuses; only review sees it (`CC-LSP`). A condition mypy must check is a typed named function, as mypy skips a lambda's body.
- **Rule 6, on in every test run.** Whether contracts run in production is a project decision, a `DEC-`; this skill sets no default. The switch is in `assets/examples.md`, *The production switch*. An async contract runs on `await`, not on the call.
- **Rule 7, never weakened to pass a build.** Removing or loosening a contract needs a decision id (`AP-CONTRACT-WEAKENED`).
- **Rule 8, only what a row names.** A contract is for an `INV-` row, an error-matrix row or a port. None on a concrete adapter, a private helper or a test.

A history invariant (a status only moves forward) is a postcondition over the old value, from
`@snapshot`, tested by a stateful property; a value object is frozen. The exception set of a port
belongs to `port-contract-tests`.

## Entries

The four entries this skill owns; `cosmic-python` owns the rest of the catalogue.

| id | Entry | Checked by |
|---|---|---|
| `BP-CONTRACT-AT-PORT` | The abstract port carries the pre- and postconditions, in `icontract.DBC`; its fake and its adapter inherit them. | review only, because placement is a judgement |
| `BP-INVARIANT-IN-MODEL` | An invariant of one aggregate is a model validator on the strict base, not a service contract. | review only, because the home is a judgement |
| `BP-COMMAND-QUERY` | A function changes state or returns a value; a contract condition calls queries only. | review only, because side effects need a reader |
| `AP-CONTRACT-WEAKENED` | A contract is removed or loosened with no decision id. | make `check-integrity`; Semgrep `mfy-contract-violation-caught` (partial: a weakened condition is reviewed) |

## Assets

`assets/contract-forms.md` is the form per layer; `assets/examples.md` holds the snippets the spike ran.

## Boundary & Related Skills

**Owns:** where a contract goes and in which form, the eight rules, the four entries above, the
aggregate rule for an invariant's home.

**Does not own:** the layers and the rest of the catalogue (`cosmic-python`); the invariant table of
a PLAN (`epic-planning`); legal contracts (`contract-practice`); a port's exception set and shared
suites (`port-contract-tests`); the review itself (`meaningfy-code-review`).

**Related:** `cosmic-python`, `epic-planning`, `meaningfy-code-review`, `test-strategy`.
