# EPIC: Mutation on changed code, run by the tester in the Critical tier

**Parents:** seed `inputs/seeds/handover.md` gap G4, WP 4 and WP 9 (rest); owner decisions 5, 10 to 16 of 2026-12-19 (`inputs/qa.md`); `test-strategy` `ADQ` accepted-gap row
**Starts after:** `contracts-in-code` archived

## Why

Nothing shows whether the tests of a stage would notice a wrong line of code (gap G4). Branch
coverage at 80 % counts lines run, not lines checked, and testing rule 17 (every test asserts) is
review only. Weekly mutation runs were dropped because nobody read them, and `test-strategy`
records that as an accepted gap. The owner reopened it on 2026-12-19 in a narrower form: only the
code a stage changed, run by the adversarial tester, read by the lead, in Critical-tier projects
only, never in a gate. The tester then works from a list of named survivors (a survivor is a
mutant, a deliberately altered copy of a changed line, that no test fails on), not from an open
brief to break the stage. Now, because `contracts-in-code` gives the contracted pure functions
that the optional symbolic run needs.

## Appetite

`MEDIUM`: one new capability (a tester step with its `make` targets and method), with tests and
docs; four owner files touched lightly; one tool spike first. The PLAN is derived after the spike.

## Kind

general

## Solution outline

1. **Spike first.** A three-way spike compares mutmut 3, fermut and irradiate against fixed
   criteria and pins one (DEC-2). No tool is chosen before it.
2. **The target.** `make mutate-changed BASE=<ref>` mutates the modules changed against `BASE`,
   runs each layer's own tests first, and prints one line per survivor on a changed line. Its
   scoping and filtering are code, not prose (DEC-11). It is never in `CHECKS` or CI (DEC-6).
3. **The tester step.** In a Critical project, from LARGE up, the tester runs it after the riskiest
   task and reports one row per survivor: killed by a named new test, equivalent with a reason, or
   open. The lead decides open rows under the existing floor (DEC-4, DEC-5).
4. **Two optional steps** in the same tier, both advisory: CrossHair on the contracted pure
   functions of the domain layer the diff touches, and beartype's import hook as a test-only
   runtime type check (DEC-7, DEC-8).
5. **The policy.** The `test-strategy` mutation row stays `accepted`, with a reason that names the
   tester's run (DEC-9).

**What each role reads** (economy rule 5):

| Role | Adds | Removes |
|---|---|---|
| Builder | nothing | nothing |
| Reviewer | nothing | nothing |
| Checker | nothing | nothing |
| Tester | at most 4 lines in its brief, read only in a Critical project; the method in `measuring.md` on demand | the open search for weak tests on changed lines, replaced by named survivors |
| Lead | the open survivor rows, in a Critical project only; one ledger row | nothing |

**Success measures.**

| Id | Measure | Inputs | Baseline | Must not be reached by |
|---|---|---|---|---|
| SM-1 | `make mutate-changed` prints the survivor of an assertion-free test on its changed line, proven by pytest | a Critical-tier sample fixture with one changed function and one assertion-free test | today: no run, no line | a fixture-specific branch in the target; a test named after the fixture |
| SM-2 | `make mutate-changed` on the sample's domain layer ends in at most 2 minutes wall-clock | the same fixture, an idle machine | about a minute per layer (`measuring.md`) | dropping changed modules, mutation operators or the layer's own tests |
| SM-3 | No tier runs mutation, CrossHair or beartype in `make check-all` or CI | the three tier skeletons of `assurance-profile` | not present today | leaving the targets out of the Critical skeleton |
| SM-4 | Builder, reviewer and checker briefs unchanged in size; the tester brief grows by at most 4 lines; `project-setup` prose grows by 0 bytes | the 4.4.0 texts before and after | the 4.4.0 text | moving tester text to a file the brief then requires reading every time |

## Key decisions

- **DEC-1** Mutation runs on changed code only, by the tester, read by the lead, in the Critical
  tier only. Because: the owner reopened it in this form (decision 5); weekly whole-suite runs
  failed for want of a reader. So: every rule of this EPIC is conditional on the tier being
  Critical, read from the project's `quality-profile.toml`; the registry row is a `tester` row
  with no make target (`assurance-profile` D-10, point 2).
- **DEC-2** The first task is a three-way spike of mutmut 3, fermut and irradiate, recorded in
  `evidence/spike-mutation-tool.md` and pinning one tool. Criteria, each yes or no: restricts
  mutation to the lines or modules changed against a base ref; runs on the scaffold's Python and
  pytest pins; leaves the working tree untouched, also when interrupted; prints or exports one
  survivor per line with `file:line`; a release within the last 12 months under a licence
  compatible with Apache-2.0 (P-0004); the sample domain layer within SM-2. If none meets all:
  mutmut 3 per changed module when it meets the safety and timing criteria, else re-shape. The
  spike also reports the pinned tool's suppression marker, which `integrity-guard` adopts
  (decision 16), and confirms the CrossHair and beartype invocations. Not: picking mutmut now,
  since the two younger tools claim a native changed-lines mode.
- **DEC-3** Four owners, one thing each: the pins and the targets in `project-setup` templates;
  how to read a run in `test-suite-care/references/measuring.md`, the single source; the moment and
  owner in `epic-delivery` (`references/team-and-briefs.md` tester brief, `references/stage-loop.md`
  one ledger row citing `assurance-profile`); the policy in `test-strategy/references/software.md`.
  Because: one fact, one home. So: no owner restates another; the brief and the ledger cite
  `measuring.md`.
