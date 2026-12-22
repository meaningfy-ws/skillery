# Spike: the mutation tool (DEC-2)

Run 2026-12-20 by the planner, in a scratch folder outside the repository (`mktemp -d`), every tool
installed with `uv` (`uvx --from <tool>==<pin>` or `uv pip install` into the fixture's own
virtual environment). Nothing was installed in the repository. Every quoted line below is real
output of that run.

## The fixture

A git repository with the scaffold's pins: Python 3.12.3 (the scaffold's default, `scaffold.sh`
`PYVER="3.12"`), pytest 9.0.3 (`pyproject.toml.tmpl`). Branch `develop` holds the base; branch
`feature` changes one function.

- `sample/domain/pricing.py`: `total(price, qty)` returns `price * qty` (unchanged);
  `discount(amount)` gains lines 6 and 7, `if amount > 100: return amount - 10` (the change).
- `tests/unit/domain/test_pricing.py`: `test_total` asserts `total(2, 1) == 2`, which a `*` to `/`
  mutant survives (a survivor on an unchanged line); `test_discount` calls `discount(120)` and
  asserts nothing (the assertion-free test).
- `git diff -U0 develop`: `@@ -5,0 +6,2 @@ def discount(amount: int) -> int:`.

## Versions and licences (PyPI JSON, 2026-12-20)

| Tool | Version | Released | Licence | Status classifier |
|---|---|---|---|---|
| mutmut | 3.10.0 | 2026-12-02 | BSD-3-Clause | 4 - Beta |
| fermut | 0.9.3 | 2026-12-16 | MIT OR Apache-2.0 | 3 - Alpha |
| irradiate | 0.4.3 | 2026-04-05 | MIT | 3 - Alpha |
| crosshair-tool | 0.0.118 | 2026-12-11 | MIT | 3 - Alpha |
| beartype | 0.23.1 | 2026-10-11 | MIT | 5 - Production/Stable |

## Result

| Criterion (DEC-2) | mutmut 3.10.0 | fermut 0.9.3 | irradiate 0.4.3 |
|---|---|---|---|
| 1 Restricts mutation to the lines or modules changed against a base ref | no: no base-ref option; `mutmut run "sample.domain.pricing.*"` takes names, and the untouched `total` is mutated | yes, lines: `--diff-only develop` | yes, functions: `--diff develop`; a survivor on unchanged line 8 of the changed function is reported |
| 2 Runs on Python 3.12 and pytest 9.0.3 | yes | yes | yes, with `--python .venv/bin/python` |
| 3 Leaves the working tree untouched, also when interrupted | yes for the tree; after SIGINT the process did not exit in over 2 minutes | yes | yes |
| 4 One survivor per line with `file:line` | no: names and a function-relative diff | yes, text and JSON | yes, text and JSON |
| 5 Release in the last 12 months, licence compatible with Apache-2.0 | yes | yes | yes (8.5 months) |
| 6 The sample domain layer within 2 minutes (SM-2) | yes, 1.07 s | yes, 1.39 s to 1.47 s | yes, 0.60 s |

**Pinned: fermut 0.9.3.** It meets all six criteria, and it is the only tool whose own filter
keeps exactly the changed lines (INV-2), so the target needs no line filter. irradiate also meets
the six but mutates whole changed functions, so it would need a filter script; mutmut 3 fails 1
and 4, so the fallback rule of DEC-2 was not needed.

## Evidence, per tool

### fermut 0.9.3

`fermut run --diff-only develop` (1.473 s real):

```
SURVIVED  sample/domain/pricing.py:6@113 [boundary-shift] `>` → `>=`
SURVIVED  sample/domain/pricing.py:7@142 [arith-op-swap] `-` → `+`
17 mutants — killed: 0, survived: 13, timeout: 0, skipped: 4 (diff-only 3, ty 1), equivalent: 0, errored: 0  | score: 0.0%
```

The three mutants of unchanged line 2 (`total`) are skipped as `diff-only`, so the survivor on
the unchanged line is never reported. The JSON report (`--json`, `--format json`) holds per
mutant `"status"`, `"mutant": {"file", "line", "original", "replacement", ...}`.

- Scoped to one layer: `fermut run --no-cache --no-history --no-coverage sample/domain --tests
  tests/unit/domain --diff-only develop --json <out>` gives 13 survivors on lines 6 and 7, 1.391 s.
- Exit codes: `a rc=1` with survivors (help: "Without it, any survivor exits 1"); `b rc=0` with
  nothing changed (`--diff-only HEAD`), output `no mutants scored: nothing to mutate in scope`;
  `red rc=3` on a red baseline, output `Error: baseline test suite is not green — aborting before
  mutation.`
