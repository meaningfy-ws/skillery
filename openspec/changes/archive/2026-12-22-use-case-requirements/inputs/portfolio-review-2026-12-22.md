# Portfolio review, 2026-12-22: use-case-requirements

Secondary input, never groomed.

## The owner's decision

Owner, 2026-12-22, as relayed by the lead: "look at all existent epics, and using subagents start
re-shaping and re-planning get them ready for implementation"; on rule P-0017: "Plan all four now:
override P-0017 for this round". Main EPIC `use-case-requirements`; nothing absorbed, nothing
deferred. Scope and appetite (LARGE) are unchanged.

## Changes

| What | Why | Fact it rests on |
|---|---|---|
| The `Parked:` line is removed | The EPIC is planned now | The owner's decision above |
| Gate runs 1 to 6 moved to `evidence/clarity-gate-dropped-plan.md`; `clarity-gate.md` says no run yet | The roadmap derives "gated 9.0" from the last run line, and the PLAN it scored is gone | `tools/roadmap/derive.py` (`position`); the PLAN was dropped in commit `96562a35` |
| Header: the shared files are named; the fixture project is cited by path | The fixture exists; two more EPICs edit the same scaffold files | `tests/fixtures/sample-project/`; the headers of `source-changes` and `generated-views` |
| Appetite: four skills and three scaffold templates, not three and one | The count was short | `architecture`, `bdd-gherkin`, `spec-stewardship`, `living-specification`; What Changes |
| Costs and What Changes name `make check-setup` and `quality/setup-manifest.json` | A new scaffold file changes the manifest, and older projects see it as missing | `conformance-and-drift` DEC-7, DEC-8; `tools/setup_manifest.py` |
| DEC-1 cites the `file` pattern; handover line numbers replaced by section names | The record schema already enforces the path | `quality/architecture-records/records.yaml`, class `UseCase` |
| DEC-2 no longer says a Purpose edit is a guard finding | It was true when the file lived in `openspec/specs/` | `check_test_integrity.py`, `K4_GLOBS` |
| DEC-6 says what the guard sees under a projection and under a link | "Does not see a use case edit" holds for the link only | `K4_GLOBS`, `open_change_spec`; spike probe 8 |
| DEC-9 and its spec scenario cover the `UC-1` cell of the architecture index page (assumed) | It links to the skeleton DEC-9 deletes | `skills/project-setup/assets/templates/architecture/modules/architecture/pages/index.adoc` |
| DEC-10: "within its body cap", not "offset" | `living-specification` has room | Its `SKILL.md` is 5,334 bytes against 6,144 |
| DEC-12: at most one present and one not-present row per id; the first use case creates the table | "One row per id" contradicts the built check; the scaffold ships only `drivers.csv` and `decisions.csv` | `check_records.py` (`unique_ids`); `architecture-records` DEC-14; the scaffold's `examples/` |
| The projection requirement and Impact are limited to Standard and Critical | Script has no `openspec/` | `skills/project-setup/scripts/scaffold.sh` |
| What Changes lists files instead of pointing at a PLAN | There is no PLAN | The folder |

## Archived changes this EPIC never named

| Change | Effect here |
|---|---|
| `conformance-and-drift` | The setup manifest (above). A new enforced tier row must have its target in `CHECKS` (`check_profile.py`). |
| `rules-to-checks` | `make check-features` runs pytest-bdd on every feature, tagged ones included (next section). |
| `contracts-in-code` | Each invariant row of the PLAN needs *Kind* and *Home* (`epic-planning`, `references/invariants.md`); the dropped PLAN's rows have neither. |
| `port-contract-tests` | None: a tier row and a script this EPIC does not touch. |

## Probe: a scenario id as a Gherkin tag (2026-12-22)

Run outside the repository with the scaffold's `pytest.ini` and `tests/conftest.py`, pytest 9.0.3 and
pytest-bdd 8.1.0 (the scaffold's pins), Python 3.13. One bound scenario tagged `@UC-W1.E2a`.

| Run | Result |
|---|---|
| The template's `pytest.ini` as is | passes, with `PytestUnknownMarkWarning` for `UC-W1.E2a` |
| The flags of `make check-features` | exit 0, no missing scenario |
| `--strict-markers` given on the command line | collection error: `'UC-W1.E2a' not found in markers configuration option` |
| The id listed under `markers` | passes, no warning |

pytest-bdd turns each tag into a marker. The template lists `--strict-markers` in `addopts`, yet that
run only warned; why was not established. So the tag works today and fails wherever strictness applies.

## Not changed, for the owner

The scaffold's `AGENTS.md`, `MEMORY.md`, `openspec/config.yaml` and `openspec/changes/README.md`
templates also call `openspec/specs/` the durable truth. The proposal never covered them. Assumed:
they stay as they are.
