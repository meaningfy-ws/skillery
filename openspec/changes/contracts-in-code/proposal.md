# EPIC: Contracts in code

**Parents:** seed `inputs/seeds/handover.md`: gap G3 (the recorded failure case), WP 3, the lens part of WP 11, the WP 3 rows of *Ideas from the source literature*; brief round 2, decisions 10, 11, 13, 15, 16
**Starts after:** `integrity-guard` archived

## Why

An invariant lives today only as an `INV-` row of a PLAN and as tests (gap G3). When code breaks
it, the failure shows up as a wrong result far from its cause, or not at all on a path no test
runs. `CC-LSP` is review only, so a fake or an adapter can widen what its port promises unnoticed.
A contract in the code fails at the broken condition with the offending values. `cosmic-python`
has 26 bytes of prose budget left, so the practice needs a home of its own that a builder loads only
when a task names an invariant or a port. The integrity guard must exist first, so that removing a
contract is caught like removing a test.

## Appetite

MEDIUM, at its upper edge, after one split. With everything the seed lands in WP 3 this EPIC would
be LARGE: a new skill, a new check with its profile wiring, new PLAN cells and two lens regions.
The trace check `check_invariants.py` is therefore split off as its own SMALL EPIC (DEC-11). What
stays is one new capability, the `design-by-contract` skill, with its tests and docs; the
neighbours are touched lightly.

## Kind

general

## Solution outline

1. **Spike first.** A throwaway project tries icontract on an abstract port inherited by a fake, on
   an async service, under strict mypy, with the production switch. Its report goes to `evidence/`
   and sets the pins (DEC-2).
2. **A small skill, `design-by-contract`** (DEC-3). Its body holds the eight rules of the seed, the
   four catalogue entries and the literature ideas that land in WP 3, each in one line. The
   per-layer contract table and the code examples the spike confirmed are assets (DEC-4, DEC-9).
3. **Scaffold.** icontract joins the runtime dependencies and icontract-hypothesis the test group
   (DEC-6).
4. **PLAN template.** Each invariant row gains a *Kind* cell (state or history) and a *Home* cell
   (the aggregate, and the validator, contract or test that carries it). Item 10 of the clarity
   gate checks both cells (DEC-8).
5. **Review.** The `design` and `correctness` regions gain contract placement and property quality
   as ids, with no new lens (DEC-10).
6. **Loading.** The builder brief names the skill for a task that names an `INV-` row or a port.
   Its description fires it outside an EPIC (DEC-3).

**What each role reads** (economy rule 5):

| Role | Adds | Removes |
|---|---|---|
| Builder, every task | nothing; `cosmic-python` is unchanged in size | nothing |
| Builder, a task naming an invariant or a port | the skill, at most 8,192 bytes of prose | debugging reads: a contract names the broken condition and its values |
| Reviewer | the new ids in two regions, at most 400 bytes; the skill's entries, read at the brief's path when the diff holds a contract | nothing until the trace check lands (DEC-11) |
| Checker | nothing | nothing |
| Lead | one line in the builder brief | nothing |
| Planner | two cells per invariant row; `invariants.md` stays net zero in bytes | nothing |

**Success measures**, each checked at the close:

| Measure | Input and baseline | Not to be reached by |
|---|---|---|
| The spike answers its four questions with code that runs on the pinned versions | `evidence/` spike report; baseline: the seed's unrun snippets | copying the seed's snippets without running them |
| On a sample project, removing a contract fails the integrity guard without a decision id | a fixture project; baseline: no contract exists | a fixture shaped to the guard rather than to the scaffold's layers |
| The skill fires on its positive probe and not on its two near misses; a paid run of its trigger passes | `tests/trigger_probes.yaml`; baseline: no skill | a probe worded with the skill's name |
| A `design` lens run reports a misplaced contract on a sample stage, in a paid run | the sample stage; baseline: no region names contract placement | a prompt that names the defect |
| Byte budgets hold: the skill's body plus references at most 8,192; `cosmic-python` and `epic-planning` not larger than at 4.4.0 (24,550 and 24,573); `meaningfy-code-review/SKILL.md` grows at most 400 | `make validate`'s `prose_budget`; sizes at 4.4.0 | moving prose of the two full skills into assets only to make room |

## Key decisions

- **DEC-1** The seed's gap G3 is this EPIC's failure case (owner decision 7). Because: AGENTS.md
  requires one. So: the specs cite G3.
