# Portfolio review, 2026-12-22: source-changes

**Secondary input, never groomed.**

## Decision

The owner, 2026-12-22: "look at all existent epics, and using subagents start re-shaping and
re-planning get them ready for implementation"; on rule P-0017: "Plan all four now: override P-0017
for this round". For this EPIC, as relayed by the lead: main `source-changes`; nothing absorbed,
nothing deferred.

## Changes

| What | Why | Fact it rests on |
|---|---|---|
| Header: "Parked" replaced by a status line | The EPIC is planned in this round | The owner's override of P-0017 |
| `Starts after:` says where each predecessor stands (same four ids) | Two are archived, one is built, one is not | `openspec/changes/archive/2026-12-20-integrity-guard`, `2026-12-22-conformance-and-drift`; `architecture-records` `handover.md`; `use-case-requirements` has no PLAN |
| Shared files: only `mutation-on-changed-code`, on `Makefile.tmpl` and `scaffold.sh` | The other changes named are archived or start after this one | `contracts-in-code` archived 2026-12-21; the PLAN of `mutation-on-changed-code` does not name `check_test_integrity.py` |
| Why: `check-records` exists and does not close the gap | The records check was unbuilt at shaping | `check_records.py` as merged; the guard's `findings()` returns nothing for a table, `readers.txt` or a model file (run 2026-12-22) |
| Success measure: the fixture's real content; three checks named; baseline re-dated | The fixture holds no page, model or change folder, and DR-2 and DR-7 are planned by `add-rate-limit` | `tests/fixtures/sample-project/` |
| DEC-4 and a No-go: PR #767 is merged | It was a condition | Merge commit `3ecd1aa9`; `open_change_spec()` |
| DEC-8: the changes folder is an optional argument | The built script takes exactly two arguments, and the valid-set scenario of `architecture-records` runs without a changes folder | `check_records.py` `main()`; its spec, "The check validates what exists" |
| DEC-9: `MODEL_DIR` is new and serves the `linkml-engineering` recipe | The scaffold's Makefile has no model recipe | `Makefile.tmpl`; `generation-and-templates.md` |
| DEC-9, Impact, spec: two `check-setup` lines, not one, after a release | The manifest lists `model/.gitkeep` and `model/schema.yaml` and is read from the `releases` branch | `quality/setup-manifest.json`; `SETUP_MANIFEST_URL` |
| Appetite: four skills, not five; the navigator's page and tests, UC-W20, the manifest and `test_conformance.py` added to What Changes | A search for `model/` finds them; `cosmic-python` names only the make target | `docs/environment/navigator.md`; `modelling-workflow.test.ts`, `phase.test.ts`; `use-cases/UC-W20-conceptual-modeller.md` |
| DEC-10: the rule of change names no merge of deltas other than the spec deltas | The living spec forbids one in that skill, and the delta of `use-case-requirements` keeps that ban while lifting the one on a source-folder path | `openspec/specs/living-specification/spec.md`, "The table of homes states what is true today", and that delta |
| DEC-13: VERY LARGE, two capabilities | The appetite grew on 2026-12-21; one MODIFIED delta is new | `proposal.md`, Appetite |
| DEC-1, DEC-14: cite `architecture-records` DEC-14, DEC-15 and `architecture/readers.txt` | Both are built | `check_records.py` `unique_ids()`, `unlisted_readers()` |
| New delta `specs/test-integrity-guard/spec.md` and its Modified Capabilities line | The living spec says only an open change's files lift a finding, which DEC-4 changes | `openspec/specs/test-integrity-guard/spec.md` |
| Section "Assumed from `use-case-requirements` (not built)" | That EPIC is not built and is being re-shaped | Its `proposal.md`, read 2026-12-22 |
| Rabbit-hole: files generated beside the model | `model/generated/` moves into the watched folder | `generation-and-templates.md`, the Neo4j example |
| Impact: code projects only | A doc-only scaffold gets no quality scripts | `scaffold.sh`, the `CODE` guard |
| Spec examples: ADR-0001 and ADR-0002, the real page name | The fixture has only ADR-0001 | `decisions.csv` of the fixture |

`rules-to-checks` and `port-contract-tests`, archived since shaping, change nothing here: they added
rows, rules and targets beside the ones this EPIC adds, and none reads `architecture/`.