- Interrupted: SIGINT at 0.4 s, 0.7 s and 1.0 s, SIGKILL at 0.7 s: each time
  `md5=c4b65a52 status=[?? uv.lock ]`, the same as before the run (`uv.lock` was untracked
  before it). fermut runs each mutant in a per-worker mirror (`--isolation auto`: reflink, else copy).
- It writes `.fermut/` (`last.json`, `ty-cache.json`) at the project root even with `--no-cache
  --no-history`: the scaffold's `.gitignore` needs a `.fermut/` line.
- One mutant was skipped by its `ty` pre-filter (a return value to `None`), counted neither
  killed nor survived.

### irradiate 0.4.3

`irradiate run sample --diff develop --python .venv/bin/python` (0.598 s real):

```
    sample/domain/pricing.py:6  replaced `>` with `>=`  [sample.domain.pricing.x_discount__irradiate_2]
    sample/domain/pricing.py:8  replaced `amount` with `None`  [sample.domain.pricing.x_discount__irradiate_12]
```

Line 8 (`return amount`) is not a changed line. Without `--python`: `Error: pytest not found in
'/home/lps/.cache/uv/archive-v0/.../bin/python3'`. Interrupted at 0.2 s, 0.35 s (SIGINT) and
0.35 s (SIGKILL): `md5=c4b65a52 status=[?? uv.lock ]`. It writes `mutants/` and `.irradiate/`.

### mutmut 3.10.0

Needs `[tool.mutmut] source_paths`; without it: `FileNotFoundError: Could not figure out where the
code to mutate is.` Run per changed module, `mutmut run "sample.domain.pricing.*"` (1.074 s real),
then `mutmut results`:

```
    sample.domain.pricing.x_total__mutmut_1: survived
    sample.domain.pricing.x_discount__mutmut_1: survived
```

`mutmut show` prints a diff whose line numbers count from the function (`@@ -1,4 +1,4 @@`), not
`file:line`. A stale `mutants/` folder left by irradiate broke it: `KeyError:
'estimated_durations_by_key'`. SIGINT at 0.3 s: the process stayed alive with defunct children for
over 2 minutes until killed; the tree after it, and after SIGKILL at 0.6 s (`KILL rc=137`), was
clean (`status=[]`).

## Marker

fermut 0.9.3 honours `# fermut: ignore`, not `# pragma: no mutate`. On a copy of the fixture with
the marker on line 6:

