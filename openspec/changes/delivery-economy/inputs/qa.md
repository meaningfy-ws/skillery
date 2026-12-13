# Q&A record: delivery-economy

**Secondary input, never groomed.** Round 1, asked 2026-12-11 (by the planner subagent, relayed
by the lead). Answers blank; each answered question that becomes a key decision gets a `DEC-` id.
Format per `epic-planning/references/seed-intake.md`. Each question: one concern, options,
recommendation (Rec) and why.

## Round 1 answered 2026-12-11 by the owner: "all recommended"

Every Q1 to Q25 takes the recommended option (the `Answer:` lines below say so), with these
confirmations and facts:
- Q1 LARGE, one EPIC. Q2 #411 and #434 leave as direct PRs; #407 stays.
- Q4/Q5/Q9: `agent-runtime` owns re-homing the navigator text in `stage-loop.md` lines 112-113 and
  the generic wrapper-matching and `pkill` guards; this EPIC owns the per-repository lane lists and
  the test queue.
- Q12: PR #416 was MERGED on 2026-12-05; this EPIC builds on it.
- Q14: the "fix every finding" option is named, per EPIC; the default stays the Critical-only floor.
- Q18/Q19: one per-repository setting `merge-on: ci | local-gates`, `ci-lanes: all | partial`,
  default today's behaviour; T3 is dropped only under `ci-lanes: all`.
- Q21: default stop with the question in the hand-over note; proceed only on items marked
  reversible.
- Q25 is overridden by the owner (see Q25).

Understood so far (confirm by answering, no separate turn): this EPIC makes delivery cheaper in
three ways (controlled test runs, a review set sized by evidence, a per-repository merge policy),
works from the open issues listed in `seed.md`, and builds on `agent-runtime`.

## Scope and size

## Q1: What appetite, and is this one EPIC?
- Asked because: three clusters touch `epic-delivery`, `project-setup`, `test-strategy`,
  `meaningfy-code-review`, `guardrails`, a hook, `test-suite-care` and the reviewer agent: a
  boundary moves and artifacts migrate (LARGE), and the cap is four rounds.
- Options: (a) one LARGE EPIC, three stages as proposed; (b) VERY LARGE; (c) cut: two EPICs.
- Rec: (a) LARGE, one EPIC, with Q2 applied. The clusters share files (`stage-loop.md`, the
  workflow JSON) and one measure (cost of a delivery), and you want few EPICs. If you prefer the
  cut, split by dependency on `agent-runtime`: EPIC 1 = review set + merge policy (no
  dependency), EPIC 2 = test control (needs the inventory).
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q2: Which issues leave the EPIC as direct PRs?
- Asked because: #411 (batch size and 40-row writes in `scenario-map.md`) and #434 (`phase_times`
  append) move no boundary; `AGENTS.md` sends such wording/script fixes to a direct PR. #407 (the
  watch command) is a defect fix too.
- Options: (a) #411, #434 and #407 as direct PRs now, outside the EPIC; (b) keep all in the EPIC;
  (c) only #411 and #434 out, #407 stays (it shares step 6 with #451).
- Rec: (c). #407 and #451 edit the same step 6 and the same merge command; #411 and #434 are
  independent and cheap, and failure-first needs only their recorded failure case.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q3: What is the EPIC's golden-thread parent?
- Asked because: the proposal must cite a parent requirement or architecture. Candidates read:
  the `epic-delivery` and `test-strategy` specs touched by `epic-delivery-test-gates`, and the
  `agent-runtime` EPIC.
- Options: (a) the existing `epic-delivery` / `test-strategy` capabilities plus `agent-runtime`
  as a prerequisite; (b) a new parent note you name.
- Rec: (a); the specs are the living truth and a new parent adds nothing. Confirm that no
  initiative or ADR above them exists that I did not read.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Dependency on agent-runtime