- **DEC-2** The first task is a spike on icontract, and the seed's snippets are not normative. It
  answers four questions. Can an abstract method with `abc.abstractmethod`, through `icontract.DBC`,
  pass its contract to a fake? Do contracts work on an async function? Do contract lambdas pass
  strict mypy? How does the production switch work? Because: the usage was never run (seed, Risks).
  So: if icontract fails on ports or async, the EPIC is re-shaped as a logged event to model
  invariants and the lens only.
- **DEC-3** Contracts get their own building skill, `design-by-contract`, in `meaningfy-building`,
  type `practice`, created by this EPIC (owner decision 10). The name is Meyer's term for the
  method. "Design" separates it from the legal bundle's `contract-practice`, and "by contract"
  separates it from `cosmic-python`'s import and layer contracts. It is loaded only when a task
  names an invariant or a port. The obligations of a new skill in this repository
  (`docs/development/creating-skills.md`):
  - the six facets (`purpose` software-development, `area` coding, `subject` python, `type`
    practice, `stage` build, `maturity` experimental) and a `## Boundary & Related Skills` section;
  - a row in `bundles.yaml` under `meaningfy-building`, then `make bundles` and `make skill-inventory`;
  - its cell in the README's *What's inside* table and the skill count;
  - a row in `skill-orchestration/references/meaningfy-building.md`;
  - one positive and two near-miss probes in `tests/trigger_probes.yaml`, the near misses for
    `cosmic-python` and `contract-practice`;
  - a CHANGELOG line, and a user-docs pointer in the README's code-rules row.

  So: `cosmic-python` names the skill on its Related line, and deletes at least as many bytes as
  the pointer adds (owner decision 10). Not: a reference under `cosmic-python`, which has no budget
  left.
- **DEC-4** The skill owns four entries, `BP-CONTRACT-AT-PORT`, `BP-INVARIANT-IN-MODEL`,
  `BP-COMMAND-QUERY` and `AP-CONTRACT-WEAKENED`, each one line with a "Checked by" cell. The cells
  read "review only, because …" for the first three, and name the integrity guard's check for
  `AP-CONTRACT-WEAKENED`. The catalogue cross-check of `tests/test_quality.py` reads the skill's
  file too. Ids stay unique across `cosmic-python` and the skill. `CC-LSP`'s cell stays with
  `rules-to-checks`. Because: one catalogue in two files, each owner single-sourced. So: the
  `code-principles-governance` delta names both owners.
- **DEC-5** Contracts are on in every test run. In production each project records a `DEC-`, and
  the toolkit states no production default (owner decision 6). So: the skill describes the switch
  the spike found and does not recommend a setting.
- **DEC-6** The scaffold pins icontract in the runtime dependencies and icontract-hypothesis in the
  test group, at versions the spike confirms. Because: P-0004, a maintained library over our own.
  So: if the spike finds icontract-hypothesis broken with the pinned Hypothesis, it is left out.
- **DEC-7** The skill's prose cap is 8,192 bytes for body plus references, with the body under the
  6,144-byte lean target (adopted question 9, replacing the earlier caps). Because: owner decision
  11, a small skill. So: the per-layer table and the spike-confirmed examples are `assets/`, and
  behaviour a script or hook enforces is not written as prose.
- **DEC-8** Each invariant row gains *Kind* (state or history) and *Home* (the aggregate, and the
  validator, contract or test that carries it). They go into `epic-planning/references/invariants.md`
  and both identical `design.md` template copies, and item 10 of the clarity-gate checklist checks
  them (adopted questions 5 and 8). `invariants.md` deletes at least as many bytes as it adds; the
  template copies are assets. How to choose a Home (the aggregate rule) is the skill's, cited. So:
  worked example 1 is marked as the cross-aggregate kind.
- **DEC-9** The literature ideas of WP 3 go into the skill, one line each:
  - command-query separation (`BP-COMMAND-QUERY`);
  - non-redundancy;
  - blame;
  - no hidden clauses;
  - history invariants, as a postcondition over the old value with a stateful property, and value
    objects frozen;
  - the aggregate rule for a Home;
  - a use case proven at the service layer and a rule in the model.

  The exception set of a port is `port-contract-tests`', cited (owner decision 16). So: the fixer
  card and `cosmic-python`'s test table stay unchanged.
- **DEC-10** The `design` region gains the four entries and non-redundancy. The `correctness`
  region gains property quality: each property fails on a plausible wrong implementation. Because:
  no new lens or role. So: the regions cite ids from two owners.
