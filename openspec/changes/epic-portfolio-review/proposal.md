<!-- STATUS 2026-12-16: SHAPED from the session record inputs/session-2026-12-16.md in a subagent
     session that cannot ask: every DEC is decided by recommendation, 2026-12-16, to validate
     (R-0027). Q&A: inputs/qa.md. Not yet on openspec/roadmap.yaml (the lead adds the entry).
     Next: a fresh planning session from handover.md. -->

# EPIC: epic-portfolio-review — review the open EPICs together, against the facts

**Starts after:** none

It shares `bundles.yaml`, the generated `bundles/` tree, `tests/trigger_probes.yaml`,
`tests/ownership.yaml`, `docs/skill-inventory.md` and `CHANGELOG.md` with every EPIC in flight, and
`agents/epic-planner.md` (read only) with `workflow-contract` task 3.1: all start, the later lands and
rebases (DEC-14).

Golden-thread parents: the recorded failure case
[`inputs/session-2026-12-16.md`](inputs/session-2026-12-16.md) (findings, overlap taxonomy, trace);
the development method's principle 5 (failure-first) and §3 (a new skill is an EPIC); `epic-shape`
"EPICs depend on EPICs, never stages on stages" and "The PLANs of an initiative are checked together";
`roadmap` "Each EPIC's position is derived from its change folder"; `spec-stewardship` *The roadmap*;
governance placement rule 2.

## Appetite

**MEDIUM.** One new capability: one skill (body, one reference, two templates) with one facts script
and its fixture test, one agent description change with its scenario and probes, and one scenario
folder. If it needs a workflow file, a navigator change, a new agent or opponent, a ninth check or a
roadmap schema change, it has outgrown this appetite: that part is another EPIC (DEC-13, R-0022).

## Why

On 2026-12-16 a review of the nine open EPICs found that status text disagreed with the repository
in every cluster: headers said "not yet gated" over a passed gate, delivered code sat in an EPIC the
roadmap called "shaped", a proposal waited on three changes archived three days before, a fixed
ticket stayed open, and an open EPIC contradicted one archived the same day without naming it
(`inputs/session-2026-12-16.md`, *Findings*). Seven of the nine had been shaped in five days, eight
in one night with the owner away, so overlaps and conflicts piled up faster than anyone read them.
The review worked: four clusters, three merges into executable main EPICs, the rest deferred with a
note. But it ran on one lead's improvisation, cost a whole session, and no skill holds its method:
the next review starts again from nothing.

## Solution outline

Outcome: any session can review all open EPICs of a spine repo in one sitting, starting from a facts
report no status line can contradict, and end with the owner's decisions applied and one hand-over
note per cluster to re-shape.

- **A methodology skill, `epic-portfolio-review`, without a workflow file** (DEC-1, DEC-2). Four
  phases: *facts* (run the script, read its report before any proposal), *diagnose* (read the open
  EPICs and the archived ones the report lists; group them into clusters; name each overlap by the
  taxonomy), *decide* (one decision round to the owner: per cluster the main EPIC, what it absorbs,
  what is deferred, and the status corrections), *apply* (the corrections, the deferral notes, the
  roadmap moves, one hand-over note per cluster). By default re-shapes are ordinary shaping sessions
  started from those notes (DEC-4); when the owner asks for subagents, the review fans out one per
  cluster and the lead integrates (DEC-16).
- **The rules the session learned**, held once in the skill: facts before reading; a merge is a cut,
  not a union (the main EPIC absorbs only what reads its contract and fits its appetite); the
  deferral note "DEFERRED <date> by owner decision: merged into <main>; what moved, what stays, what
  resumes it", its todos in the deferred EPIC's `tasks.md`; a re-shape cites DEC and task ids, never
  line numbers, and renames no id in another folder.
- **The facts script** `scripts/portfolio_facts.py`, standard library only, read-only. Per open change:
  shaping date, last touch, ticks, last gate line, header, the count of decisions taken by
  recommendation and still to validate; then eight checks, each from a seed item (DEC-6): PF-1 header
  behind the facts; PF-2 work landed in an open folder; PF-3 an archived change named as if open;
  PF-4 a change archived since this one was shaped and never named; PF-5 a roadmap ticket a later
  commit fixed; PF-6 a folder without `proposal.md`; PF-7 a cited agent or skill that does not exist;
  PF-8 a hand-over that names a ticked task. A position column comes from `skillery_roadmap` when it
  is importable, and is listed as skipped otherwise (DEC-7, DEC-8).
- **One reference**, `references/overlap-taxonomy.md`: the nine overlap kinds of the seed, each with
  how it is found and how a decision resolves it. **Two templates**: the deferral note and the
  cluster record written into the main EPIC's `inputs/` (DEC-5).
