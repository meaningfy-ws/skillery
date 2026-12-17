# EPIC: epic-portfolio-review — review the open EPICs together, against the facts

**Absorbs (2026-12-17, owner):** `roadmap-status-label` (shaped, SMALL; archived as merged here): the roadmap labels a deferred EPIC "deferred" and one waiting on another "waiting for <id>", not "delivering". Same failure class: status text that disagrees with the repository. Its proposal and spec delta are in `openspec/changes/archive/2026-12-17-roadmap-status-label/`. A merge is a cut: re-check its fit against DEC-13 before the next delivery.

**Parents:** the failure case `inputs/session-2026-12-16.md`; development method principle 5 and §3;
`epic-shape` "EPICs depend on EPICs, never stages on stages" and "The PLANs of an initiative are
checked together"; `roadmap` "Each EPIC's position is derived from its change folder";
`spec-stewardship` *The roadmap*; governance placement rule 2.
**Starts after:** none. It shares `bundles.yaml`, `bundles/`, `tests/trigger_probes.yaml`,
`tests/ownership.yaml`, `docs/skill-inventory.md` and `CHANGELOG.md` with every EPIC in flight, and
`agents/epic-planner.md` (read only) with `workflow-contract` 3.1: all start, the later lands and
rebases (DEC-14).

## Why

On 2026-12-16 a review of the nine open EPICs found status text disagreeing with the repository in
every cluster: headers said "not yet gated" over a passed gate, delivered code sat in an EPIC the
roadmap called "shaped", a proposal waited on three changes archived three days before, a fixed ticket
stayed open, an open EPIC contradicted one archived the same day (`inputs/session-2026-12-16.md`).
Seven of the nine were shaped in five days, eight in one night with the owner away. The review
worked (four clusters, three merges into executable main EPICs, the rest deferred with a note) but ran
on one lead's improvisation, cost a whole session, and no skill holds its method.

## Appetite

**LARGE** (DEC-13). One skill (body, one reference, three templates) with one facts script and its fixture
test, one agent description change with its scenario and probes, one scenario folder. A workflow
file, a navigator change, a new agent or opponent, a ninth check or a roadmap schema change is
another EPIC (DEC-13).

## Outcome

Any session reviews all open EPICs of a spine repo in one sitting, from a facts report no status line
can contradict, and ends with the owner's decisions applied and one hand-over note per cluster.
Phases: *facts* (run the script before reading any proposal), *diagnose* (group the open EPICs and
the archived ones the report lists into clusters; name each overlap by the taxonomy), *decide* (one
owner round: per cluster the main EPIC, what it absorbs, what is deferred, the status corrections),
*apply* (corrections, deferral notes, roadmap moves, hand-over notes). Its rules: a merge is a cut,
not a union (the main EPIC absorbs only what reads its contract and fits its appetite); the deferral
note "DEFERRED <date> by owner decision: merged into <main>; what moved, what stays, what resumes
it", its todos in the deferred EPIC's `tasks.md`; a re-shape cites DEC and task ids, never line
numbers, and renames no id in another folder.

## Key decisions

- **DEC-1** A new skill. Not: a section of `spec-stewardship` (one change after authoring, `specs/`)
  or `epic-planning` (16.8 KB, one EPIC or initiative).
- **DEC-2** Type `methodology`, no workflow file. Because: a workflow needs one lead whose primary
  skill hosts it (`workflow_lead`), forcing a new agent, and a `portfolio` variant of
  `epic-shaping.workflow.json` collides with `workflow-contract` 3.1. Not: now; the variant is a later
  EPIC after `workflow-contract`, so the navigator shows the phases.
- **DEC-3** `epic-planner` leads, as a third session kind, the skill loaded on demand. Because: no
  rule of governance rule 2 calls for a new agent; a preload costs every shaping and planning session.
  Not: a new agent, `team-lead`, a preload.
- **DEC-4** By default the review ends at the applied decision and one hand-over note per cluster;
  each re-shape is its own shaping session. Because: `epic-planner` refuses handing shaping on and
  `epic-planning` makes a fresh session per EPIC mandatory; the roadmap move comes first, so no
  cross-folder renames. Not: re-shape and integrate in the review session (DEC-16 adds the owner's
  path).
- **DEC-5** The record of each cluster goes into its main EPIC's `inputs/`; housekeeping becomes
  roadmap tickets or archive requests to `spec-stewardship`. Not: a new `openspec/reviews/` store.
- **DEC-6** The script runs PF-1 to PF-8, one per catchable seed item (D-2 to D-7); what another EPIC
  delivered, a mechanism claim, a protocol breach (6c68f77a) and the overlap kinds stay judgment.
  Not: an LLM step; checks with no seed item.
- **DEC-7** No check needs a derived position; it is a display column from `skillery_roadmap` when
  importable. Not: re-implementing it (one owner); importing it for every check.
- **DEC-8** No `openspec/changes/`: stop with a message and a non-zero code. No roadmap or YAML reader:
  PF-5 and the position column skipped with the reason. No git history: the git-based checks (PF-2's
  commit half, PF-3, PF-4, PF-5) skipped with the reason. Not: silent gaps.
- **DEC-9** The acceptance test is a frozen fixture built from commit `f6274ee9` with a replayed git
  history; every seed row is flagged with evidence and a clean control change is not. Not: the live
  tree.
