# EPIC: Bring the scripts we ship to the house standard

**Parked:** 2026-12-25. Resumes when `own-code-repository-tools` is archived.

**Parents:** seed `inputs/seeds/owner-seed.md`; issue 691 (second half); `own-code-gate` DEC-6, DEC-7; answers `inputs/qa.md`
**Starts after:** `own-code-repository-tools` archived
**Extends:** the gate's lists of `own-code-gate` (DEC-3); the contract suite shape of `skills/project-setup/assets/templates/quality/check_port_contracts.py`; the scaffold's `tests/mutate_changed.py`

## Why

Two thirds of skillery's product Python runs in other repositories, as checks in every scaffolded
project's gate and as scripts that claim worktrees and merge code unattended. It does not meet the
standard we ask of those projects. On 2026-12-25 the 70 Python files under `skills/` had 600 Ruff
findings in 60 files, 57% of their functions were fully annotated, and none of their ports had a
contract (`inputs/round1.md`). After `own-code-gate` these files sit on the gate's lists of files
still to clean.

It matters more here than in `tools/`: a fault made while cleaning a shipped script is silent in
every project that holds a copy. It comes last so that the method is proven first where a fault
stays in this repository.

## Appetite

**LARGE**: 70 files in 14 skills leave the lists, in about 20 pull requests, and two packages gain
contract suites. No boundary moves and no script changes what it does. If strict typing proves much
larger than Ruff when the PLAN is derived, the helpers with few users are cut off as a later EPIC;
the appetite does not grow.

## Kind

development

## Solution outline

1. Each script's behaviour is pinned before it is touched: a mutation run on it, and a
   characterising test for each surviving mutant in a line that will change (DEC-3).
2. Each script is cleaned until it is off both lists of the gate, with the same exit codes, output,
   written files, imports, path and command line (DEC-1).
3. Each of the 7 ports of `platform_state` and `portfolio` gets one shared contract suite, which the
   tests of every adapter and fake inherit (DEC-2).
4. The work goes skill by skill, the helpers with few users first and the unattended scripts last,
   each of those alone in its pull request (DEC-4, DEC-5).
5. The changelog names every changed file that a scaffold copies.

## Success measure

Measured with the gate's pinned tools on the commit that closes the EPIC. The baseline is measured
again when the PLAN is derived (DEC-6); the figures below are of 2026-12-25, from `inputs/round1.md`.

| Measure | Baseline | At the close |
|---|---|---|
| Files under `skills/` on the gate's Ruff list | no list yet; 60 of 70 files have findings | 0 |
| Files under `skills/` on the gate's type list | no list yet; not measured per file | 0 |
| Functions over 50 lines | 10 | 0 |
| Ports of the two packages with a contract suite that every adapter and fake inherits | 0 of 7 | 7 of 7 |
| Imports from outside the standard library, per script | today's set | the same set |
| Shipped files: path, name and command line | today's | the same |
| Tests passed in the full suite | the count at the start | the same or more, none removed |

Must not be used to reach it: a `noqa`, a `type: ignore` or an `Any` added to silence a finding; an
entry left on a list; a changed expected value in an existing test; a removed test; settings looser
than the scaffold's.

## Demo

The owner sees that the gate's lists name no file under `skills/`, adds a magic value to `rules.py`
and sees `make validate` name the line. They make one fake return the wrong kind of object and see
its port's contract suite fail. They then watch one unattended delivery run on a test item start,
claim its worktree and stop at its merge step as before.

## Key decisions

- **DEC-1** "The standard" has rules a tool checks and rules only a review judges, and a single-file
  script is exempt from the four layers. A shipped script is at the standard when it is off both
  lists of the gate with its behaviour unchanged, and no function in it is over 50 lines. Because:
  - it is the finish line the gate already measures;
  - two thirds of the findings are magic values, so this already names the constants;
  - the fuller options have no recorded failure and add dependencies to scripts that are copied
    into other repositories.

  So: the builder removes findings and splits long functions, and adds no model class, layer or
  logging. Not: Pydantic models and four layers, which the owner was offered and declined.