- **`epic-planner` gains a third session kind**, the portfolio review: it loads the skill on demand,
  its goal names `explore` and `decide` of `epic-shaping`, it stops when the decision is applied and
  the hand-over notes are written, and it re-shapes a cluster in the same session only through the
  subagent fan-out the owner asks for (DEC-3, DEC-16).

## Key decisions

All by recommendation, 2026-12-16, to validate (R-0027); the options and reasons are in
[`inputs/qa.md`](inputs/qa.md).

- **DEC-1**: A new skill — `spec-stewardship` cares for one change after authoring and for `specs/`,
  and `epic-planning` is at 16.8 KB and shapes one EPIC or one initiative; rejected: a section of
  either.
- **DEC-2**: Type `methodology`, no workflow file — a workflow needs exactly one lead whose primary
  skill hosts it (`workflow_lead`), which forces a new agent, and a `portfolio` variant of
  `epic-shaping.workflow.json` collides with `workflow-contract` task 3.1; rejected: a workflow file
  now (the variant is a later EPIC after `workflow-contract`).
- **DEC-3**: `epic-planner` leads, as a third session kind, the skill loaded on demand — no rule of
  governance rule 2 calls for a new agent, and a preload would cost every shaping and planning
  session; rejected: a new agent, `team-lead`, a preload.
- **DEC-4**: The review session ends at the applied decision and one hand-over note per cluster; each
  re-shape is its own shaping session, so integration dissolves (decision applied to the roadmap first,
  no cross-folder renames) — `epic-planner` refuses handing shaping on and `epic-planning` makes a
  fresh session per EPIC mandatory; rejected: the trace's re-shape and integrate phases in one session.
- **DEC-5**: The record of each cluster goes into its main EPIC's `inputs/`; housekeeping becomes
  roadmap tickets or archive requests to `spec-stewardship` — rejected: a new `openspec/reviews/` store.
- **DEC-6**: The script runs exactly PF-1 to PF-8, one per catchable seed item; what another EPIC
  delivered, a mechanism claim, a protocol breach (6c68f77a) and the overlap kinds stay judgment —
  rejected: an LLM step; checks with no seed item.
- **DEC-7**: No check needs a derived position; the position is a display column from
  `skillery_roadmap` when importable — the position rule keeps one owner; rejected: re-implementing
  it; importing it for every check.
- **DEC-8**: No `openspec/changes/`: stop with a message and a non-zero code; no roadmap or YAML
  reader: PF-5 and the position column skipped with the reason; no git history: the git-based checks
  skipped with the reason — rejected: silent gaps.
- **DEC-9**: The acceptance test is a frozen fixture built from commit `f6274ee9` with a replayed git
  history; every seed row is flagged with its evidence and a clean control change is not — rejected:
  the live tree.
- **DEC-10**: The methodology is proven by a scenario under `tests/scenarios/` on the same fixture,
  run with and without the skill under the owner's approval row (X-12), a Gherkin scenario for
  `epic-planner`, and two probes; the trial run is a real review — rejected: probes only.
- **DEC-11**: A merge, a deferral or a re-shape is always the owner's decision; status corrections are
  applied and listed; with the owner away a merge is recorded, not applied — rejected: merging by
  recommendation.
- **DEC-12**: The facts report and the owner's decision are the opponents; each re-shape keeps
  `plan-attacker` and `gate-runner` in its own session — rejected: a new opponent.
- **DEC-13**: Appetite MEDIUM with the cut line above — rejected: carrying the workflow variant.
- **DEC-14**: Starts after none; shared files rebase — rejected: waiting for `workflow-contract`.
- **DEC-15**: Name `epic-portfolio-review` — rejected: `epic-stewardship` (collides with
  `spec-stewardship`).
- **DEC-16** (owner, 2026-12-16; amends DEC-4, which conflicted with P-0006) Both paths. By default
  the review ends at the applied decision and one hand-over note per cluster, each re-shaped in its
  own fresh session (DEC-4). When the owner asks for subagents (P-0006), the review session fans out
  one subagent per cluster, as in the traced session: each owns its cluster's folders only, re-shapes
  and re-plans with its own plan attack and gate runs, commits nothing, and reports a learning log;
  the lead keeps the shared files (`openspec/roadmap.yaml`, `CHANGELOG.md`), makes the cross-folder
  id renames after the peer that owns the folder has finished, runs `make roadmap` and
  `make validate`, and commits once. The brief is a template of the skill
  (`assets/templates/cluster-brief.md`). Rejected: always fanning out (cost per review, a long
  session); DEC-4 alone (drops the path the owner asks for).

