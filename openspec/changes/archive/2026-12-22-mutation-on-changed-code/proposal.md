# EPIC: Mutation on changed code, run by the tester in the Critical tier

**Resumed:** 2026-12-22 by owner decision, after the deferral of 2026-12-21; no Critical-tier project is named yet.
**Parents:** seed `inputs/seeds/handover.md` gap G4, WP 4 and WP 9 (rest); owner decisions 5, 10 to 16 of 2026-12-19 (`inputs/qa.md`); `test-strategy` `ADQ` accepted-gap row
**Starts after:** `contracts-in-code` archived

## Why

Nothing shows whether the tests of a stage would notice a wrong line of code (gap G4). Branch
coverage at 80 % counts lines run, not lines checked. The Semgrep rule `mfy-test-without-assert`
(`rules-to-checks`, archived) blocks a test that asserts nothing, but not one that asserts too
little. Weekly mutation runs were dropped because nobody read them, and `test-strategy` records that
as an accepted gap. The owner reopened it on 2026-12-19 in a narrower form: only the code a stage
changed, run by the adversarial tester, read by the lead, in Critical-tier projects only, never in a
gate. The tester then works from a list of named survivors (a survivor is a mutant, a deliberately
altered copy of a changed line, that no test fails on). The registry `tiers.tsv` already holds
`mutation` as enforced by the tester in the Critical tier, and nothing delivers it yet.

## Appetite

`MEDIUM`: one new capability (a tester step with its `make` targets and method), with tests and
docs.

## Kind

general

## Solution outline

1. **The target.** `make mutate-changed BASE=<ref> HEAD=<ref>` mutates the changed modules with
   fermut (DEC-2) and prints one line per survivor on a changed line (DEC-11), outside gates (DEC-6).
2. **The tester step.** In a Critical project the tester runs it after the riskiest task and ends
   each survivor row as killed, equivalent or open (DEC-4, DEC-5).
3. **An optional step**, same tier, advisory: beartype (DEC-8). The policy row: DEC-9.

**What each role reads** (economy rule 5): builder, reviewer and checker, no change.

| Role | Adds | Removes |
|---|---|---|
| Tester | at most 4 brief lines; in a Critical project, `measuring.md` on demand | the open search for weak tests on changed lines |
| Lead | one ledger row; in a Critical project, the open survivor rows | nothing |

**Success measures.**

| Id | Measure | Inputs | Baseline | Must not be reached by |
|---|---|---|---|---|
| SM-1 | `make mutate-changed` prints every survivor on the lines a weak test covers and none on a line a strong test covers, proven by pytest | a Critical skeleton with two changed functions: one test asserts only the result's type, one asserts its value; both pass `mfy-test-without-assert` | today: no run, no line | printing every mutant; a fixture-specific branch in the target |
| SM-2 | `make mutate-changed` on the sample's domain layer ends in at most 2 minutes wall-clock | the same fixture, an idle machine | about a minute per layer (`measuring.md`) | dropping changed modules, mutation operators or the layer's own tests |
| SM-3 | No tier runs mutation or beartype in `make check-all` or CI | the three tier skeletons of `assurance-profile` | not present today | leaving the targets out of the Critical skeleton |
| SM-4 | Builder, reviewer and checker briefs unchanged in size; the tester brief grows by at most 4 lines; `project-setup` prose grows by 0 bytes | the texts at the merge base and after | the merge base | moving tester text to a file the brief then requires reading every time |

## Key decisions

- **DEC-1** Mutation runs on changed code only, by the tester, read by the lead, in the Critical
  tier only. Because: the owner reopened it in this form (decision 5). So: every rule here
  depends on the tier in `quality-profile.toml`; the registry row `mutation` is not edited.
- **DEC-2** The tool is fermut 0.10.0 (shaped on 0.9.3), the only one of mutmut 3, fermut and irradiate that met all six
  criteria (`evidence/spike-mutation-tool.md`): restricts mutation to changed lines; runs on the
  scaffold's pins; leaves the tree untouched, also when interrupted; prints `file:line` per survivor;
  released within 12 months under a compatible licence (P-0004); within SM-2. The pin is re-checked
  against the newest release when the EPIC resumes. Its suppression marker joins the integrity
  guard's count (decision 16).
- **DEC-3** Four owners, one thing each: the pins and the targets in `project-setup` templates;
  how to read a run in `test-suite-care/references/measuring.md`, the single source; the moment and
  owner in `epic-delivery` (tester brief, one ledger row); the policy in
  `test-strategy/references/software.md`. The brief and the ledger cite `measuring.md`.