- **DEC-10** A scenario under `tests/scenarios/` on the same fixture (12 checks), a Gherkin scenario
  for `epic-planner`, two probes. The *with* arm runs under the owner's approval row (X-12); the
  *without* arm is the traced session scored by hand on `expected.md`, no model run (the runner hashes
  `covers` from the working tree, so a run at an older commit refuses). The trial run is a real
  review. Not: probes only.
- **DEC-11** A merge, a deferral or a re-shape is the owner's decision; status corrections are applied
  and listed; with the owner away a merge is recorded, not applied. Not: merging by recommendation.
- **DEC-12** The facts report and the owner's decision are the opponents; each re-shape keeps
  `plan-attacker` and `gate-runner` in its own session. Not: a new opponent.
- **DEC-13** (owner, 2026-12-16) Appetite LARGE with the cut line above: the scope is MEDIUM's, but
  its fixture, scenario, brief fields and Gherkin take the lean PLAN to about 31 KB, over the MEDIUM
  budget (2026-12-17: the layered script adds D-11 and about a KB of tasks; the cut line is unchanged). Not: carrying the workflow variant; splitting the scenario stage out.
- **DEC-14** Starts after none; shared files rebase. Not: waiting for `workflow-contract`.
- **DEC-15** Name `epic-portfolio-review`. Not: `epic-stewardship` (collides with `spec-stewardship`).
- **DEC-16** (owner) Both paths. By default DEC-4. When the owner asks for subagents (P-0006), the
  review fans out per cluster a shaping subagent, then after its report a fresh planning subagent (the
  one-session rule holds): each owns its cluster's folders only, plans with its own plan attack and
  gate runs, commits nothing, reports a learning log. The lead keeps `openspec/roadmap.yaml` and
  `CHANGELOG.md`, makes cross-folder id renames after the owning subagent finished, runs `make roadmap`
  and `make validate`, and leaves one change set whose commit it advises (the planner refuses
  committing). The brief is `assets/templates/cluster-brief.md`. Not: always fanning out (cost, a long
  session); DEC-4 alone.

## Risks

**RISK-1** headers are free text, so PF-1 misses phrasings; the report prints header and facts side by
side. **RISK-2** the fixture is frozen and may age: accepted. **RISK-3** a repository without `Refs:`
trace lines starves PF-2; the report counts trace lines. **RISK-4** the baseline waits for model spend
approval; the fixture test proves the script meanwhile. **RISK-5** PF-4 lists many changes for an old
EPIC: accepted.

## Rabbit-holes

Clustering automatically (text similarity, an LLM): the diagnosis is reading, the script gives facts.
Parsing every header phrasing: PF-1 keeps a short phrase list grown only by a seed case. Copying the
whole archive into the fixture: trim to the files the checks read. Ranking PF-4's list or guessing
which archived change contradicts an open one: listing is the job. Re-deriving positions or stages:
`skillery_roadmap` owns them.

## No-gos

- No workflow file, no navigator change (DEC-2); no new agent or opponent (DEC-3, DEC-12).
- No re-shape, plan or integration in the review unless the owner asks for subagents (DEC-4, DEC-16).
- No merge or deferral without the owner's decision (DEC-11); the script never writes (INV-1).
- No edit of `spec-stewardship`'s or `epic-planning`'s method beyond a boundary pointer.
- No roadmap schema change, no new store under `openspec/` (DEC-5).

## What must be proven

The script flags the eight seed rows (`inputs/qa.md` Q6) on the fixture and lists each skipped check
without spine, roadmap or git; INV-1 to INV-5 hold; `epic-planner` stops at the applied decision,
refuses to re-shape unless subagents are asked, and then fans out per cluster, keeping shared files and
renames (Gherkin, both paths); the positive probe loads this skill, the near-miss "groom the specs"
loads `spec-stewardship`; with the owner's approval the scenario scores higher with the skill than
without. Each is a *Done when* of `tasks.md`; the trial run goes to `evidence/acceptance.md`.

## What Changes

- New skill `skills/epic-portfolio-review/` (methodology, bundle `meaningfy-building`): `SKILL.md`, the
  reference `overlap-taxonomy.md`, three templates, `scripts/portfolio_facts.py` (the entrypoint) and
  the layered package `scripts/portfolio/` (`design.md` D-11, rule P-0013).
- `agents/epic-planner.md` (third session kind); the tests, the scenario folder and the probes; one
  boundary line each in `spec-stewardship` and `epic-planning`; generated files, README row, CHANGELOG
  line (`tasks.md` lists the files).

## Capabilities

### New Capabilities
- `epic-portfolio-review`: reviewing all open EPICs together against the facts, the owner's decision on
  merges and deferrals, and the hand-over to re-shape.

### Modified Capabilities
- `epic-shape`: the planner gains the portfolio-review session.

## Impact

- Files as in What Changes; no new dependency (`skillery_roadmap` and git optional, DEC-7, DEC-8).
  `workflow-definitions`, `subagent-dispatch` untouched; `spec-stewardship` has no capability spec.
- Roadmap entry the lead adds: initiative `spine`, id `epic-portfolio-review`, `starts_after: []`,
  appetite MEDIUM, summary "Review all open EPICs together against the facts; merge or defer them
  into executable EPICs on the owner's decision."