## Risks

- **RISK-1** headers are free text, so PF-1 misses some phrasings; the report prints header and facts
  side by side. **RISK-2** the fixture is frozen and may age; accepted. **RISK-3** a repository without
  `Refs:` trace lines starves PF-2; the report counts trace lines. **RISK-4** the baseline waits for
  model spend approval; the fixture test proves the script meanwhile. **RISK-5** PF-4 lists many
  changes for an old EPIC; accepted.

## Rabbit-holes

- Clustering EPICs automatically (by text similarity or an LLM): the diagnosis is reading; the script
  only gives facts.
- Parsing every header phrasing: PF-1 keeps a short phrase list, grown only by a seed case.
- Copying the whole archive into the fixture: trim to the files the checks read.
- Ranking PF-4's list or guessing which archived change contradicts an open one: listing is the job.
- Re-deriving positions or stages: `skillery_roadmap` owns them.

## No-gos

- No workflow file and no navigator change (DEC-2); no new agent or opponent (DEC-3, DEC-12).
- No re-shape, plan or integration inside the review session unless the owner asks for subagents
  (DEC-4, DEC-16).
- No merge or deferral without the owner's decision (DEC-11); the script never writes (INV-1).
- No edit of `spec-stewardship`'s or `epic-planning`'s method beyond a pointer in their boundary.
- No roadmap schema change and no new store under `openspec/` (DEC-5).

## What must be proven

- On the `f6274ee9` fixture the script flags the eight seed rows (`inputs/qa.md` Q6) with their
  evidence, and the control change stays clean (DEC-9).
- Without a spine, a roadmap or git the script behaves as DEC-8 says, listing each skipped check.
- The invariants INV-1 to INV-5 of `inputs/qa.md` hold.
- `epic-planner` in a review session stops at the applied decision and the hand-over notes, and
  refuses to re-shape a cluster in it unless the owner asks for subagents; asked, it fans out one
  subagent per cluster with the cluster brief and keeps shared files and renames itself (Gherkin,
  both paths; DEC-16).
- The positive probe loads `epic-portfolio-review`; the near-miss "groom the specs" loads
  `spec-stewardship`.
- With the owner's approval, the scenario scores higher with the skill than without; the trial run is
  recorded in `evidence/acceptance.md`.

---

## What Changes

- New skill `skills/epic-portfolio-review/` (methodology, bundle `meaningfy-building`): `SKILL.md`,
  `references/overlap-taxonomy.md`, `assets/templates/deferral-note.md`,
  `assets/templates/cluster-record.md`, `assets/templates/cluster-brief.md` (DEC-16),
  `scripts/portfolio_facts.py`.
- `agents/epic-planner.md`: a third session kind in the description and the dispatch contract; a Glue
  step loading the skill in that session.
- Tests: the fixture and its test for the script; a scenario in
  `tests/features/agents/epic-planner.feature`; two probes in `tests/trigger_probes.yaml`; one scenario
  folder under `tests/scenarios/meaningfy-building/epic-portfolio-review/`; `tests/ownership.yaml` gains
  the deferral note and the overlap taxonomy.
- Pointers: one line each in the boundary sections of `spec-stewardship` and `epic-planning`.
- Generated and user docs: `bundles.yaml` and `make bundles`, `make skill-inventory`, a README row,
  a CHANGELOG line.

## Capabilities

### New Capabilities
- `epic-portfolio-review`: reviewing all open EPICs together against the facts, the owner's decision
  on merges and deferrals, and the hand-over to re-shape.

### Modified Capabilities
- `epic-shape`: the planner gains the portfolio-review session, apart from shaping and planning.

`workflow-definitions` and `subagent-dispatch` are not modified (DEC-2, DEC-4); `spec-stewardship`
has no capability spec.

## Impact

- Files: the new skill folder; `agents/epic-planner.md`; `skills/spec-stewardship/SKILL.md` and
  `skills/epic-planning/SKILL.md` (one boundary line each); the tests above; `bundles.yaml` and the
  generated files; `README.md`; `CHANGELOG.md`.
- Dependencies: none new. `skillery_roadmap` is optional (DEC-7); git is optional (DEC-8).
- Roadmap entry the lead adds (this session edits no roadmap file): initiative `spine`, id
  `epic-portfolio-review`, `starts_after: []`, appetite MEDIUM, summary "Review all open EPICs
  together against the facts; merge or defer them into executable EPICs on the owner's decision."
- A later EPIC, once `workflow-contract` is archived: a `portfolio` variant of the shaping workflow,
  so the navigator shows the review's phases (DEC-2).
