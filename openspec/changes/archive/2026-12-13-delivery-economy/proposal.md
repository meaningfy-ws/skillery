# EPIC: Faster, cheaper delivery

**Change id:** `delivery-economy`. **Golden-thread parents:** the living specs `epic-delivery`,
`test-strategy`, `pr-review-modes`, `lean-project-templates` and `test-suite-care`, which the
archived changes `2026-11-29-epic-delivery-test-gates` and `2026-12-05-harden-checks-and-tests`
built; issues #360 (umbrella), #363, #366, #367, #385, #391, #392, #395, #407, #412, #424, #451.
**Prerequisites** (re-checked 2026-12-11, after the owner split `agent-runtime`'s old stage 1
into the EPIC `workflow-engine`): `workflow-engine` owns the navigator text in `stage-loop.md` and
migrates all eleven workflow files, including `epic-delivery.workflow.json`, whose `reviews` block
this EPIC's stage 2 edits; so stage 2 starts after that migration merges. `agent-runtime`'s stages
2 to 4 (role inventory, hook enforcement for subagents) are needed by this EPIC's stage 3 only.
Sibling: `evidence-scope` edits `epic-delivery`, `guardrails` and `test-strategy` too; neither waits,
whichever lands second rebases (its DEC-7).
Seeds and the owner's answers: `inputs/seed.md`, `inputs/qa.md`.
**Re-shaped 2026-12-13** (stage 2 only, DEC-20): the owner questioned the five-lens structure
itself; stage 2 now restructures the review instead of only trimming its sets (`inputs/qa.md`,
round 3).
**Re-planned 2026-12-13** (owner: "yes, re-plan AR and DE now"): stages may not wait for another
EPIC's stages (`flow-delivery`). This EPIC closes after stage 1; stage 2 becomes the EPIC
`review-restructure` (after `workflow-engine` is archived) and stage 3 the EPIC `test-control`
(after `role-rules`, split from `agent-runtime`, is archived). The sections below keep the original
shape as the record; the seeds of the two EPICs carry the moved tasks.

## Appetite