- **DEC-4** The run's moment: from LARGE up, in the tester's run right after the riskiest task, on
  that task's diff; a MEDIUM Critical EPIC gets it only by a recorded `D-n`. Because: the seed's
  moment, and the riskiest task marks where a weak test costs most. So: the tester condition of
  `stage-loop.md` is unchanged; only the tester's brief gains the step.
- **DEC-5** Each survivor row ends as killed (the new test's name), equivalent (a reason), or open.
  The tester writes the killing test itself (tests only, as its brief says); open rows are
  findings the lead decides under the existing floor. Because: the seed's survivor rows.
- **DEC-6** No gate, no CI, no schedule. The mutation, CrossHair and beartype targets stay out of
  `CHECKS`, the CI templates and every gate target, in every tier. Because: slow and noisy (seed,
  *What not to add*); local gates stay the merge gate.
- **DEC-7** CrossHair is an optional, advisory tester step in the Critical tier, on the contracted
  pure functions of the domain layer that the diff touches. A counterexample becomes a test the
  tester writes; a timeout or tool error is one report line and blocks nothing. Because: alpha on
  PyPI; it needs the icontract contracts of `contracts-in-code`.
- **DEC-8** beartype's import hook is an optional, test-only runtime type check by the tester in
  the Critical tier: never in production code, never in a gate. Because: seed WP 9; strict mypy
  (`strict-typing`) stays the type gate.
- **DEC-9** The `ADQ` mutation row of `software.md` stays `accepted`, with no check id; its reason
  keeps "weekly mutation runs dropped" and adds that the tester runs it on changed code in the
  Critical tier (`epic-delivery`). It is this EPIC's only core edit: no `inventory.md` row, no
  delta to the `test-strategy` living spec (decision 12). Because: core freeze; the living spec
  still holds, since the row stays `accepted` and still names the dropped weekly runs.
- **DEC-10** The mutation tool is pinned in the test group of `pyproject.toml.tmpl`; CrossHair and
  beartype are pinned in `Makefile.tmpl` and run with `uv run --with`, so no tier installs them by
  default. Because: the seed puts pins in `project-setup`; an alpha tool should not reach every
  project's lock file.
- **DEC-11** What a script can decide is code: the target restricts mutation to changed modules,
  runs the layer's tests first, stops on a red baseline, filters survivors to changed lines,
  prints `file:line: survivor: <mutant>` and nothing else, and leaves the tree clean.
  `measuring.md` keeps only how to read the rows; `project-setup` gets templates, no prose
  (decisions 10, 11). Because: scripts and templates are outside the prose budget, and
  `project-setup` has 73 bytes left. So: proof is pytest on a fixture (decision 13).
- **DEC-12** Proof: pytest on a sample fixture for the targets and filters (SM-1 to SM-3); a text
  test for the brief and ledger lines. One paid replayable scenario of the tester's report, under
  `tests/scenarios/`, is planned as a task marked "show the owner before starting". Because: the
  tester's report format is a behaviour change of an agent brief, which decision 13's list does
  not name; the owner keeps or cuts it.

## Rabbit-holes

- A per-test kill matrix: most tools stop at the first killing test (`measuring.md`); not needed
  for survivor rows.
- Automatic equivalent-mutant detection: the tester's reason is enough.
- Mutating a whole package or the whole suite: the reason the weekly runs were slow and unread.
- CrossHair on adapters, async code or functions without contracts: out; domain pure functions only.
- Tuning mutation operators per project: the tool's defaults, unless the spike finds one unusable.
- Edits to files other EPICs own: `Makefile.tmpl` (`assurance-profile` owns `CHECKS`; this EPIC adds
  targets outside it), the tester brief (`test-setup-lanes` names the `tester` Hypothesis profile
  there), the ledger (each EPIC its own row), `pyproject.toml.tmpl` (`contracts-in-code` adds
  icontract-hypothesis). All land before this EPIC starts; this EPIC rebases on them.

## No-gos

- No mutation, CrossHair or beartype run in a gate, in CI or on a schedule, in any tier.
- No run below the Critical tier, and no change to the tester condition or the floor.
- No tool picked before the spike.
- No new agent, role or reviewer lens; no cheaper model for the tester.
- No addition to the body of `epic-delivery/SKILL.md` or `cosmic-python/SKILL.md`; no prose added
  to `project-setup`; in `meaningfy-core` only the reason cell of the mutation row changes.
- No beartype in production code; no formal verification; no TypeScript; no skill moved between
  bundles.

---

## What Changes

- `project-setup`: `assets/templates/root/Makefile.tmpl` (`mutate-changed` and the two optional
  targets with their pins, outside `CHECKS`); `assets/templates/root/pyproject.toml.tmpl` (the
  mutation tool in the test group); a filter script beside the scaffold's quality scripts if the
  pinned tool cannot filter by changed line (fixed in the PLAN).
- `test-suite-care`: `references/measuring.md` (*Mutation* gains how to read a changed-code run).
- `epic-delivery`: `references/team-and-briefs.md` (tester brief), `references/stage-loop.md` (one
  ledger row).
- `test-strategy`: `references/software.md` (the reason cell of the `ADQ` mutation row only).
- Docs and a CHANGELOG line.

## Capabilities

### New Capabilities

### Modified Capabilities
- `epic-delivery`: the tester's report gains survivor rows and two optional steps in a Critical-tier project.
- `test-suite-care`: a scaffolded Critical project has a changed-code mutation run outside every gate.

## Impact

- Files: those listed under *What Changes*; spec deltas in `specs/epic-delivery/` and
  `specs/test-suite-care/`.
- Tests: pytest on a sample fixture for the targets; a text test for the brief and ledger lines;
  one paid scenario run if the owner keeps it (DEC-12).
- Projects: only Critical-tier projects see a change; Script and Standard projects install and run
  nothing new.