- **DEC-2** The seed asks for contracts, the house rule puts icontract on the port, and the shipped
  packages must not gain a dependency. A contract here is one shared test suite per port, inherited
  by the test of every adapter and every fake. Because:
  - it is the shape `check_port_contracts.py` already asks of scaffolded projects;
  - it catches the fake that drifts from its adapter;
  - it needs nothing at run time.

  So: 7 suites, for the ports of `platform_state` (4) and `portfolio` (3). The eighth port,
  `ConfigResolverABC`, is a template whose implementations are written in scaffolded projects, and
  gets none here (assumed, not asked). Not: icontract at run time, which every user would install.
- **DEC-3** A type fix or a split function can change what an unattended script does, and a passing
  suite does not show that the changed lines were tested. Before a script is changed, the scaffold's
  mutation run is run on it, and each surviving mutant in a line that will change gets a
  characterising test first. Because:
  - the tool exists and is shipped;
  - tests are added only where the evidence says one is missing;
  - the suite, which the audit calls slow, grows little.

  So: the characterising tests are merged before the cleaning of that script, and stay. Assumed, not
  tried: `tests/mutate_changed.py` runs on this repository's layout.
- **DEC-4** A fault must be traced to a small change, and about 50 pull requests of one script each
  is more review than the risk asks. One pull request holds one skill's scripts; a script that runs
  unattended (lead, hand-over, claim, merge command, the integrity guard) is alone in its own.
  Because:
  - a fault is traced to one skill;
  - the scripts that merge and claim are reviewed alone;
  - it is about 20 pull requests.

  So: issue 691's "one script per PR" holds for the unattended scripts only.
- **DEC-5** "Shipped scripts" and "load-bearing" need a boundary and an order. The scope is the
  tracked Python under `skills/`, cleaned in four groups:

  | Order | Group |
  |---|---|
  | 1 | helpers with few users (`formal-reasoning`, `linkml-engineering`, `stack-operations`, `service-reliability`, `product-discovery`, `development-style`, `test-suite-care`, `session-retrospective`) |
  | 2 | the two packages with ports (`portfolio`, `platform_state`) |
  | 3 | the scaffold's checks and templates (`project-setup`) |
  | 4 | `rulebook`, the git scripts and the lead scripts |

  Because: the harm of a fault grows down the table, so the method is practised where it is cheapest.
  So: `tools/roadmap`, though packaged for users, stays with `own-code-repository-tools`; shell
  scripts and mods are not touched.
- **DEC-6** Four facts are not known until earlier EPICs are delivered, and a PLAN written on guesses
  goes stale. The shape assumes them, and the PLAN, derived after `own-code-repository-tools` is
  archived, measures or reads each again:

  | Point | Assumed now |
  |---|---|
  | BDD for these scripts (`own-code-gate` DEC-7) | no feature file changes, no step definition is added |
  | What counts as pinned; the size of a pull request | DEC-3 and DEC-4 |
  | The baseline of the success measure | 60 of 70 files with a Ruff finding |
  | Which scripts are load-bearing | the audit's "Not safe" list |

  Because: each is the outcome of an EPIC before this one. So: a point that turns out different
  changes the PLAN; one that overturns DEC-1 to DEC-5 is a logged re-shape.

## No-gos

- No change to what a script does, prints, returns or writes, to its path, name or command line, or
  to its imports from outside the standard library.
- No Pydantic model, new layer, icontract decorator, or logging in place of a command's `print`.
- No file split or merged, and no port renamed to fit `check_port_contracts.py`.
- No script deleted; the audit's cut T5 is a separate decision.
- No change to a feature file, to skill prose, to a hook, to a shell script, to a mod or to `tools/`.
- No change to the gate's settings or to what a scaffolded project's gate checks.
- No script with an open change in another EPIC; it waits until that change lands.
- No import contract on our own code; `tests/test_portfolio_layers.py` stays.

---

## What Changes

- Python under `skills/`: structure, names for magic values, annotations; behaviour unchanged.
- The gate's Ruff and type lists: the entries for `skills/` leave.
- `tests/`: characterising tests, and 7 contract suites for the ports of `platform_state` and
  `portfolio`.
- `CHANGELOG.md`: the changed files that a scaffold copies.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement of a living spec changes.

## Impact

- `make check-setup` in a scaffolded project reports each cleaned check as different until that
  project upgrades. It gates nothing (RISK-2).
- For the PLAN's Risks: RISK-1 to RISK-5 of `inputs/qa.md`, and each script's lowest Python version.
- For the PLAN's Invariants: INV-a, INV-b and INV-c of `inputs/qa.md`.