LARGE (DEC-1). Several related capabilities in `epic-delivery`, `project-setup`, `test-strategy`,
`meaningfy-code-review`, `guardrails`, the `code-reviewer` agent and one hook; defaults move and a
per-repository setting is added; three stages. Not VERY LARGE: no new bundle, no skill removed.
The re-shape moves a boundary inside one skill and its agent (five lenses become three) and stays
LARGE; if stage 2 outgrows it, it splits into its own EPIC (DEC-1's fallback). At most four
elicitation rounds; rounds 1 to 3 are answered.

## Why

A delivery run spends wall time and money where it buys nothing: parallel sessions on one machine
fight over tests (a full gate took 38 minutes against 13 idle, and two builders spent about 2.5
hours in wait loops), reviewers write findings the floor discards by design (92 % of 147 findings),
five lenses split one review into regions that mostly report the same defect at different scales,
each run walking every catalogue entry of its region, and every repository gets the same merge
rule although some cannot run CI. Open now because the
mechanism and the evidence exist (rdf-persistence measurements, the issue counts) and `agent-runtime`
is about to supply the enforcement the last part needs.

## Solution outline

Three stages, in the owner's order (DEC-12). Each is one measurable saving; outcomes, not buttons.

**Stage 1. Merge policy per repository.** A repository states in its own rules how a merge is
earned: `merge-on: ci | local-gates` and `ci-lanes: all | partial`, defaults `ci` and `partial`,
which are today's behaviour (DEC-9). The lead reads the setting. With `local-gates` it merges on
the full-gates result pasted in the PR body and the merge report says CI did not run. With
`ci-lanes: all` the local full run after the fix pass (T3) is dropped and CI on the head commit is
the full run. The merge command waits for the head commit's workflow runs and needs at least one
(#407). An escalation reached when nobody can answer stops the session with the question in the
hand-over note; the lead proceeds only on an item the PLAN or the grant marks reversible, with a
named way to undo or confirm (DEC-10).
Closes: #451, #407, #395, #412.

**Stage 2. A lighter review, restructured from evidence** (re-shaped, DEC-20). Five lenses become
three (DEC-14): **Correctness** (today's L2: specs, tests, docs agree with the code), **Design**
(L3, L4 and L5 as one region: structure, clean code, reuse, refactoring) and **Security** (L1). A
run is diff-driven, not a walk of every catalogue entry: the reviewer reads the diff and the spec,
looks for real defects, cites a catalogue id when one applies, and skips what a static check named
in the brief enforces (DEC-15). The sets: per stage one Correctness+Design run, none for a small
stage of a LARGE or larger EPIC with no recorded risk, where the checker remains the four-eyes pass
(DEC-16); at the epic end,
in place of the last stage's run, Correctness and Design as two runs over only what no stage's
review saw: the last stage's own diff, files listed by two or more PRs, skipped stages, docs and the spec deltas
(DEC-17). Security moves to the adversarial tester, which runs on a security surface with the
security checklist; the Security lens runs only in the deep review on a recorded risk, which is
three runs from LARGE up (DEC-18). `code-reviewer` accepts these without a `D-n`, building on the
merged PR #416. Reviewers report every Critical in full, at most five Warnings per lens, no
Suggestions unless refactoring is asked; floor items go to one follow-up issue the design links,
with a count in the PR body; the result line is unchanged (DEC-7). A named developer option, per
EPIC, fixes every accepted finding in the one fix pass, lifting the cap for that EPIC; the default
stays the Critical-only floor (DEC-7). Correctness also flags a test that repeats an equivalence
class or a lower tier, and Security cites `AP-SPARQL-FROM-STRINGS` (DEC-8). Each delivered EPIC
records its reviewer runs, their tokens and the findings accepted, so the next decision rests on
our own numbers (DEC-19).
Closes: #391, #392, #424, #385.

**Stage 3. Test control for parallel sessions.** Starts after `agent-runtime` stages 2 to 4 give the
role inventory and subagent hook enforcement (DEC-3). `test-strategy` states the rules learned
twice: seed only where builders will run the selection, a seed pass is the unit and feature result,
one `make check-all` per stage. `epic-delivery` adds the lead's stage-start seed (not when no
builder runs) and the guards line in every builder brief (DEC-5). `no-poll-loops` denies `tail
--pid`, `tail -f | grep -m1` and `timeout` around a wait in every session; heavy lanes and `uv sync`
in a builder session are denied through `agent-runtime`'s mechanism, with the remedy in the message
(DEC-5). `project-setup` templates the lanes, `test-seed`, testmon `test-changed`, the pins, the
ignore line and the lane-check test, citing rdf-persistence's queue; a scaffold without that
dependency keeps serial lanes and gets the queue through a documented opt-in profile (DEC-4).
`agent-runtime` owns the generic wrapper and `pkill` guards; this stage owns each repository's
lane list and the queue.
Closes: #360, #363, #366, #367.

Outside the EPIC, as direct PRs (DEC-2): #411 (mapper batch and rows per write) and #434
(`phase_times` keeps every session).

## Key decisions

- **DEC-1**: One LARGE EPIC, three stages — the clusters share files (`stage-loop.md`, the workflow
  file) and one measure, cost of a delivery; rejected: VERY LARGE, or two EPICs split at the
  `agent-runtime` dependency (the fallback if scope grows).
- **DEC-2**: #411 and #434 leave as direct PRs; #407 stays — they move no boundary, and #407 edits
  the same merge step as #451; rejected: keeping all in the EPIC.
- **DEC-3** *(re-checked 2026-12-11 after the split)*: `workflow-engine`'s workflow-file migration
  merges before this EPIC's stage 2 edits the `reviews` block; `agent-runtime` stages 2 to 4 merge
  before this EPIC's stage 3 hook and brief work; stage 1 (merge policy) waits for neither. Rejected: our own role list (duplicates the inventory), or waiting for all.
- **DEC-4**: The test tooling stays in rdf-persistence's testkit; skillery templates the
  Makefile, pins, ignore line and lane-check test and cites the rest. A scaffold without the
  dependency keeps serial lanes and opts in through a documented profile; the cross-repository
  queue is in the template only for that opt-in. Rejected: rdf-persistence as a default
  dependency; a forked queue script in the template.
- **DEC-5**: The rules of #366 and the #360 comment go to the skills now, T1 stays until the hook
  ships; the hook is built in two parts: waits first, by extending `no-poll-loops`; builder-session
  denials on `agent-runtime`'s mechanism. Rejected: skills state intent only; a new mod for both.
- **DEC-6** *(superseded 2026-12-13 by DEC-14 to DEC-18; kept for the trail)*: The default review set is #391's: per stage L2+L3, epic end `[[L2],[L3,L4,L5],[L1 on a
  security surface]]`, deep review four runs. A security surface is a diff touching access
  control, input parsing at a trust boundary, secrets, subprocess, or serving files (#391). The per-EPIC import-contract judgement is dropped
  (the epic-end L3+L4+L5 run covers it). Rejected: per-stage only; today's sets; a separate L3
  judgement.
- **DEC-7**: Reports are capped as in #392; the cap is lifted for an EPIC that uses the named
  fix-everything option (#385), default floor unchanged, still one fix pass. Rejected: no cap;
  cap on Suggestions only; keeping #385 as a repository override; rejecting it.
- **DEC-8** *(amended 2026-12-13: the lens names follow DEC-14, the success read follows DEC-19)*:
  One edit of `meaningfy-code-review` carries #424, #391 item 2, the SPARQL line and the
  restructure of DEC-14 and DEC-15; review-set success is read on the next two EPICs and gates
  nothing here. Rejected: several edits; a gate on this EPIC.
- **DEC-9**: One per-repository setting in the repository's `AGENTS.md` or rules: `merge-on: ci |
  local-gates`, `ci-lanes: all | partial`, defaults `ci` and `partial`; T3 dropped only under
  `ci-lanes: all` and never with `local-gates`; the merge command requires head-commit runs unless
  `local-gates`. Rejected: a key in the workflow file; two settings; dropping T3 everywhere;
  keeping T3 and closing #395.
- **DEC-10**: An unattended escalation defaults to stop, with the question in the hand-over note;
  proceed only on an item marked reversible, with a recorded undo; stop before the merge, never
  after; never for anything that leaves the company. Rejected: always proceed.
- **DEC-11**: `workflow-engine` owns the navigator text in `stage-loop.md` (since the 2026-12-11
  split); `agent-runtime` owns the generic wrapper and `pkill` guards; this EPIC owns per-repository lane lists and the queue. No second
  edit of the same lines. Rejected: this EPIC re-homing the warnings.
- **DEC-12**: Order, set by the owner and re-stated after the 2026-12-11 split: stage 1 (merge
  policy) alongside `workflow-engine` and `agent-runtime`; stage 2 (review set) after
  `workflow-engine`'s workflow-file migration; stage 3 (test control) last, after `agent-runtime`'s
  enforcement. Rejected: test control first.
- **DEC-13**: The EPIC proves itself by eight scenarios (queue wait with no lost pass and a
  measured smaller selection; the wait hook denies and the near-miss passes; builder heavy-lane
  denial; reviewer accepts the new sets and refuses an unauthorised grouping; the cap; the merge
  setting including the #407 case; unattended stop; a baseline of one comparable stage with and
  without the changes). They become `.feature` files in the PLAN.
- **DEC-14** *(re-shape)*: Three lenses replace five: `correctness` (L2's region), `design` (the
  union of L3, L4 and L5) and `security` (L1). The ids are words, not numbers, so a renamed lens
  is never read as an old one, and `architecture`'s L1 to L4 levels no longer collide. The
  `cosmic-python` catalogue is regrouped, not edited. Rejected: one review with no lenses (loses
  the one lens the counts show finds defects alone); keeping five (owner); keeping the L ids.
- **DEC-15** *(re-shape)*: A run is diff-driven: read the diff, the spec and the gate report, look
  for defects, cite a catalogue id where one applies, stay silent where nothing is wrong. The
  region tells a run what is its own; it is no longer a list walked entry by entry. Entries a
  static check named in the brief enforces are skipped. Rejected: exhaustive minus static checks;
  exhaustive only on a recorded risk.
- **DEC-16** *(re-shape)*: From LARGE up, where `small_stage` already lives, a stage that is not
  the last build stage, has no recorded risk, touches no security surface and adds at most
  `small_stage.max_added_lines` lines gets no review run; the checker stays its four-eyes pass and the
  epic-end runs read it (DEC-17). The threshold is 150 added lines outside tests and docs, an
  assumption the DEC-19 measure checks. Not at MEDIUM: its few stages end in the epic-end set,
  so a skip saves little there. Rejected: a skip at any size or appetite; no skip.
- **DEC-17** *(re-shape)*: The epic-end runs read only what no stage's review saw: the last stage's
  own diff, the files listed by at least two of the EPIC's PRs, the stages skipped under DEC-16, the docs, the spec deltas against their
  scenarios, and the accepted findings of earlier stages. Rejected: the whole diff again.
- **DEC-18** *(re-shape)*: Security moves to the adversarial tester: on a security surface the
  tester runs (its condition gains that case) with the security checklist of the `security`
  lens's region and writes attacks as tests. The `security` lens runs only in the deep review on a
  recorded risk, which is three runs (`correctness`, `design`, `security`) from LARGE up. Rejected:
  a Security run on every security surface (the owner chose the tester).
- **DEC-19** *(re-shape)*: Each delivered EPIC records its reviewer runs, their tokens and the
  findings raised and accepted per lens, read by `session-retrospective` into
  `evidence/review-cost.md`. Success on the next two EPICs: reviewer runs and their tokens per stage
  down against the DEC-13 baseline, and no accepted defect found later (checker, tester, CI, or a
  bug after merge) in a region a run skipped. Rejected: a new counting tool.
- **DEC-20** *(re-shape event, 2026-12-13)*: Stage 2's bet changed from "trim the five-lens sets"
  to "restructure the review and trim it"; the owner's question and answers are round 3 of
  `inputs/qa.md`. Stages 1 and 3 are unchanged. DEC-6 is superseded and DEC-8 amended, not deleted.

## Rabbit-holes

- Tuning testmon for non-Python files; the seed is per tree and costs minutes (accepted, stated in
  the template).
- A perfect definition of "security surface"; the lead judges and records it per stage.
- A perfect small-stage threshold; 150 lines is assumed and the measure (DEC-19) tunes it.
- Re-wording every old result line or archived change that names L1 to L5; old lines stay legal.
- Re-deriving the review yield statistics; one repository's counts are the evidence, the follow-up
  measure (DEC-8) is the check.
- A role-aware hook before `agent-runtime` defines roles.
- Reconciling the cap with #424's new Warning: it is one of the five, no special case.
- Risks of the world (a lighter set misses a defect, a red CI unseen, a hook false positive,
  `agent-runtime` slipping) are elicited in round 1 as R1 to R7 and become `RISK-` entries in the
  PLAN.

## No-gos

- No new test framework and no queue code written in skillery (DEC-4).
- No change to the content of the full gates or to any CI definition.
- No new catalogue entry and no edit of the `cosmic-python` catalogue: the lenses regroup it
  (DEC-14).
- No new reviewer or agent (the tester stays the opt-in builder brief, DEC-18); no role inventory (`agent-runtime`'s) or engine work (`workflow-engine`'s).
- No cross-repository queue beyond the template's opt-in profile.
- No change to `gh pr merge --auto` for repositories with branch protection.
- The open decisions #384 and #211 are not touched; #411 and #434 are not delivered here.

---

## Reconciliation at close (2026-12-13)

| Part | Delivered | PR |
|---|---|---|
| Stage 1, merge policy (tasks 1.1 to 1.7) | yes | #459 |
| P-0009 restated as `merge-on: local-gates; ci-lanes: partial` (O-3) | yes | #468 |
| Stage 2, the review restructured (tasks 2.1 to 2.10) | no: moved to `review-restructure` | #480 (re-plan) |
| Stage 3, test control (tasks 3.1 to 3.8) | no: moved to `test-control` | #480 (re-plan) |
| Close: delta split, stage 1 docs, archive (tasks 4.1 to 4.3) | yes | this PR |

**Delivered.** The `merge-policy` capability; in `epic-delivery`, T3 under `ci-lanes: all`, the
full gates before the pull request and CI as the second run, the fix pass ending in CI alone where
the policy says so, and the merge command with `merge-ready.sh`; in `test-strategy`, the ladder's
clause for CI as the full run. The spec deltas left in `specs/` are exactly these.

**Not delivered, and why.** The owner re-planned on 2026-12-13 so that no stage waits for another
EPIC's stage. Stage 2's deltas (`pr-review-modes`, the review parts of `epic-delivery`) moved to
`openspec/changes/review-restructure/specs/`; stage 3's (`test-control`, `test-strategy`'s seed
rules and queue name, `lean-project-templates`, `subagent-dispatch`) to
`openspec/changes/test-control/specs/`. Issues #451, #407, #395 and #412 are closed by stage 1;
#360 stays open, carried by `test-control`. The sections below are the original shape, kept as the
record.

## What Changes

As shaped; what was delivered is in the reconciliation above.

- `epic-delivery`: the merge and CI setting read by the lead, the head-commit run watch in step 6,
  T3 under `ci-lanes: all`, the unattended-escalation rule, the stage-start seed and builder guards
  line, the fix-everything option; the review sets in `epic-delivery.workflow.json`'s `reviews`
  block, which stays (owner, 2026-12-11: the workflow engine is kept, in `workflow-engine`).
- `meaningfy-code-review` and the `code-reviewer` agent: three lenses in place of five, the
  diff-driven procedure, output cap and Critical calibration, lens-skip for static checks, the
  repeated-test Warning, the SPARQL line, the accepted default sets.
- `epic-delivery`: the tester's security condition and checklist, the small-stage skip, the
  scoped epic-end input; `session-retrospective`: the review-cost record.
- `mods/navigator`: the three lens ids, `epic_end`, a `small_stage` with no reviewer.
- `test-strategy`: the three seed and gate-count rules.
- `project-setup`: Makefile, pins, `.gitignore`, lane-check test, opt-in queue profile.
- `mods/no-poll-loops` and `hooks.yaml`: the wait denials; builder-session denials on
  `agent-runtime`'s mechanism.
- **BREAKING** (behavioural, for repositories that override locally): the lens ids, the default
  review sets and the report cap change; a workflow override naming L1 to L5 is reported invalid
  until renamed (the CHANGELOG gives the map); a repository rule such as rdf-persistence's P-0005
  becomes redundant.

## Capabilities

### New Capabilities
- `merge-policy`: the per-repository merge and CI setting, the head-commit run rule, T3 under
  `ci-lanes: all`, and the unattended escalation default.
- `test-control`: seed, selection, queue and builder guards for parallel sessions, including the
  hook denials.

### Modified Capabilities
- `epic-delivery`: stage loop (stage-start seed, floor and the fix-everything option, follow-up
  issue).
- `pr-review-modes`: three lenses, the diff-driven procedure, default review sets, the cap and
  Critical calibration, the lens edits.
- `test-strategy`: the seed and gate-count rules.
- `lean-project-templates`: the test-control template files.

## Impact

Skills `epic-delivery`, `meaningfy-code-review`, `test-strategy`, `project-setup`, `guardrails`
(brief and wait text), `session-retrospective`; agent
`code-reviewer`; the `navigator` and `no-poll-loops` mods and `hooks.yaml`;
the review sets in `epic-delivery.workflow.json`'s `reviews` block, which stays where it is and
which this EPIC's stage 2 changes after `workflow-engine` migrates the file (owner, 2026-12-11:
the engine is kept, superseding the round-2 move into `stage-loop.md`); `make bundles`, `make skill-inventory` and
`make validate` after each stage; the user manual and CHANGELOG lines for the installer. Dependencies:
`workflow-engine`, `agent-runtime`; rdf-persistence for the opt-in queue profile.