- `# fermut: ignore`: `9 mutants — killed: 0, survived: 5, ... skipped: 4 (diff-only 3, ty 1)`
  (line 6's mutants gone);
- `# pragma: no mutate`: `17 mutants — killed: 0, survived: 13, ...` (no effect).

fermut's own help says `migrate` rewrites `# pragma: no mutate` markers to `# fermut: ignore`.
`integrity-guard` counts `fermut: ignore` (handed over in `evidence/decisions-log.md`).

## Invocations

On a copy of the fixture with `sample/domain/contracted.py`: `capped_discount` with
`@icontract.require(lambda amount: amount >= 0)` and `@icontract.ensure(lambda amount, result:
result <= amount)`, wrong on purpose (`amount + 10` above 100); `typed_total` returning a `str`
for an `int` hint, with a test that calls it.

- CrossHair (3.090 s real, z3-solver downloaded on first run):
  `uv run --with crosshair-tool==0.0.118 --with icontract==2.7.3 crosshair check
  --analysis_kind=icontract --per_condition_timeout=5 sample.domain.contracted` printed
  `/tmp/.../sample/domain/contracted.py:5: error: false when calling capped_discount(101) (which returns 111)`.
- beartype's import hook, no plugin: `uv run --with beartype==0.23.1 python -c "from beartype.claw
  import beartype_package; beartype_package('sample'); import pytest, sys;
  sys.exit(pytest.main(['-q', 'tests']))"` printed `E   beartype.roar.BeartypeCallHintReturnViolation:
  Function sample.domain.contracted.typed_total() return '6' violates type hint <class 'int'>, as
  str '6' not instance of int.` and `1 failed, 2 passed in 0.06s`.
- The same through the plugin `pytest-beartype==0.3.0` (`pytest --beartype-packages=sample`)
  gave the same violation; not pinned, since the hook needs no second package.

In a scaffolded project icontract comes from the runtime dependencies `contracts-in-code` pins, so
the CrossHair target adds only `crosshair-tool`.

## Re-run 2026-12-22

On a project scaffolded that day with `--assurance critical`, with the fixture's `pricing.py` and a
`test_discount` that asserts `isinstance(discount(120), int)`; the base ref was the merge base:

`fermut run --no-cache --no-history --no-coverage --python <venv python> sample/domain --tests
tests/unit/domain --diff-only <merge base> --pytest-arg=--hypothesis-profile=gate --json <out>`

- fermut 0.9.3 and 0.10.0 (released 2026-12-21): both 13 survivors, on lines 6 and 7, exit 1, about
  3 s, with the same JSON fields. Only `.fermut/` shows in `git status`. `--pytest-arg
  --hypothesis-profile=gate`, without the equals sign, does not parse.
- 0.10.0, `--diff-only HEAD`: nothing scored, exit 0.
- An expression over several lines with only its last line changed: both versions report survivors on
  that line only. When the whole expression changed, `original` and `replacement` hold line breaks.
- CrossHair 0.0.118 on a domain module without contracts: `WARNING: Targets found, but contain no
  checkable functions.`, exit 0, 3.3 s.
- beartype 0.23.1 with `-m "unit or feature"`: 8 passed.

## Run with a kill

2026-12-22, the same project, plus a changed function `fee(amount)` with `return amount + 5` on line
12 and the test `assert fee(10) == 15`. A throwaway runner of the shape of design D-2 was called
through a make target: `uv run --with fermut==0.9.3 python -m tests.mutate_changed develop HEAD`.

- 0.9.3: `mutation: 1 changed files, 5 killed, 13 survived, 0 undecided`; the 13 survivors are on
  lines 6 and 7, none on 12; 2.1 s; the hash of `uv.lock` is the same before and after.
- The same output on Python 3.11.15 with the packages the CI job installs, plus fermut 0.9.3
  (without `linkml`), run locally, not in CI.
- `--no-fail`: survivors exit 0. A base that does not exist, and a red baseline, exit 3 with an
  `Error:` line on stderr; a wrong option exits 2.
- Every test slowed past `--timeout 1`: 0.9.3 and 0.10.0 both exit 0 with `'killed': 0, 'survived':
  0, 'timed_out': 18` and `'mutation_score': 100.0`, so an empty survivor list alone says nothing.
- SIGINT after 2 s, 0.9.3 and 0.10.0: the source file's hash and `git status` unchanged, save
  `.fermut/`. A red baseline on 0.10.0: the same `Error: baseline test suite is not green`.
- A source file that differs from the head of the range: the runner exits 2 and names it.
- 0.10.0 on the same files (`inputs/fixture.md`): the same 13 survived and 5 killed.
- A comment-only change, 0.9.3 and 0.10.0: exit 0 and a JSON report is written, with `'killed': 0,
  'survived': 0, 'timed_out': 0, 'errored': 0`; the runner prints `1 changed files, 0 killed, 0
  survived, 0 undecided`.
- Signals once the first mutant runs, 0.9.3: a test logs each start to a file outside the tree, and
  SIGINT or SIGKILL goes to the process group at the second line (3.1 s and 3.4 s, with each test run
  slowed by 1 s). `git status` shows only `.fermut/` added in both cases.
- Not run on 0.10.0: SIGKILL and the marker. No mutant ended as errored in any run.

## Pin re-check, task 1.1

**2026-12-22: fermut 0.10.0 (released 2026-12-21, MIT OR Apache-2.0, the newest on PyPI) meets all
six DEC-2 criteria; it is the pin.** Fixture of `inputs/fixture.md` on a fresh Critical skeleton,
Python 3.12.3, pytest 9.0.3.

| Criterion | Result |
|---|---|
| 1 changed lines only | holds: 13 survivors on lines 6 and 7, 5 killed on 12, `total`'s line skipped as `diff-only`; a comment-only change writes a report with 0 killed, survived, timed out, errored, exit 0 |
| 2 Python 3.12, pytest 9.0.3 | holds |
| 3 tree untouched | holds: SIGINT (exit 130) and SIGKILL, sent to the process group once the first mutant ran; only `.fermut/` added, source hash equal |
| 4 one survivor with `file:line` | holds: JSON `status`, `mutant.file`, `line`, `original`, `replacement` |
| 5 release and licence | holds: see above |
| 6 within 2 minutes | holds: 4.1 s |

A red baseline exits 3 with `Error: baseline test suite is not green`; survivors exit 1, or 0 with
`--no-fail`; `# fermut: ignore` on line 6 removes that line's mutants (13 survivors become 5).

## Not checked

- Offline runs: every install needed PyPI; a machine without it cannot run any of the three tools
  or CrossHair (z3-solver, 38.5 MiB, is fetched on first use).
- A real Critical-tier project: none exists yet (RISK-6); the timing is the fixture's only.
- Whether `--diff-only <ref>` compares against `<ref>` or the merge base: the fixture's base is an
  ancestor of HEAD, where both agree. The target passes the merge base (design D-2).
