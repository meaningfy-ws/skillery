# Architecture guardrails

Every Meaningfy repo gets `.importlinter` (D7): layering by convention erodes. The layers are
`cosmic-python`'s; the scaffold names the innermost `domain/`, not `models/`;
do not rename it.

With a `package` in `components.csv`, `make architecture-derive` writes `.importlinter`. An
exception is a `depends_on` entry; a shared top-level module (`config.py`) is a row. A hand-written
file is refused: in one change move its rules to the table, run with `OVERWRITE=1` and name
`.importlinter` in a decision line. Ask before a rule the table cannot hold is lost.

Without a `package`, the rest applies.

## When to add tiers

One component: one `layers` contract; the template is exactly this. Several: add tiers over the
per-component layers: 0 `commons` (imports no business component, everyone imports it), 1
foundation, 2 orchestration, 3 entrypoint APIs. A component imports lower tiers only, never a
peer, and declares only the layers it has. A pipeline's DAGs are their
own top-level package, `<pkg>_dags/` (D1).

## The two-step method

First write the dependency spec as `code-anatomy.md`:
overview (root package, components, layers); component inventory (package · tier · layers · exists?);
layer rules; tier rules; global prohibitions (no upward or same-tier imports, no cycles).
Then: `layers` for layer and tier order; `forbidden` (one
contract per source module) or `independence` for peer isolation and for `commons`; `layers` with
`exhaustive = true` to restrict a tier-0 package's layers.

A `layers` tier contract catches a peer import only between `|` siblings,
not between peers on separate lines; add `foundation-peer-isolation-*` contracts for those.

A non-obvious structure (tiers, an excluded package, an exception) is an ADR (`architecture`);
the `.importlinter` comments point to it and `code-anatomy.md`.

## Keeping the contracts living (grooming)

- On a refactor, new component or rename, update `code-anatomy.md` and the contracts in the
  same change; a stale one is a bug. `make check-architecture` fails on an unlisted
  package or an ignored import without a decision comment.
- At a milestone, ask the developer whether the contracts still match the intended
  architecture; remove dead exclusions.
- Never silently weaken a contract to pass a build: say why.
