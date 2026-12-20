> Derives from: EPIC `strict-typing` (`proposal.md`, DEC-1 to DEC-10).

## Context

Skillery has no mypy; real runs happen only in a scaffold (D-3).

## Decisions

### D-1 The mypy template
`[mypy]`: `python_version = <<PYTHON_VERSION>>`, `mypy_path = .`, `explicit_package_bases`,
`namespace_packages`, `strict`, `warn_unreachable` (all `True`), `plugins = pydantic.mypy`,
`enable_error_code = ignore-without-code, redundant-expr, truthy-bool, possibly-undefined`,
`pretty = False`, `show_error_context = False`. `[pydantic-mypy]`: `init_forbid_extra`,
`init_typed`, `warn_required_dynamic_aliases`, all `True`. `[mypy-tests.*]`:
`disallow_untyped_defs = False`. The lines `strict` implies go; the commented override example
stays. No new pin: pydantic arrives through `linkml` (dev group). Two template comments: no
pydantic, drop the plugin lines; generated code gets an override citing a decision id (DEC-6).

### D-2 Targets and rows
`typecheck` runs `uv run mypy $(PACKAGE_NAME) tests`; `CHECKS` untouched. Pyright:
`typeCheckingMode = "off"`, `include` kept. The Narrow checks row gains `uv run mypy <edited
modules>` (package and `tests/`, never `scripts/`), under 60 bytes.

### D-3 The strict probe fixes skeleton files, never the config
Scaffold product and library in temporary folders, `make install`, `make typecheck lint`, annotate
each file named. An untyped third-party package gets one `[mypy-<package>.*]`
`ignore_missing_imports = True` override with a reason comment. Over three files: a `D-n` split.

### D-4 The ty spike
Two repositories (Q3), temporary copies at a recorded commit. One added module seeds five
defects: no annotations; wrong argument type; missing attribute; `X | None` used as `X`; a
Pydantic model given an unknown field. mypy (D-1) and ty (latest 1.x, rules of its "coming from
mypy" page) run; recorded: counts, seeded defects flagged, up to 20 ty-only diagnostics classed
true or false, median of three warm runs on three modules. `checker to pin: ty` only if, on both,
ty flags all five, has no false positive and is faster; else `mypy`.

### D-5 The token baseline
`session_digest.py --days <days since the EPIC's first session> --out <folder outside git>`, then `epic_report.py`. For the named EPIC
(Q4): stages; per stage, calls and tokens (cache read, cache write, output; `epics.tsv` totals over
stages) and cost (`phases.tsv`); the guessed share (`signals.txt`). Numbers and command lines only.

### D-6 The rewritten test
The pyright template test asserts the table, for Serena, with `off`.

### D-7 The ratchet step
Asset `T/root/mypy-ratchet.ini` (not rendered): a comment (keep the template's
`[mypy]`, run `make typecheck`, list each module with findings; a module leaves in the change that
cleans it, none is added; `integrity-guard` checks), then the section below (mypy refuses
per-module `strict`). *2. Plan* step 6 (step 5 today; `test-setup-lanes` adds step 1) ends "add
strict mypy by ratchet (`assets/templates/root/mypy-ratchet.ini`)."

```ini
[mypy-orders.legacy.billing,orders.legacy.export]
# Ratchet, issue #123 -- remove a module once clean; never add one.
disallow_untyped_defs = False
disallow_incomplete_defs = False
disallow_untyped_calls = False
disallow_any_generics = False
warn_return_any = False
```

### D-8 Prose bytes (decision 10)
`project-setup` body plus references, net -7: +26 `` `# type: ignore[<code>]` `` in
`config-files.md` *Suppressions*; +61 D-7's step clause; -94 the `config-files.md` *Hooks* line
(the pre-commit template says it). `SKILL.md` untouched.

## Algorithm / approach

Skeleton `orders`, new `orders/pricing.py` with `def total(lines): return sum(lines)`. Builder's
narrow check `uv run mypy orders/pricing.py` and `make typecheck` both print:

```text
orders/pricing.py:1: error: Function is missing a type annotation  [no-untyped-def]
Found 1 error in 1 file (checked <n> source files)
```

`# type: ignore` fails `make lint` (`PGH003`); `# type: ignore[no-untyped-def]` fails
`check-semgrep`; adding `  # -- legacy signature, issue #9` passes both (mypy rejects a bare ` -- `).

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Relax a strict flag in a template | Annotate the skeleton file (D-3) | Agents copy templates |
| `[mypy-mod] strict = False` | Relax flags one by one (D-7) | mypy refuses it |

## Invariants

Source: the seed's WP 1 (one checker) and WP 9 (one line).

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Every mypy error in a scaffold prints as one line | holds: the error line above; breaks: `pretty = True` | create: `scaffold.sh` render; update: a template edit; replace: `scaffold.sh --force`; delete: none; bulk or import: a migrated `[tool.mypy]` block; internal: none | create, replace: 2.1's render test; update: 2.1's template test; bulk or import: 2.9's asset test (no `pretty`, keep `[mypy]`) |
| INV-2 | One checker gives a type verdict | holds: pyright `off`; breaks: pyright `basic`, or the table removed (`standard`) | create: render; update: a template edit; replace: `--force`; delete: removing the table; bulk or import: none; internal: none | create, update, replace, delete: 2.3's test asserts the table with `off` |

## Error matrix

| Failure mode | Detected by | Handling |
|---|---|---|
| `make install` fails | probe | report `blocked` |
| `Error importing plugin "pydantic.mypy"` | probe, exit 2 | check `uv sync --all-groups` ran; D-1 comment |
| Untyped test package (`import-untyped`) | probe | D-3 override |
| `Duplicate module named "conftest"` | probe | fix the module mapping, a `D-n` |
| ty or a repository fails to run | spike | `not run: <reason>`, pin mypy |
| Over half the EPIC's cost guessed | `signals.txt` | record it; the owner may name another EPIC |

## Risks / Trade-offs

| Id | Risk | Likely, impact | Response |
|---|---|---|---|
| RISK-1 | Existing repositories flood with errors | likely, high | ratchet (D-7) |
| RISK-2 | No pydantic in the environment | possible, medium | D-1 comment |
| RISK-3 | Untyped test packages | possible, low | D-3 |
| RISK-4 | Inconclusive spike | possible, low | mypy stays |
| RISK-5 | Shared-file rebases | certain, low | second to land rebases |
| RISK-6 | The ladder says "lint", the row names types | certain, low | accepted (decision 12) |
| RISK-7 | Parallel `.mypy_cache` writes | rare, low | one re-run |
| RISK-8 | Raising `QUALITY_VERSION` fails reasonless `type: ignore[code]` | likely, low | accepted; the changelog says so |
| RISK-9 | Pyright `off` stops reporting undefined names | possible, low | 2.10 checks; else to the owner |

## Open Questions

Open inputs: **Q3** the two spike repositories (1.2 waits); **Q4** the archived EPIC
for the baseline (1.1 waits; stage 2 merges after it).
