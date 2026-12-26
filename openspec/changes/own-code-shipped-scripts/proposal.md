# EPIC: Bring the scripts we ship to the house standard

**Parents:** seed `inputs/seeds/owner-seed.md`; issue 691 (second half); `own-code-gate` DEC-3, DEC-4, DEC-6; answers `inputs/qa.md`
**Starts after:** `own-code-gate` archived
**Extends:** the Ruff list of `own-code-gate` (DEC-3); the cleaning method of `own-code-repository-tools` (D-4, D-5, D-9); the contract suite shape of `skills/project-setup/assets/templates/quality/check_port_contracts.py`; the pinned mutation tool `fermut`

## Why

Two thirds of skillery's product Python runs in other repositories, as checks in every scaffolded
project's gate and as scripts that claim worktrees and merge code unattended. It does not meet the
standard we ask of those projects. Measured on 2026-12-26 with the gate as delivered: 60 of the 70
Python files under `skills/` are on the gate's Ruff list, which hides 596 findings (399 of them
magic values), and none of the 7 ports of the two shipped packages has a contract
(`evidence/baseline.md`).

It matters more here than in `tools/`: a fault made while cleaning a shipped script is silent in
every project that holds a copy.

## Appetite

**MEDIUM**, shrunk from LARGE: one concern, the shipped scripts leave the Ruff list, applied to 60
files in 13 pull requests, and one small addition, seven contract suites. The strict type check
of `skills/` is cut (DEC-1). No boundary moves and no script changes what it does. A stage not
reached leaves its files listed and the close names them; the appetite does not grow.

## Kind

development

## Solution outline

1. Each script's changed lines are tested before they change: a test of the present behaviour for
   each line no test runs, and for the five unattended scripts a mutation run as well (DEC-3).
2. Each script is cleaned until its key leaves the Ruff list, or holds only the codes that have no
   fix which keeps behaviour (DEC-1).
3. Each of the 7 ports of `platform_state` and `portfolio` gets one shared contract suite, which the
   tests of every adapter and fake inherit (DEC-2).
4. The work goes skill by skill, the helpers with few users first and the unattended scripts last,
   each of those alone in its pull request (DEC-4, DEC-5).
5. The changelog names every changed file that a scaffold copies.

## Success measure

Measured with the gate's pinned Ruff on the commit that closes the EPIC, against the baseline of
2026-12-26 in `evidence/baseline.md`.

| Measure | Baseline | At the close |
|---|---|---|
| Files under `skills/` with a key in the Ruff list | 60 of 70 | only the files `evidence/close.md` names, each code with its reason (DEC-1); 18 are known now |
| Findings those keys hide | 596 | the 27 of `TID251` and `BLE001`, the 2 of `N802`, and those the close names one by one: a printed exception name, a signature a test calls, a fix a script's lowest Python forbids |
| `PLR2004` in a key under `skills/` | 54 keys, 399 findings | 0, but a file of a stage not reached |
| Ports of the two packages with a contract suite that every adapter and fake inherits | 0 of 7 | 7 of 7 |
| Imports from outside the standard library, per script | today's set | the same set |
| Shipped files: path, name and command line | today's | the same |
| Tests passed in the full suite | the count at each stage's base | the same or more, none removed or changed but DEC-7's line |

Must not be used to reach it: a `noqa` or an `Any` added to silence a finding; a changed expected
value in an existing test; a removed test; settings looser than the scaffold's; a key added.

## Demo

The owner sees that the keys for `skills/` in `ruff.toml` hold only the codes above, adds a magic
value to `rules.py` and sees `make validate` name the line. They make one fake return the wrong
kind of object and see its port's contract suite fail. They then run the unattended lead's precheck in its read-only form on this repository,
once from the installed release and once from the checkout's scripts, and see the same line and
the same exit code.

## Key decisions

- **DEC-1** "The standard" needs a finish line that a check keeps. A shipped script is at the
  standard when its key has left the gate's Ruff list with its behaviour unchanged, or holds only
  codes that no behaviour-keeping edit removes (`own-code-repository-tools` D-9). Because:
  - the Ruff list is the only list the gate keeps for `skills/`: the type check covers `tools/`
    alone, and its settings test fails when `files` is widened to `skills`
    (`own-code-repository-tools` D-11);
  - a type check of `skills/` would be a new check of some 50 separate runs, since the scripts are
    not one importable package, and it reports about 1,100 to 1,800 errors, two to three times the
    Ruff findings;
  - long and complex functions are already held by the gate's `C901`, `PLR0912` and `PLR0915`, so
    a separate count of functions over 50 lines, which no check keeps, is dropped.

  So: the builder removes Ruff findings, adds no annotation for its own sake, no model class, layer
  or logging. Not: strict typing of `skills/` here; it is a later EPIC of its own if the owner
  wants it, named in the close.
