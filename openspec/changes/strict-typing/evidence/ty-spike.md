# The ty spike (task 1.2, D-4, DEC-8)

Run 2026-12-20, from temporary copies in `/tmp/ty-spike` made with `git archive` (outside git; no commit, no branch in either repository).

| Repository | Commit |
|---|---|
| skillery (`agent-skills`) | `4e8a18fee0453aad4bc1aa6bd8e4a1606819127b` (`origin/develop`) |
| rdf-persistence (meaningfy-ws) | `67e02ef91d9c57d19e37285eeb325f0cfd4da66c` (`develop`) |

Tools: mypy 2.5.0, ty 1.5.0 (latest 1.x), in a venv per copy (rdf-persistence: `uv sync --all-extras --all-groups`, then mypy raised to 2.5.0; skillery: pyyaml, jsonschema, pydantic and stubs).

## Commands

- Seeded module `seed.py` copied to `tools/spike_seed.py` (skillery) and `rdf_persistence/spike_seed.py` (rdf-persistence). Five defects: line 5 no annotations; 13 wrong argument type; 20 missing attribute; 25 `str | None` used as `str`; 32 unknown field on a Pydantic model.
- mypy: `.venv/bin/mypy --config-file /tmp/ty-spike/mypy-spike.ini <tools | rdf_persistence>`. The config is D-1 as written (strict, `warn_unreachable`, pydantic plugin with `init_forbid_extra`, the four extra error codes, `pretty = False`), plus `exclude = (^|/)generated/`.
- ty: `.venv/bin/ty check <tools | rdf_persistence> --output-format concise`, default rules (no rule overrides; ty has no "disallow untyped defs" rule, as its "coming from mypy" page says).
- Timing: `time.sh`, one warm-up then three timed runs per module, median in ms, wall clock (`date +%s%N`).

## Counts

| | skillery mypy | skillery ty | rdf-persistence mypy | rdf-persistence ty |
|---|---|---|---|---|
| Diagnostics | 337 errors, 30 files, 48 sources | 23 | 279 errors, 129 files, 319 sources | 218 |

The rdf-persistence ty count includes `generated/` code (ty was not told to exclude it; mypy was). mypy's counts include `import-untyped` and `type-arg` noise from the unmodified repo configs being replaced by D-1.

## Seeded defects flagged

| Defect | mypy (both repos) | ty (both repos) |
|---|---|---|
| 1 no annotations | flagged `no-untyped-def` | **not flagged** |
| 2 wrong argument type | flagged `arg-type` | flagged `invalid-argument-type` |
| 3 missing attribute | flagged `attr-defined` | flagged `missing-attribute` |
| 4 `X \| None` used as `X` | flagged `union-attr` | flagged `missing-union-attribute` |
| 5 unknown Pydantic field | flagged `call-arg` | flagged, as a warning, `pydantic-discarded-extra-argument` |
| Total | 5 of 5 | 4 of 5 |

## ty-only diagnostics

A ty-only diagnostic is a ty line (file and line) with no mypy line at the same place: skillery 3, rdf-persistence 193 (many follow from linkml being untyped for mypy here, so mypy sees `Any`). Class is the builder's reading of the code, not an upstream confirmation. Up to 20 per repository, in file order.

skillery (3):

| Location | Class | Why |
|---|---|---|
| `tools/bundle_gen/gen.py:252` `append` on a `str`/`dict` union | true | `manifest` mixes value types; the inferred union is real |
| `tools/roadmap/derive.py:99` `_cycle_errors(deps)` found `dict[.., None \| ..]` | **false** | `setdefault(key, value)` never stores `None`; ty picked the one-argument overload |
| `tools/scenarios/home.py:243` deprecated `contextmanager` return type | true | valid deprecation notice |

rdf-persistence (first 20 of 193):

| Location | Class |
|---|---|
| `access/adapters/jwks.py:259` object not iterable | true |
| `access/adapters/jwks.py:47` possibly-missing submodule `jwt.algorithms` | **false** (works at runtime) |
| `access/domain/generated/rp_access.py:115` incompatible mutable override | true, in generated code |
| `access/services/guard.py:189` deprecated `contextmanager` | true |
| `access/services/slot_rules.py:118`, `:120` (two), `:62`, `:95` | true (`ClassDefinition \| None`, dict-or-model unions) |
| `api/entrypoints/aggregate_openapi.py:279` `str` for `ElementName` | true (strict, harmless at runtime) |
| `api/entrypoints/caller_sessions.py:64`, `kit_collaboration.py:45` and `:166`, `kit.py:571`, `mcp_server.py:223`, `service_startup.py:36` deprecated `asynccontextmanager` | true |
| `api/entrypoints/kit_arguments.py:70`, `kit_lookup.py:144`, `api/services/document_classes.py:106` | true (`ClassDefinition \| None`) |
| `api/entrypoints/kit_wiring.py:229` `WriteGuards` for `WriteGuard \| None` | unverified (a Protocol mismatch; not traced) |

Result: at least one false positive on each repository (`derive.py:99`, `jwks.py:47`).

## Speed: median of three warm runs, three modules each (ms)

| Repository | Module | mypy | ty |
|---|---|---|---|
| skillery | `tools/skill_inventory.py` | 79 | 34 |
| skillery | `tools/roadmap/derive.py` | 99 | 42 |
| skillery | `tools/repo_lint/lint.py` | 93 | 50 |
| rdf-persistence | `rdf_persistence/api/services/document_classes.py` | 176 | 71 |
| rdf-persistence | `rdf_persistence/access/services/slot_rules.py` | 169 | 67 |
| rdf-persistence | `rdf_persistence/access/adapters/jwks.py` | 160 | 74 |

ty is faster on all six; mypy ran with a warm cache.

## Verdict (D-4 test)

`ty` only if, on both repositories, it flags all five, has no false positive and is faster. It is faster, but flags 4 of 5 (it has no rule for missing annotations) and has a false positive on each repository.

checker to pin: mypy
