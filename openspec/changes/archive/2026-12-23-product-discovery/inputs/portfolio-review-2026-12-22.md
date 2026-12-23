# Portfolio review 2026-12-22: product-discovery

**Secondary input, never groomed.**

## Owner's decision, 2026-12-22

- "look at all existent epics, and using subagents start re-shaping and re-planning get them ready
  for implementation".
- On rule P-0017: "Plan all four now: override P-0017 for this round".
- Main `product-discovery`; nothing absorbed, nothing deferred.

## Changes

| What | Why | Fact it rests on |
|---|---|---|
| `Starts after:` names the files shared with open changes | the line said "other changes may edit" | `mutation-on-changed-code` and `source-changes`, *What Changes* |
| Why: the design skills are "not held by the catalogue", was "no design skill exists" | F-1 missed that they are described elsewhere | `skills/test-strategy/references/ui.md`: "the design skills are external plugins, not in the catalogue" |
| DEC-4, What Changes, Appetite: the kind also touches `check_records.py` and `render_records.py` | the schema alone would leave a screen row unchecked | both scripts name every table in code (`TABLES`, `RELATIONS`, `ROOT_SLOTS`); a run on 2026-12-22 with a `screens.csv` citing `UC-W9` printed nothing and exited 0 |
| DEC-4: the clause on not re-shaping `architecture-records` cut | moot | it is built, merged and accepted (its `evidence/acceptance.md`) |
| No-go "no change to `project-setup`'s scaffold" narrowed to no front-end and no new file | it contradicted DEC-4 | the two scripts are `project-setup` templates |
| `quality/setup-manifest.json` added to What Changes | it goes stale when a script changes | `conformance-and-drift` DEC-8; `architecture-records` D-15 |
| Success measure: the instance validation named as a rejecter | a bad mock instance is stopped by `linkml-validate`, not by a gate or the record check | DEC-6 |
| Success measure, inputs: the screen rows go to the sample project | one sample project serves the initiative | `architecture-records` DEC-13 |
| Demo: the check script runs directly against this repository's schema | `make check-records` fetches a pinned release that lacks the screen kind | `Makefile.tmpl` target `check-records`; the `architecture-records` Demo |
| DEC-5, spec: "at least one" use case id, with a scenario | I-3 of `qa.md` said it, the DEC did not (assumed: I-3 is unconfirmed) | `inputs/qa.md`, Invariants |
| Spec: the kind is rendered as RDF, with a scenario | rendering covers every record kind | `architecture-records` DEC-16 |
| RISK-1 states what is lost | was unverified (F-6) | `gen-typescript` at LinkML 1.11.1 (the local `.venv`) on a scratch schema, 2026-12-22: `pattern`, `minimum_value`, `maximum_value` absent, an enum slot typed `string`; the pinned 1.12.1 is not yet run |
| RISK-4 rewritten | the PLAN now comes before the archive | the owner's decision above |
| Rabbit-hole on the relation: a new slot recommended | `refines` has a narrower meaning as built | `records.yaml`, slot `refines`; `architecture-records` DEC-2 |
| One-line edits of `ui.md` and `living-specification` added to What Changes | the EPIC makes both lines untrue | `ui.md` as above; `skills/living-specification/SKILL.md`: "seven record tables" |
| Modified Capabilities: a delta for `architecture-records` after its archive | two of its requirements list every table, id and relation | `openspec/changes/architecture-records/specs/architecture-records/spec.md` |
| DEC-6: line numbers replaced by section and file | line numbers move | the citing rule of the brief |

## Checked, no change needed

- The seven answers of 2026-12-21 are all in the proposal (*Owner decisions*).
- `SC-` is still free outside this change. The appetite stays `LARGE`.
- `rules-to-checks`: Python rules only, TypeScript is a no-go there; nothing here moves.
- `conformance-and-drift`: only the setup manifest matters here; its profile check reads tier rows,
  and this EPIC adds none (DEC-8).