- **DEC-2** The seed asks for contracts, the house rule puts icontract on the port, and the shipped
  packages must not gain a dependency. A contract here is one shared test suite per port, inherited
  by the test of every adapter and every fake. Because:
  - it is the shape `check_port_contracts.py` asks of scaffolded projects;
  - it catches the fake that drifts from its adapter;
  - it needs nothing at run time.

  So: 7 suites, for the ports of `platform_state` (4) and `portfolio` (3), run by pytest and not
  through `check_port_contracts.py`, which finds only ports named `<Thing>ABC` under `adapters/`.
  `ConfigResolverABC` is a template whose implementations are written in scaffolded projects, and
  gets none. Not: icontract at run time, which every user would install.
- **DEC-3** A split function can change what an unattended script does, and a passing suite does
  not show that the changed lines were tested. Before a script is changed, each line the task will
  change that no test runs gets a test of its present behaviour
  (`own-code-repository-tools` D-4). For the five unattended scripts the pinned mutation tool is
  run as well, and each surviving mutant in a line that will change gets such a test. Because:
  - the coverage method is proven on `tools/` in two merged stages;
  - the mutation run shows a weak assertion, which coverage does not, and is spent where a fault
    merges code;
  - the tests are added only where evidence says one is missing.

  So: the tests are committed before the cleaning, in the same pull request, and stay. Not: the
  scaffold's `tests/mutate_changed.py`, which does not run on this repository's layout.
- **DEC-4** A fault must be traced to a small change, and 60 pull requests of one script each is
  more review than the risk asks. One pull request holds one skill's or one group's scripts; each
  of the five unattended scripts is alone in its own: the integrity guard, the worktree claim, the
  hand-over check, the lead's automations and the lead's precheck. Because:
  - a fault is traced to one skill;
  - the scripts that merge and claim are reviewed alone;
  - it is 13 pull requests.

  So: issue 691's "one script per PR" holds for the unattended scripts only. The five are those of
  the audit's "Not safe" list, not every script on the unattended lead's node.
- **DEC-5** "Shipped scripts" and "load-bearing" need a boundary and an order. The scope is the
  tracked Python under `skills/`, cleaned in four groups:

  | Order | Group |
  |---|---|
  | 1 | helpers with few users (`service-reliability`, `development-style`, `stack-operations`, `linkml-engineering`, `product-discovery`, `formal-reasoning`, `test-suite-care`, `session-retrospective`) |
  | 2 | the two packages with ports (`portfolio`, `platform_state`) |
  | 3 | the scaffold's checks and templates (`project-setup`) |
  | 4 | `rulebook`, the git scripts, the hook scripts and the lead scripts |

  Because: the harm of a fault grows down the table, so the method is practised where it is cheapest.
  So: `tools/` stays with `own-code-repository-tools` and the existing test files with
  `own-code-tests`; shell scripts and mods are not touched.
- **DEC-6** The shape of 2026-12-25 waited on `own-code-repository-tools` so that its method was
  proven first. This EPIC starts now, beside it. Because:
  - the method it reuses is merged (stages 1 and 2 of that EPIC) and cited, not copied;
  - with the type check cut it edits no file under `tools/`, no type settings and no existing
    test, so it shares no file with the two EPICs in delivery but `ruff.toml`, where each owns
    its own keys, and `CHANGELOG.md`;
  - the four points the old shape assumed are now read from what was delivered
    (`evidence/baseline.md`).

  So: a script with an open pull request of other work waits until that lands.
- **DEC-7** The gate's own probe asserts that some file outside `tests/` is still listed for
  `PLR2004`, so the EPIC that cleans the last one would turn the suite red, and the no-gos forbid a
  change to an existing test. One line is excepted: that assertion is removed from
  `tests/test_own_code_gate.py`. Because: the probe's other half still proves the rule, and a test
  that needs debt to exist is itself the fault. So: the PLAN names the task and the line, and
  nothing else in an existing test changes.

## No-gos

- No change to what a script does, prints, returns or writes, to its path, name or command line, or
  to its imports from outside the standard library.
- No type check of `skills/`, and no change to `mypy.ini` or to the gate's settings test.
- No Pydantic model, new layer, icontract decorator, or logging in place of a command's `print`.
- No file split or merged, no module added to a shipped package, and no port renamed.
- No script deleted; the audit's cut T5 is a separate decision.
- No change to an existing test (but DEC-7's one line) or feature file, to skill prose, to a hook, to a shell script, to
  a mod or to `tools/`.
- No change to the gate's settings or to what a scaffolded project's gate checks.
- No import contract on our own code; `tests/test_portfolio_layers.py` stays.

---

## What Changes

- Python under `skills/`: names for magic values, smaller functions, the small Ruff fixes;
  behaviour unchanged.
- `ruff.toml`: the keys for `skills/` leave, or shrink to the codes of DEC-1.
- `tests/`: new files only, tests of present behaviour and 7 contract suites.
- `quality/setup-manifest.json`, by its generator, and `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement of a living spec changes.

## Impact

- `make check-setup` in a scaffolded project reports each cleaned check as different until that
  project upgrades. It gates nothing (RISK-2).
- The PLAN's Risks and Invariants take RISK-1 to RISK-4 and INV-a to INV-c of `inputs/qa.md`.
