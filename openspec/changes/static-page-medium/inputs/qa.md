# Q&A record: static-page medium (secondary, never groomed)

Shaped 2026-12-24 by a planner that cannot ask the owner. The seeds settle the scope, so no round
was sent; what the planner assumed is below and goes to the closing decision round.

## What was read

- `seeds/2026-12-24-owner-answers.md`; the `development-styles` archive (`proposal.md`, the seeds,
  `failure-case.md`, `prior-art.md`); the `product-discovery` archive (`proposal.md`,
  `inputs/qa.md`, `evidence/baseline.md`, `evidence/baseline-protocol.md`).
- `openspec/roadmap.yaml`; `openspec/specs/product-discovery/spec.md`.
- `skills/product-discovery/` (`SKILL.md`, `references/stack.md`, the seed form, `prepare_model.py`);
  `skills/development-style/assets/`; `tests/prototype/`, `tests/test_prepare_model.py`.

## Failure case

- F-1 (recorded 2026-12-22, `product-discovery` baseline): with no skill, the agent wrote a static
  HTML page with typed rows and made-up client and clerk names.
- F-2 (read from the files, not yet observed): `product-discovery` offers only the React prototype,
  which needs `npm ci`, a browser download for its test and a dev server; a person who asks for a
  quick static mock has no method. The baseline run of task 1.1 observes it before any edit.

## Assumed, the owner not asked

| # | Assumption | From |
|---|---|---|
| A-1 | A static mock follows the same rules as the React prototype: model first, nothing invented, screen records, fate decision, seed | `development-styles` DEC-1 |
| A-2 | The medium is asked inside discovery, not as a new project-setup question, although the seed says the setup proposes | `development-styles` DEC-2 |
| A-3 | Static is recommended unless the person wants a real backend or to keep the code | "quick and live" |
| A-4 | One check for a static mock, the model step; no type check, lint or browser test | "not more" testing |

## Closing round, answered by the owner 2026-12-24

| Question | Answer |
|---|---|
| When is the medium asked? | A, inside discovery, before the first screen |
| Which medium is recommended? | A, static unless a real backend or kept code is needed |
| What checks a static mock? | B, in the owner's words "Add a browser test per static prototype", with the package install it needs; RISK-1 and RISK-3 mitigated by that test |

This settles A-2 and A-3 as assumed and replaces A-4.

## Invariants

The owner's first fact (status, next, options) applies here (`design.md`, INV-3). The second
(platform state in git) cannot break here: a static mock has no platform.