## Q4: What exactly does this EPIC take from agent-runtime, and may it start before it lands?
- Asked because: #367 part 2 (deny heavy lanes in builder sessions) needs role definitions and
  subagent hook enforcement (#327, #441); the stage-loop warnings (`fixer_max_red_runs`, the
  band's `accept`) move out of the navigator, which `agent-runtime` retires; builder briefs would
  cite the role inventory (tools, model, effort: #446). I cannot see that EPIC yet.
- Options: (a) hard dependency for the hook and brief work only: it waits for the inventory and
  the hook mechanism, the rest (review set, merge policy, #367 part 1) starts at once; (b) full
  dependency, nothing starts; (c) no dependency, own simple role list in this EPIC.
- Rec: (a). Part 1 of #367 and the review and merge work depend on nothing, and (c) would
  duplicate the inventory and violate one owner per fact.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q5: Who owns the stage-loop warnings the navigator carries (`fixer_max_red_runs`, red-run counts)?
- Asked because: `stage-loop.md` lines 106-113 say "the navigator warns"; once it is retired the
  rule must be a skill rule, a hook, or gone. The same hook machinery is #367.
- Options: (a) `agent-runtime` re-homes them, this EPIC only reads the result; (b) this EPIC
  re-homes them as hook intents in `hooks.yaml` next to #367; (c) drop the warning, keep the
  rule text.
- Rec: (a), and this EPIC's text edits to the same lines of `stage-loop.md` wait for it, to avoid
  two edits of the same text. Please confirm the `agent-runtime` shaper agrees (overlap).
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Stage: test control

## Q6: Where does the test-control tooling live for a scaffold with no rdf-persistence?
- Asked because: #363 says the queue lives in `rdf_persistence.testkit`; the scaffold may have no
  such dependency. The template cannot carry both.
- Options: (a) scaffold takes `rdf-persistence` as a test-only dependency for Python archetypes;
  (b) scaffold keeps serial lanes, and only repositories that already depend on it get the queue,
  through a documented opt-in profile; (c) skillery ships its own small queue script in the
  template.
- Rec: (b): (a) makes every scaffold depend on an RDF library, (c) forks a proven mechanism and
  breaks reuse before implementing. Choose (a) if most of your new repos use rdf-persistence
  anyway.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q7: Is the cross-repository queue (one machine-wide lock) in scope, or only per-repo lanes?
- Asked because: #360 says "other repositories don't queue yet" and that the hook items and the
  cross-repository queue are "the parts only skillery can provide"; the queue is a file lock
  shared by name across repos, so each scaffold must use the same lock path.
- Options: (a) in scope: one documented lock path and label convention in the template; (b) out:
  lanes and seed only, the queue stays a repository concern.
- Rec: follows Q6: (a) if Q6 is (a) or (c); with Q6 (b) the queue is not in the scaffold, so (b).
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q8: Which of #366's rules go to a skill now and which wait for the hook?
- Asked because: #366 asks for the stage-start seed, the guards line in every brief, and a T1
  re-brief trigger "until the hook issue enforces it". The #360 comment also asks `test-strategy`
  to state: seed only where builders will use it, a seed pass is the unit/feature result, one
  `make check-all` per stage.
- Options: (a) write all three in skills now (`epic-delivery`, `test-strategy`), keep the T1
  trigger, and retire T1 for those commands when the hook ships; (b) skills state only the
  intent, the hook is the enforcement and no T1 text is added.
- Rec: (a); the hook is gated by Q4 and the cost today is the lead reading reports. The seed step
  must not fire when no builder runs.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q9: #367 part 1 and 2: where and how strict?
- Asked because: `no-poll-loops` denies sleep loops; part 1 adds `tail --pid`, `tail -f | grep
  -m1` and `timeout` around a wait, in every session; part 2 denies heavy lanes and `uv sync` in
  builder sessions and needs to know the session is a subagent.
- Options: (a) extend `no-poll-loops` for part 1, and build part 2 on the `agent-runtime` hook
  mechanism; (b) both in one new mod; (c) part 1 only, part 2 left to `agent-runtime`.
- Rec: (a): part 1 ships first and alone; part 2 uses the subagent enforcement of `agent-runtime`
  (Q4). Deny messages name the remedy: a background run, wait for the notice.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q10: Do we maintain queue code, or only template and cite?
- Asked because: cost and ownership. The template port of `test_lanes.py` (every parallel lane
  uses `loadgroup`) is a new test in the template.
- Options: (a) template the Makefile, `.gitignore`, pins and the lane test; the queue code stays
  in rdf-persistence; (b) also copy queue code into the template (as Q6 (c)).
- Rec: (a).
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Stage: review set

## Q11: Which default review set do you adopt (#391)?
- Asked because: the evidence is from one repository (42 PRs, one large epic for overlap); the
  sets drive reviewer cost at every stage.
- Options: (a) as #391: per stage L2+L3, epic end `[[L2],[L3,L4,L5],[L1 only on a security
  surface]]`, deep review (recorded risk, LARGE and up) four runs; (b) per stage L2+L3 only, keep
  the current epic-end set; (c) keep today's sets, ship only the contract change.
- Rec: (a). It is your measured evidence, rule P-0005 already runs it in rdf-persistence, and
  the Q15 follow-up tells whether it was right. "Security surface" as in #391, judged by the lead
  and recorded in `design.md`.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q12: What does PR #416 already settle, and what remains?
- Asked because: #391's comment says PR #416 lets the reviewer accept lenses an active project
  rule names. I do not know its merge state; the EPIC must not redo it.
- Options: (a) EPIC builds on #416 (merged) and only changes the defaults; (b) #416 is still open,
  this EPIC folds the contract change in; (c) drop the contract change from this EPIC.
- Rec: please state the state of #416; if merged, (a).
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q13: How strict is the report cap (#392) below Critical?
- Asked because: #392 caps at five Warnings per lens and no Suggestions, but #385 may want
  everything fixed, and #424 adds a new Warning type ("test repeats a class") that the cap would
  drop.
- Options: (a) cap as #392 (Criticals in full, five Warnings per lens, no Suggestions unless L5
  is asked for); (b) cap only Suggestions; (c) no cap, only the follow-up issue.
- Rec: (a), with the cap lifted when the repository chooses the Q14 "fix all" option, since then
  the lines are not discarded. Result line unchanged.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q14: #385: may a developer choose "fix every finding in the same EPIC"?
- Asked because: owner decision pending; it interacts with the floor (#392), the follow-up issue
  and the fix pass ("no second fix pass").
- Options: (a) a named developer option in the stage loop, set per repository or per EPIC,
  default the Critical-only floor, one fix pass over all accepted findings, each a `D-n`; (b)
  stays a repository override; (c) reject: the floor stays.
- Rec: (a). The preference recurs across your EPICs; a named option is cheap and removes a
  repository rule that contradicts the skill. Keep "one fix pass".
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q15: How do we know the review set worked?
- Asked because: success must be measurable. The result line (`findings`, `accepted`) already
  gives yield per lens.
- Options: (a) check on the next two delivered EPICs: reviewer runs per EPIC down by about a
  third (the #391 estimate is 40 % at epic end) and no accepted defect found only by a dropped
  lens, read with `session-retrospective`; (b) no follow-up measure.
- Rec: (a), as a one-line follow-up, not a gate on this EPIC.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q16: Does L2 flag repeated tests (#424), and do #391 item 2 and the L1 `AP-SPARQL-FROM-STRINGS` line come in?
- Asked because: `harden-checks-and-tests` handed these here (DEC-17); all edit
  `meaningfy-code-review`.
- Options: (a) all three in one edit; (b) #424 and #391 item 2 only; (c) #424 only.
- Rec: (a): one owner, one edit; the SPARQL line is one L1 entry.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q17: The per-EPIC import-contract (L3) judgement left by `harden-checks-and-tests` (D-57)
- Asked because: #391's comment says it is this EPIC's to decide; the mechanical check
  (`make check-architecture`) exists.
- Options: (a) in scope: one L3 judgement at the last build stage; (b) out: the epic-end
  L3+L4+L5 pass of Q11 covers it, record that as the decision; (c) later EPIC.
- Rec: (b), if Q11 is (a): that run already reads the contracts against the architecture; a
  separate judgement is the same work twice.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Stage: CI and merge policy

## Q18: How does a repository declare its merge condition and its CI coverage (#451, #395)?
- Asked because: both are one setting. `SKILL.md` *Authority* already allows a grant that names
  a green full-gates run; #451 wants the repository to choose; #395 needs "CI runs every lane"
  to drop T3.
- Options: (a) one setting in the repository's `AGENTS.md` or rules, for example `merge-on: ci |
  local-gates` and `ci-lanes: all | partial`, default `ci` and `partial`, read by the lead; (b)
  a key in a project file read by `epic-delivery.workflow.json`; (c) two separate settings.
- Rec: (a): a project already owns its rules, no new file, defaults keep today's behaviour. With
  `merge-on: local-gates` the merge report says CI did not run.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q19: Under `ci-lanes: all`, does the EPIC drop T3 (#395)?
- Asked because: DEC-11 of `epic-delivery-test-gates` kept T3 because a CI that skips lanes loses
  the last local run; #395 rates the risk medium.
- Options: (a) drop T3 only when the repository declares `ci-lanes: all`: local run = selected
  tests plus non-test checks, CI on the head commit is the full run; (b) keep T3 everywhere and
  close #395; (c) drop it for every repository.
- Rec: (a). Opt-in, default unchanged; with `merge-on: local-gates` T3 stays (there is no CI).
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q20: The merge command (#407): require runs on the head commit?
- Asked because: the guard passes on one third-party check while the repository's workflows are
  queued; the suggested fix watches `gh run list --commit` runs and needs at least one.
- Options: (a) add the head-commit run watch and the at-least-one-run check to step 6, and say
  that `gh pr checks` alone can miss workflow runs; (b) a warning text only; (c) leave it to
  repositories with branch protection (`--auto`).
- Rec: (a), with a bounded retry for runs that register late; skipped when the repository
  declares `merge-on: local-gates`.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q21: What is the default for an escalation in an unattended session (#412)?
- Asked because: a PLAN-level "goes to the owner" check can fail when nobody answers; under a
  merge grant the lead decided in the owner's place.
- Options: (a) default stop: end the session with the question in the hand-over note; (b)
  default proceed on a recorded decision with a named cheap undo, for items the PLAN marks
  reversible; (c) always proceed.
- Rec: (a) as the default, (b) only where the PLAN or the grant marks the item reversible; never
  for anything that leaves the company. Under a merge grant: stop before the merge, not after.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Proof, risk, no-gos, order

## Q22: What must this EPIC prove (test-scenario interview)?
- Asked because: the design phase writes the `.feature` coverage from these.
- Proposed scenarios (confirm, strike or add):
  1. Two sessions start heavy lanes; the second prints a "waiting for the test queue" line, no
     pass is lost; a builder's task gate selects fewer tests than the full lane on a core change
     (measured, not asserted).
  2. A builder runs `tail --pid=<n> -f /dev/null` or `timeout 590 tail -f ... | grep -m1`: the
     hook denies it and names the background-notice remedy (positive); a plain `tail` of a
     finished log passes (near-miss).
  3. A builder runs `make check-all` or `uv sync` in a shared worktree: denied; the lead's run
     passes (needs Q4).
  4. The reviewer accepts the per-stage L2+L3 pass and the epic-end set without a `D-n`, and
     refuses a grouping nobody authorised.
  5. A review with 12 Warnings returns Criticals in full and at most five Warnings per lens, and
     a result line with unchanged fields.
  6. `merge-on: local-gates`: merge on the pasted full-gates result and a report line saying CI
     did not run. Default: merge only after the head commit's runs succeeded; one queued
     workflow plus one passing third-party check does not merge (the #407 case).
  7. Unattended escalation: the stage stops with the question in the hand-over note.
  8. Baseline: one comparable stage delivered with and without the changes, reviewer runs and
     wall time compared.
- Answer: all eight scenarios confirmed as proposed; proof for 8 as recommended (a comparable
  stage with and without, reviewer runs and wall time). Owner, 2026-12-11. → DEC-13

## Q23: Risks: which do we mitigate, accept or cut?
- Asked because: each needs a `RISK-` id with likelihood, impact, handling. Candidates:
  - R1 the lighter review set misses a defect only a dropped lens finds (evidence is one repo and
    one large epic). Mitigate: Q15 follow-up, deep review kept on a recorded risk.
  - R2 dropping T3 or merging on local gates lets a red CI go unseen (Q18, Q19). Mitigate:
    opt-in, defaults unchanged.
  - R3 the hook denies a legitimate command (false positive on `timeout`, `tail`). Mitigate: deny
    only the exact wait shapes, with near-miss tests.
  - R4 `agent-runtime` slips or changes shape; both EPICs edit `stage-loop.md` and `hooks.yaml`.
    Mitigate: Q4 (a), sequence the edits.
  - R5 testmon selection misses non-Python files; a seed is per tree and costs about 6 minutes.
    Accept, documented in the template.
  - R6 a scaffold gains a heavy dependency (Q6). Mitigate by Q6 (b).
  - R7 the cap hides a real Warning. Mitigate: the follow-up issue and the Q13 lift.
- Options: mitigate R1-R4, R6, R7 and accept R5 as listed, or change.
- Rec: as listed. Add any risk in the world around the EPIC that I missed.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q24: What is out (no-gos), and which rabbit-holes do we name?
- Asked because: no-gos are mandatory.
- Proposed no-gos: no new test framework or queue code in skillery (Q6, Q10); no change to the
  content of the full gates or to CI definitions; no change to the lens catalogue beyond Q16; no
  new reviewer or agent; no `agent-runtime` inventory work; no cross-repository queue beyond Q7;
  no change to `--auto` merge for repositories with branch protection; the open decisions #384
  and #211 are not touched.
- Proposed rabbit-holes: tuning testmon for non-Python files; a perfect "security surface"
  definition; re-deriving the review yield statistics; making the hook role-aware before
  `agent-runtime` defines roles.
- Options: accept, strike or add.
- Rec: as proposed.
- Answer: recommended option (owner, 2026-12-11; see the section "Round 1 answered" above).

## Q25: Delivery order?
- Asked because: the lead proposed test control first, review set second, merge policy third. The
  items with no dependency (review set, merge policy, #367 part 1) can go first and leave the
  `agent-runtime`-dependent items last.
- Options: (a) as the lead's order; (b) merge policy, review set, then test control (hook and
  brief last, after `agent-runtime`); (c) review set first (largest saving per run).
- Rec: (b). It does not wait for `agent-runtime`, and the edits to `stage-loop.md` steps 4 and 6
  come before the navigator text is re-homed. Test control ends with #367 part 2.
- Answer: recommended option (b) in spirit, overridden in detail by the owner, 2026-12-11:
  `agent-runtime` stage 1 (navigator retirement) merges first; then this EPIC runs merge policy,
  then review set, alongside `agent-runtime` stages 2-4; test control comes last, because its
  hook work needs `agent-runtime`'s enforcement. → DEC-12

## Round 2 (owner, 2026-12-11, asked by the lead with both EPICs' open points)

- **R2-Q1: Where do the review sets live once `agent-runtime` removes the workflow files?**
  - Answer: (a) in `epic-delivery`'s text (`stage-loop.md`). `agent-runtime` stage 1 moves them
    there unchanged (its DEC-3); this EPIC's stage 2 changes them there. → Impact, What Changes
  - **Superseded 2026-12-11** by the owner's re-shape of `agent-runtime`: the workflow engine and
    its files are kept and enforced, so the review sets stay in `epic-delivery.workflow.json`.
- **R2-Q2: May this EPIC build on a draft of `agent-runtime`'s inventory schema?**
  - Answer: yes. → DEC-3, DEC-11

## Open, from `evidence-scope` (2026-12-12)

## Q26: When does a long goal stop without success?
- Asked because: in <https://arxiv.org/html/2612.07506v1> (4.8) agents under a goal to continue until
  solved ended in summaries, and one repeated the same estimate 84 times in two days. The paper
  recommends a checkpoint after a fixed number of turns without progress. Here the fixer has a limit
  (`fixer_max_red_runs`) and the merge command has one (D-2), but a builder's task and an EPIC's stage
  have none. Related: DEC-10 stops on a question, not on a lack of progress.
- Options: (a) one line in the builder brief: after *n* gate runs in a row with no new green test, stop and report
  what was tried; (b) a counter in the engine; (c) nothing, the lead notices.
- Rec: (a), in stage 3 beside the guards line, with *n* taken from the fixer's limit.
- Answer: open (owner). The PLAN does not depend on it.

Figures from the same paper, as context only: at least 73.8 M output tokens, USD 16,300 to 27,100 at
list prices; most of 378 delegated tasks were read-only. One project, no control group: no target is
set from them.

## Round 3: re-shape of stage 2 (owner, 2026-12-13, asked by the lead)

The seed, in the owner's words: "Is there any open epic that questions L1-L5 checks? They seem to
be too heavy and I'm not sure if they add any value." Then: "update the epic and add questioning
the lense structure and refactor? And improve economic." The EPIC's no-go "No change to the lens
catalogue beyond DEC-8" kept stage 2 from questioning the structure itself, so this is a re-shape
(`epic-planning`, *When the bet itself is wrong*), not a PLAN revision. Round 3 of the four LARGE
allows.

## Q27: What should the L1 to L5 lens structure become?
- Asked because: in #391's counts L2 finds most defects alone (4 of its 6 accepted); L3, L4 and
  L5 mostly name one defect at three scales (12 of 28 accepted findings came from more than one
  lens, 6 of them L3+L4+L5); L1 overlaps the adversarial tester and finds nothing without a
  security surface.
- Options: (a) three lenses: Correctness (today's L2), Design (L3+L4+L5), Security (L1); (b) one
  review with no lenses; (c) keep five and trim the sets (DEC-6 as it stood); (d) trial first,
  refactor in a later EPIC.
- Rec: (a).
- Answer: (a). → DEC-14

## Q28: What should the review procedure be?
- Asked because: each lens walks every catalogue entry of its region against the diff, the
  heaviest part of a run.
- Options: (a) diff-driven: read the diff and the spec, look for real defects, cite a catalogue id
  when one applies, skip what a static check enforces; (b) exhaustive minus static checks (DEC-8 as
  it stood); (c) exhaustive only on a recorded risk.
- Rec: (a).
- Answer: (a). → DEC-15

## Q29: Which further savings does the EPIC take on? (several allowed)
- Asked because: "improve economic". The model and effort per role is `agent-runtime`'s (#446).
- Options: (a) no review run for a small stage with no recorded risk; (b) the epic-end review reads
  only what no stage's review saw; (c) the adversarial tester carries the security checklist; (d)
  measure runs, tokens and accepted findings per EPIC.
- Rec: (a) and (b).
- Answer: all four. → DEC-16, DEC-17, DEC-18, DEC-19

Resolved by the lead and shown to the owner in the same turn: Q27 (a) puts Security "on a security
surface" and Q29 (c) gives security to the tester. Together: on a security surface the tester runs
with the security checklist, and the Security lens runs only on a recorded risk. → DEC-18

Asked in the same round and kept out of this EPIC: where the owner's principle "never save
effort on understanding; scale only the output" lives (answer: `guardrails` with pointers from the
bindings, one direct PR).