- **DEC-11** Split off `check_invariants.py` as its own SMALL EPIC (proposed id `invariant-trace`,
  starting after this one is archived). It takes the script under `project-setup/assets/`, its
  `make` target, its profile rows for both concepts, its "Checked by" cell, and the adopted answers
  to questions 3 and 4 (diff-scoped traces; the Home cell sets the trace kind). Because: with it,
  this EPIC is LARGE. So: this EPIC fills the Home cell the check will read, and the lead creates
  the change folder.
- **DEC-12** The target that prints each port's contracts is parked as a later EPIC after
  `mutation-on-changed-code` (adopted question 1).

## Rabbit-holes

- **Rule 2 before its check.** "One home per invariant, the description starts with the id" stays
  one line of prose until `invariant-trace` enforces it. That EPIC then deletes the line.
- **History invariants.** One pattern (`@snapshot` or the spike's equivalent), and no temporal logic
  beyond it.
- **icontract-hypothesis.** Its inferred strategies are an extra, and no rule depends on them.
- **Byte offsets.** The deletions in `cosmic-python` and `invariants.md` must be text that is
  redundant, never a rule moved into an asset. The PLAN names each deleted passage.
- **Shared files.** `pyproject.toml.tmpl` is also edited by `strict-typing` and
  `mutation-on-changed-code`; this EPIC lands after the first and the second to land rebases.
  `meaningfy-code-review` is shrunk later by `rules-to-checks`, which starts after this EPIC.
  `port-contract-tests` and `rules-to-checks` cite the skill and never restate it.

## No-gos

- No contract on every function: only what an `INV-` row, an error-matrix row or a port names.
- No contract on a concrete adapter, a private helper or a test.
- No production default for contracts.
- No new file and no new catalogue row in `cosmic-python`. Nothing added to the body of
  `epic-delivery/SKILL.md`, and no change to the fixer card.
- No `check_invariants.py`, which goes to `invariant-trace` (DEC-11). No contract-printing target
  (DEC-12).
- No Semgrep rule, no ban on catching a contract violation and no `CC-LSP` cell: these are
  `rules-to-checks`'.
- No shared port suites and no exception set per port: these are `port-contract-tests`'.
- No CrossHair and no beartype: these are `mutation-on-changed-code`'.
- No detection of a removed contract inside the guard: that is `integrity-guard`'s.
- No preloading of the skill in the `implementer` agent.
- No change to `meaningfy-core`, and no exemption in `skill-budget.yaml`. No other contract library
  unless the spike re-shapes the EPIC.
- The initiative's no-gos: TypeScript, CI changes, a new reviewer lens or role, a cheaper model for
  the checker or the tester, mutation or symbolic runs in a gate, formal verification, moving a
  skill between bundles.

---

## What Changes

- New skill `skills/design-by-contract/` (`SKILL.md`, `assets/`), registered as DEC-3 lists (DEC-3,
  DEC-4, DEC-7, DEC-9).
- `skills/cosmic-python/SKILL.md`: the Related line names the skill, net zero bytes (DEC-3).
- `skills/epic-planning/references/invariants.md`, both `design.md` template copies,
  `skills/clarity-gate/references/clarity-gate-checklist.md` item 10 (DEC-8).
- `skills/project-setup/assets/templates/root/pyproject.toml.tmpl`: the two pins (DEC-6).
- `skills/meaningfy-code-review/SKILL.md`: the two regions and the Related line (DEC-10).
- `epic-delivery`'s builder brief: one line naming the skill (DEC-3).
- Tests: the probes, the catalogue cross-check over the new file, the fixture project, a
  `code-reviewer.feature` scenario, and two paid scenario runs, each a task marked "show the owner
  before starting" (owner decision 13).

## Capabilities

### New Capabilities
- `design-by-contract`: the contracts skill, its entries, the scaffold pins, contracts on in tests.

### Modified Capabilities
- `code-principles-governance`: the catalogue has two owners; every entry of both names its checker.
- `epic-shape`: each invariant names its kind and home; the gate checks them.
- `pr-review-modes`: the `design` and `correctness` regions cite the skill's ids.

## Impact

- Skills: new `design-by-contract`; light edits to `cosmic-python`, `epic-planning`, `clarity-gate`,
  `project-setup`, `meaningfy-code-review` and `epic-delivery` (one reference line), all in
  `meaningfy-building`.
- Scaffolded projects: a new runtime dependency, icontract.
- Every future PLAN's invariants table: two more cells.
