# Seed: the roadmap says "delivering" for EPICs that are not being delivered

Source: the owner's session, 2026-12-15 (verbatim in substance), after the evidence-scope plan change
merged (PR #585).

> Roadmap label: its status label says "delivering" for deferred or blocked EPICs. Fixing that is a
> change to roadmap-spine's rules. Do you want it as a small follow-up EPIC? — Owner: yes.

## Evidence read

- `tools/roadmap/derive.py:298-311`, `position()`: any checked task box gives `delivering stage k of m`;
  it reads neither the roadmap group nor `starts_after`.
- `tools/roadmap/derive.py:399` and `:609`: two `startswith("delivering")` tests drive the stage chip
  state and the Gantt "active" tag.
- `openspec/specs/roadmap/spec.md:28-42`: the requirement that names the position values.
- `openspec/schemas/roadmap-schema.yaml`: INV-1, no position, score, date or status key in the yaml.
- `openspec/roadmap.yaml:182-185`: `commercial-portfolio` sits in group `deferred-epics`;
  `evaluate-catalogue` starts after `scenario-runner` (`:176-178`).
- `docs/development/roadmap.md` lines 64 and 66 (2026-12-15): `evaluate-catalogue` shows
  `delivering stage 3 of 5`, `commercial-portfolio` shows `delivering stage 1 of 5`.

## Failure case (becomes the acceptance test)

A deferred EPIC with one checked task, and an EPIC with checked tasks whose predecessor is not
archived, both read `delivering`. A reader of the page takes them for work in progress.
