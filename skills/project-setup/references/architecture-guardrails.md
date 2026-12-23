# Architecture guardrails

Every Meaningfy repo gets `.importlinter` (D7): layering by convention erodes. The layers are
`cosmic-python`'s; the scaffold deliberately names the innermost one `domain/`, not `models/`;
do not rename it.

With a `package` in `components.csv`, `make architecture-derive` writes `.importlinter`; the tiers,
steps and contracts below are for a project without one. An exception is a `depends_on` entry; a
shared top-level module (`config.py`) is a row.

## When to add tiers

One component: one `layers` contract; the template is exactly this. Several business components: add tiers over the
per-component layers: 0 `commons` (imports no business component, everyone imports it), 1
foundation, 2 orchestration, 3 entrypoint APIs. A component imports lower tiers only, never a
same-tier peer or a higher tier, and declares only the layers it has. A pipeline's DAGs are their
own top-level package, `<pkg>_dags/` (D1).

## The two-step method

First write the dependency spec as `code-anatomy.md`:
overview (root package, components, layers); component inventory (package · tier · layers · exists?);
layer rules; tier rules; global prohibitions (no upward or same-tier imports, no cycles).
Then: `layers` for layer and tier order; `forbidden` (one
contract per source module) or `independence` for peer isolation and for `commons`; `layers` with
`exhaustive = true` to restrict a tier-0 package's layers.

The gotcha: a `layers` tier contract catches a same-tier peer import only between `|` siblings
(independent), not between peers on separate lines; add `foundation-peer-isolation-*` contracts for those.

A non-obvious structure (tiers, an excluded package, an exception) is an ADR (`architecture`), and
the `.importlinter` comments point to `code-anatomy.md` and the ADR.

## Keeping the contracts living (grooming)

- On every refactor, new component or rename, update `code-anatomy.md` and the contracts in the
  same change; an out-of-date contract is a bug. `make check-architecture` fails on an unlisted
  package or an ignored import without a decision comment.
- At a natural review point, ask the developer whether the contracts still match the intended
  architecture; remove dead exclusions.
- Never weaken a contract silently to pass a build: change it deliberately and say why.