- **DEC-4** The run's moment: from LARGE up, in the tester's run right after the riskiest task, on
  that task's diff; a MEDIUM Critical EPIC gets it only by a recorded `D-n`. Because: the riskiest
  task marks where a weak test costs most. So: the tester condition of `stage-loop.md` is unchanged.
- **DEC-5** Each survivor row ends as killed (the new test's name), equivalent (a reason), or open.
  The tester writes the killing test itself; open rows are findings the lead decides under the
  existing floor. Because: the seed's survivor rows.
- **DEC-6** No gate, no CI, no schedule. The mutation and beartype targets stay out of
  `CHECKS`, the CI templates and every gate target, in every tier. Because: slow and noisy (seed,
  *What not to add*).
- **DEC-7** No CrossHair step (assumed; the owner was not asked). Because: `design-by-contract`
  puts icontract on ports and services, so few domain functions qualify, and no success measure
  needs it. So: the registry row `symbolic` is not edited and has no target.
- **DEC-8** beartype's import hook is an optional, test-only runtime type check by the tester in
  the Critical tier: never in production code, never in a gate. Because: seed WP 9; strict mypy
  stays the type gate. The owner keeps or cuts it when the EPIC resumes.
- **DEC-9** The `ADQ` mutation row of `software.md` stays `accepted`, with no check id; its reason
  keeps "weekly mutation runs dropped" and adds that the tester runs it on changed code in the
  Critical tier (`epic-delivery`). So: no `inventory.md` row, no delta to the `test-strategy` living
  spec (decision 12).
- **DEC-10** fermut and beartype are pinned in `Makefile.tmpl` and run with `uv run --with`. Because: an alpha tool should not reach every project's lock file. So:
  `pyproject.toml.tmpl` is unchanged.
- **DEC-11** What a script can decide is code: the target restricts mutation to changed modules,
  stops on a red baseline, prints the survivors, says on stderr what it could not check, and leaves
  the tree clean. `measuring.md` keeps only how to read the rows;
  `project-setup` gets templates, no prose (decisions 10, 11).
- **DEC-12** Proof: pytest on a sample fixture for the targets (SM-1 to SM-3); a text test for the
  brief and ledger lines; a feature file. One paid scenario of the tester's report is planned,
  because the report format changes an agent's behaviour; the owner keeps or cuts it when the EPIC
  resumes.

## Rabbit-holes

- A per-test kill matrix.
- Tuning mutation operators per project.
- Shared files: `Makefile.tmpl`, `check_test_integrity.py` and `scaffold.sh` are also edited by
  `source-changes` or `generated-views`; the second to land rebases.

## No-gos

- No mutation or beartype run in a gate, in CI or on a schedule, in any tier.
- No run below the Critical tier, and no change to the tester condition or the floor.
- No new agent, role or reviewer lens; no cheaper model for the tester; no new registry row.
- No addition to the body of `epic-delivery/SKILL.md` or `cosmic-python/SKILL.md`; in
  `meaningfy-core` only the reason cell of the mutation row changes.
- No formal verification; no TypeScript; no skill moved between
  bundles.

---

## What Changes

- `project-setup`: `Makefile.tmpl` (two targets), `tests/mutate_changed.py` (new),
  `dot-gitignore`, `check_test_integrity.py` (one marker), `scaffold.sh` (one line).
- `test-suite-care`: `references/measuring.md`.
- `epic-delivery`: `references/team-and-briefs.md`, `references/stage-loop.md`.
- `test-strategy`: `references/software.md`.
- This repository: `requirements-quality.txt`, `.github/workflows/validate.yml`, a feature file, a
  CHANGELOG line, the `tester-survivor-rows` scenario (no paid run made, D-14), its exclusion in
  `tests/conftest.py` (D-15), and fermut and beartype rows in `dependencies.yaml` (D-18).

## Capabilities

### New Capabilities

### Modified Capabilities
- `epic-delivery`: the tester's report gains survivor rows and an optional step in a Critical-tier project.
- `test-suite-care`: a scaffolded project has a changed-code mutation run outside every gate.

## Impact

- Every code skeleton holds the targets and the runner; only a Critical project's tester runs them.

## Reconciliation

| Delivered | PR |
|---|---|
| Stage 1: the targets, the runner and the marker | #843 |
| Stage 2: the tester step, the reading method and the policy row | #845 |
| Stage 3: the feature file and the scenario | #846 |
| Acceptance and close | #847 |
| Docs stage: the dependency register rows | #851 |

Promised and not got: no paid scenario run (D-14); nothing tried on a real Critical project, none
being named. Unfixed review findings are in issue #844.
