<!-- PLAN (tasks half). Derived 2026-11-14; revised to 2026-12-05 (history:
     evidence/delivery-log.md). Every task links its decisions in design.md. -->

> Derives from: EPIC `generic-task-test-profiles` ([`proposal.md`](proposal.md)); design in
> [`design.md`](design.md). Order ([D-32](design.md#d-32)): A, R1, R3, E and B are archived, R2
> stage 1 is merged, C has its closing tasks left; R2 stages 2 to 4 and `commercial-portfolio`
> wait on this EPIC. Owner rounds 6 and 7 are settled ([D-49](design.md#d-49); DEC-16, DEC-17).

## 1. Stage 1: the reader

- [x] 1.0 The developer signs off the spec scenarios of this change (the PLAN gate), recorded in
  `evidence/acceptance.md` ([D-14](design.md#d-14)). At the same sign-off the owner answers three
  proposed points, recorded there:
  - [D-19](design.md#d-19): does the two-of-three bar of the planted-flaw check go, so that the
    counts are recorded and the owner judges?
  - [D-21](design.md#d-21): does a post get two reads at most, like the other kinds, or one?
  - [D-25](design.md#d-25): do `CHK-102` and `CHK-95` stay beside the new steps, as D-25 divides
    the work?
  - *(D-27's question was superseded by [D-28](design.md#d-28); none is left on it.)*
- [x] 1.1 Confirm the branch is on current `develop`. Read R-1..R-12 of design § *Checked against
  A as delivered* and the held list of [D-40](design.md#d-40) against the tree again; fix this
  PLAN first where one fails. Re-read each spec delta against the live specs (RISK-7). After each
  later rebase on `develop`, the lead reruns `make bundles` and `make skill-inventory` and takes
  the next free check ids ([D-26](design.md#d-26)). Check that the rows *Read a file or a range*
  and *Search text* of `guardrails`' `references/activity-tools.md` still give `Read`, `Grep` and
  `Glob` ([D-35](design.md#d-35); the reader agent follows the table if it differs). Measure
  `guardrails` with the lint's `_prose_size` (body without frontmatter, plus `references/`) and
  record the figure in `evidence/` as the starting size ([D-41](design.md#d-41); 19,921 bytes on
  5d636db). Record whether `commercial-portfolio` has changed `proposal-writing` on `develop`
  (RISK-15, [D-32](design.md#d-32)); this EPIC lands first.
- [x] 1.2 Write the two fabricated offers, `offer-planted.md` and `offer-clean.md`, under
  `evidence/planted-flaw/`; nothing under `tests/` ([D-11](design.md#d-11), DEC-11), with the
  flaws of [D-18](design.md#d-18): F-1, a claim about past work that names no work (the clean
  offer names `Example Agency`); and F-2, a milestone in week eight of the
  six-week offer (the clean offer has it in week six). Read the planted offer against
  `skills/proposal-writing/references/scope-boundary-checklist.md` (`CHK-91`) and record that
  every line of it passes.
- [x] 1.3 Write `evidence/baseline/inputs.md` (the four prompts and the prompt sentence). The
  calibration call and the cost approval are dropped ([D-33](design.md#d-33)). Run the four
  *without* runs with the command of [D-11](design.md#d-11), the plugin built from the base
  commit and named `meaningfy-core`; record the commit of each and keep the drafts. Write
  `evidence/failure-case.md` from
  them and from the three `gap → D` rows of A's `generic-writing.md` ([D-14](design.md#d-14)).
- [x] 1.4 Write `tests/test_generic_task_profiles.py` with the stage-1 assertions of
  [D-11](design.md#d-11) (the three lines present in the reference and nowhere else; INV-1) and
  the assertion that `agents/adversarial-reader.md`'s `tools:` equals `[Read, Grep, Glob]`
  (INV-5), each with its passing and failing example; red before 1.5, green after. Add the
  `adversarial-reader-brief` entry to `tests/ownership.yaml`. Write
  `tests/features/generic-task-profiles.feature` with the two `@manual` scenarios of design
  § *Scenarios* ([D-11](design.md#d-11), *Manual acceptance*).
- [x] 1.5 The reference, the pointer and the reader agent ([D-1](design.md#d-1),
  [D-16](design.md#d-16), [D-23](design.md#d-23), [D-27](design.md#d-27), [D-28](design.md#d-28),
  [D-29](design.md#d-29), [D-35](design.md#d-35), [D-41](design.md#d-41),
  [D-44](design.md#d-44); spec `subagent-dispatch`, all three requirements):
  - write `skills/guardrails/references/adversarial-reader.md` with the eight sections of D-1 and
    the brief of design § *Algorithm*, to the lean shape: section 2 is one sentence; section 5
    states no tool list and names the table; the brief's tools line reads "Tools: `<the tools the
    table gives for this read>`, and no other.";
  - add one pointer line to § 5 of `guardrails`' SKILL.md (when to open the reference, what it
    adds) and change its description as D-1 says, from 681 to 687 characters by the lint's count;
    its pointer line for `test-strategy` stays as A wrote it;
  - add the reader's exception to the *reviewing* fields of `references/subagent-reports.md`;
  - add `adversarial-reader` to the *Agents* column of the rows *Read a file or a range* and
    *Search text* of `references/activity-tools.md`;
  - add the thin agent `agents/adversarial-reader.md` with the frontmatter and body of D-44
    (role `cold-reader`, the matrix's model for it, persona Toma, `skills: [guardrails]`;
    [D-49](design.md#d-49)), its feature file
    `tests/features/agents/adversarial-reader.feature` with a Scenario Outline and Examples and a
    Background naming `guardrails`, its row in `docs/development/catalogue-architecture.md`,
    *Agent roster*; declare it in `bundles.yaml` under `meaningfy-core`; add
    `adversarial-reader` to `served_by.agents` of UC-W8, UC-W16 and UC-W7, which
    `use_case_coverage` requires ([D-14](design.md#d-14)); run `make bundles`;
  - sizes (D-41): the reference at most 3,900 bytes, the pointer line 300, the exception 200, the
    two cells 60; measure again with `_prose_size` and record the growth, at most 4,460 bytes; if
    it would pass, cut the reference, else D-39.
- [x] 1.6 Probes for `guardrails` in `tests/trigger_probes.yaml` ([D-12](design.md#d-12)); its
  description before and after in `evidence/probes.md`. Run `make skill-inventory`. The near-miss
  of D-12 ("have a cold reader test this installation manual", expects `technical-writing`) keeps
  the adversarial reader apart from the cold reader ([D-24](design.md#d-24)).
- [x] 1.7 The offer's planted-flaw check ([D-11](design.md#d-11), [D-18](design.md#d-18),
  [D-19](design.md#d-19), [D-31](design.md#d-31), [D-44](design.md#d-44)); the first `@manual`
  scenario: tell the owner the number of runs, then six starts of the reader agent (the two
  offers of 1.2, three each), on the model its role gives, with the sceptical-buyer role,
  `proposal-writing`'s *Attacks* bullet and the example criteria of [D-3](design.md#d-3) quoted
  in the brief, and no criterion naming a planted flaw. F-1 counts as found when a finding quotes
  the claim; F-2 when a finding or a proposed criterion quotes "week
  eight". Record the bullet used, the counts per flaw and per file against D-19's bar, and the
  tokens of each run's first call ([D-27](design.md#d-27)) in `evidence/planted-flaw.md`. On a
  miss, sharpen and repeat all six, twice at most; then the owner (RISK-12, RISK-14).
- [x] 1.8 `make validate` green; the stage's PR ([D-13](design.md#d-13)).

## 2. Stage 2: the profiles

Tasks 2.1 to 2.4 leave each skill's pointer line for `test-strategy` as it is: A's test demands
that the line matches the skill's `exists` rows, and those rows arrive in 3.1
([D-15](design.md#d-15)).

- [x] 2.0 Add the stage-2 assertions of [D-11](design.md#d-11) to the test file (the section in four files, the role allow-lists with
  the hyphen form; INV-2); red before 2.1–2.4, green after.
- [x] 2.1 `proposal-writing`: the `## Review profile` section, its *Attacks* bullets as they were
  used in 1.7 (`evidence/planted-flaw.md`; one to three, [D-31](design.md#d-31); each section in
  2.2 to 2.4 follows D-31 and is at most about 1 KB), the criteria sentence at the end of
  *Workflow* step 1 and a new step 5 *Have it read* ([D-2](design.md#d-2), [D-3](design.md#d-3);
  spec `sales-method-ownership`, *The offer profile has one owner*).
- [x] 2.2 `contract-practice`: the section, the fifth intake bullet, the *review* row and the
  sentence under *Lawyer-review flag* (a finding on a number, or on a term that changes what a
  party can claim or must do, is an open point); the workflow file is not touched
  ([D-2](design.md#d-2), [D-3](design.md#d-3), [D-6](design.md#d-6); spec
  `legal-contract-practice`).
- [x] 2.3 `meaningfy-voice`: the section with its two step lines in
  `references/channels/linkedin.md`, the pointer and differences in `blog.md`, the channel-profile
  pointer of SKILL.md (line 26), the description's post trigger ([D-2](design.md#d-2),
  [D-3](design.md#d-3), [D-14](design.md#d-14); spec `company-voice`, both requirements).
  `outreach-email.md` is not touched ([D-40](design.md#d-40)).
- [x] 2.4 `executive-communication`: the section, the criteria and reader lines in *Workflow*
  step 1 ([D-2](design.md#d-2), [D-3](design.md#d-3); spec `executive-communication`). The
  section also covers sales emails and follow-ups: the attended-session rule (pick-up included)
  and the scheduled-run rule of spec `sales-method-ownership`, *Sales messages take the message
  profile* ([D-38](design.md#d-38)). At most about 1.3 KB.
- [x] 2.5 *Dropped 2026-11-16 ([D-38](design.md#d-38)): the sales profile folds into task 2.4;
  `sales-conversations` gains no text.*
- [x] 2.6 Feature files: add the scenarios of design § *Scenarios* to the three files, with the
  `# Traces to:` line and the extra Given line in `proposal-writer.feature`; add `guardrails` to
  the Background skill lists of `proposal-writer.feature` and `sales-agent.feature`, and
  `executive-communication` to `sales-agent.feature`'s ([D-5](design.md#d-5),
  [D-11](design.md#d-11)).
- [x] 2.7 Agents, in the same commit as 2.6; then `make bundles` ([D-5](design.md#d-5),
  [D-49](design.md#d-49)):
  - `agents/proposal-writer.md` and `agents/sales-agent.md` as D-5 lists; `proposal-writer`'s
    tools hold `Agent(adversarial-reader, meaningfy-core:adversarial-reader)`, and so do
    `sales-agent`'s ([D-62](design.md#d-62); first written unscoped); `sales-agent`'s `skills:` gains `executive-communication` before
    `guardrails`, with its line under `## Skills` (the message profile);
  - `agents/lawyer.md`: the reader added to the scoped `Agent` and to body lines 55–56, within
    the 40-line cap, and the lawyer sentence of `docs/development/agent-template.md`, *Leads
    delegate* (DEC-14).
  Run the scenarios by hand on Claude Code and record what happened in
  `evidence/agent-scenarios.md`, step by step and with no contract text
  ([D-11](design.md#d-11)), each bundle loaded under its own manifest so the reader is
  `meaningfy-core:adversarial-reader`: first with the default spawn depth (RISK-13), then force
  *No reader can be started* with `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` ([D-7](design.md#d-7), RISK-1).
- [x] 2.8 Static probes for `meaningfy-voice` ([D-12](design.md#d-12)) and its description before
  and after in `evidence/probes.md` (spec `company-voice`, *A request for a post finds the
  profile*). Run `make skill-inventory`.
- [x] 2.9 Before 2.3: write `tests/evals/triggers/meaningfy-voice.json`, get the owner's approval
  of the estimate, and run the set twice on the skill as it is: "before" as is, "after" with
  `--description` and the candidate text. Record the result in
  `inputs/evidence/triggers-meaningfy-voice.md`; 2.3 writes the description that passed
  ([D-12](design.md#d-12), RISK-6).
- [x] 2.11 Add the line of [D-57](design.md#d-57) to the brief of
  `skills/guardrails/references/adversarial-reader.md` (the guarded lines unchanged; D-41's
  ceilings hold), then run the planted-flaw check once more, blind (D-56: neutral directory
  names), with the bullet 2.1 wrote; record round 6 and the owner's judgement in
  `evidence/planted-flaw.md`. Why: the owner accepted the reader on the blind round on this
  condition.
- [x] 2.10 `make validate` green; the stage's PR ([D-13](design.md#d-13)).

## 3. Stage 3: the rows and the proofs

- [x] 3.1 Add the stage-3 assertions of [D-11](design.md#d-11) to the test file, less the one
  [D-46](design.md#d-46) replaces (red). Then, in one commit, so that `tests/test_test_strategy.py`
  stays green ([D-10](design.md#d-10), [D-15](design.md#d-15), [D-17](design.md#d-17),
  [D-26](design.md#d-26), [D-38](design.md#d-38); spec `test-strategy`; INV-3, INV-4):
  - `skills/test-strategy/references/inventory.md`: the next four free ids (`CHK-159` to
    `CHK-162` if none is taken);
  - `generic-writing.md`: the eight rows of D-10 (four profiles) and the `ADQ` row set to
    `accepted`, its reason in the *Check* cell; no row left naming D;
  - `tests/test_test_strategy.py`: `generic-writing.md` added to `CLOSED_FAMILIES` (D-46);
  - the pointer line of each technique owner: `proposal-writing` and `contract-practice` to
    `VAL, VER, ROB, RSK`; `meaningfy-voice` and `executive-communication` to `VAL, ROB, CLR`;
    none in `sales-conversations`;
  - `skills/test-strategy/SKILL.md`: the Quick Start's sentence on the `VAL` row (lines 33–34)
    and the two "none yet (a gap)" cells of *Example in a post* (lines 76–77): the `ROB` cell
    names the adversarial reader's read, the `ADQ` cell says the gap is `accepted`;
  - `skill-budget.yaml`: the `over_budget` reason of `test-strategy` names the new row count.
- [x] 3.2 Run the four *with* runs, isolated as [D-58](design.md#d-58) says, from the head of
  stage 2, with the prompts of 1.3, and the four *without* runs again, isolated the same way, on
  the base commit (owner, D-58: stage 1's ran with the synced catalogue loaded; the old runs stay
  as history);
  complete `evidence/baseline.md` with the pairs (no tallies, [D-33](design.md#d-33)). First
  check that `proposal-writing`, outside this EPIC's edits, is as on the base commit of the
  *without* runs; if not, make the B-1 *without* run again on the new base (RISK-15,
  [D-32](design.md#d-32)).
- [x] 3.3 Docs: the CHANGELOG line (one: [D-62](design.md#d-62) withdrew the second), the
  `docs/future-features.md` row, `guardrails` under `served_by.skills` of UC-W7, UC-W8, UC-W16 and
  UC-W24. File two GitHub issues and cite them in the PR: the follow-up of RISK-11 (a blog
  explainer written through `explanatory-writing` gets no criteria and no reader;
  `add-content-creation` owns the fix; [D-14](design.md#d-14), [D-22](design.md#d-22)); and
  read-only reviewer agents for `sales-operations`, so that a scheduled sales run can start its
  reviewers without reaching Odoo writes (owner, [D-62](design.md#d-62)).
- [x] 3.3a The stage-2 Warnings left under the floor ([D-65](design.md#d-65)), each a small text
  fix: the four skills' *Boundary & Related Skills* name their `## Review profile` and `guardrails`;
  `docs/development/agent-template.md` states that an agent with `disallowedTools` scopes or denies
  `Agent` (D-62's finding); a sales piece that states scope or price takes the offer profile
  (`agents/sales-agent.md`, `executive-communication`), per `guardrails` §1, with its scenario; a
  scheduled sales run starts no subagent (a *Refuses* line or a Then step). Why: the PR #442 review
  found them and the owner's rules keep open issues as todos.
- [x] 3.4 `make bundles`, `make validate`, `openspec validate generic-task-test-profiles --strict`
  ([D-13](design.md#d-13), [D-14](design.md#d-14)).
- [x] 3.5 Acceptance demo with the developer, the second `@manual` scenario: one offer from request to hand-over, one pick-up of
  a sales draft, the baseline pairs with the owner's O-5 answers, and the scheduled scenario's
  hand-run result from 2.7 (RISK-2, RISK-3); recorded in `evidence/acceptance.md`
  ([D-11](design.md#d-11), [D-14](design.md#d-14); LARGE makes it mandatory).

## 4. Stage 4: sharpen before ship

Shaped 2026-12-13 after the verdict of [D-68](design.md#d-68) (owner round 8, Q-24 to Q-27;
DEC-18; [D-69](design.md#d-69) to [D-72](design.md#d-72)). Appetite SMALL. Review set: one
combined pass over the five review lenses; no checker, since the gates and CI are the check
([D-69](design.md#d-69)).

- [x] 4.0 Start: #466 is merged (if not, ask the owner and stop; [D-69](design.md#d-69)). Open a
  new feature branch off `develop` in a new worktree. Re-read D-69 to D-72, the delta
  `sales-method-ownership` and RISK-19 to RISK-22. Run `make validate` once on the base to
  confirm it is green.
- [x] 4.1 Diagnose B-1 ([D-70](design.md#d-70)), before any edit: up to three isolated *with*
  runs, the stream logs in a scratch directory outside the repository; classify C1 to C4; write
  `evidence/b1-diagnosis.md` (redacted, D-67). For C3 or C4, put the owner question of D-70 and
  leave 4.3's B-1 part until it is answered; 4.2 and 4.3's B-4 part go on.
  *Acceptance:* the class and the quotes it rests on are recorded; no log is in the repository.
- [x] 4.2 Tests first (red): in `tests/test_generic_task_profiles.py`, the pointer function and
  its three tests ([D-71](design.md#d-71)); for C1 or C2 ([D-70](design.md#d-70)), one real-repo assertion that
  `proposal-writing`'s *Workflow* step 5 names `guardrails` and `references/adversarial-reader.md`,
  and the same for `executive-communication`'s *Workflow* step 1. In
  `tests/features/generic-task-profiles.feature`, the `@manual` scenario of design § *Scenarios*
  (stage 4). *Acceptance:* the new tests fail on the base for the missing lines only.
- [x] 4.3 The edits (green): the pointer sentence in `sales-conversations` (D-71); for C1 or C2,
  step 5 of `proposal-writing` and the sentence of `executive-communication`'s step 1 by F-A, F-B
  or both (D-70). Then `make skill-inventory` and `make bundles`; commit any regenerated file.
  *Acceptance:* the tests of 4.2 and INV-1, INV-2 pass; descriptions unchanged; `prose_budget`
  green.
- [x] 4.4 The reruns ([D-72](design.md#d-72)): the calibration run, the RISK-15 check, then the
  *with* runs of record of B-1 and B-4 once each; add *The pairs after stage 4* to
  `evidence/baseline.md` and write `evidence/baseline/runs-4.json`; delete the scratch logs.
  *Acceptance:* both pairs recorded with session ids and costs, with tasks 4.1 and 4.4 together
  under $3.
- [x] 4.5 Docs: the CHANGELOG line by [D-72](design.md#d-72)'s rule; `handover.md` after stage 4
  ([D-69](design.md#d-69)). Then
  `make validate` and `openspec validate generic-task-test-profiles --strict`; the combined review
  pass; the PR into `develop`, with "make validate green on <head sha>" in
  its body; the owner merges.
- [x] 4.6 Acceptance demo with the owner: the two new pairs, with the owner's O-5 answers; the
  scheduled sales scenario run once more by hand (RISK-19); the owner's verdict, recorded in
  `evidence/acceptance.md`. *Proven* (two of three) leads to the archive. Below that, the owner
  chooses to ship, drop a profile or re-shape ([D-72](design.md#d-72)).

## Roadmap

- [x] 1.0 · [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7 · [x] 1.8 · [x] 2.0
  · [x] 2.9 · [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6 · [x] 2.7 · [x] 2.8 · [x] 2.11 · [x] 2.10
  · [x] 3.1 · [x] 3.2 · [x] 3.3 · [x] 3.3a · [x] 3.4 · [x] 3.5 (verdict: sharpen before ship, [D-68](design.md#d-68))
  · [x] 4.0 · [x] 4.1 (C2, F-B, [D-73](design.md#d-73)) · [x] 4.2 · [x] 4.3 · [x] 4.4 · [x] 4.5 · [x] 4.6 (verdict: accept, [D-74](design.md#d-74))

Task 4.1 comes before 4.3's B-1 part; B-4's part (D-71) does not wait for it. Task 4.4 runs on
the head after 4.3.

Tasks 2.1 to 2.4 touch different files and may run in parallel, once 2.9 is done. The pointer
lines change in 3.1, with the rows ([D-15](design.md#d-15)). [D-26](design.md#d-26) says what the
lead reruns after each rebase.

## Verification

`make validate` green at the end of each stage, which includes
`tests/test_generic_task_profiles.py`, `tests/test_test_strategy.py` with its closed families, the
agent, persona, model-matrix and agent-feature lint, the tool-table lint, `prose_budget`, the
bundle gates, `use_case_coverage` and the static probes (advisory: they check only that `expect`
names a real skill, [D-12](design.md#d-12)). Also required: `openspec validate
generic-task-test-profiles --strict`; the two `@manual` scenarios of
`tests/features/generic-task-profiles.feature`: the offer's planted-flaw check
(`evidence/planted-flaw.md`) and the acceptance demo; the baseline result,
*Proven* (O-5 yes for two pairs) or not (`evidence/baseline.md`); the behavioural run of
`meaningfy-voice` (`inputs/evidence/triggers-meaningfy-voice.md`); the agent scenarios run on
Claude Code (`evidence/agent-scenarios.md`, [D-11](design.md#d-11)); and the developer's verdict
in `evidence/acceptance.md`. Stage 4 adds `evidence/b1-diagnosis.md`, *The pairs after stage 4*
in `evidence/baseline.md` with `evidence/baseline/runs-4.json`, and the demo's second verdict
([D-70](design.md#d-70), [D-72](design.md#d-72)).

After the release that ships this change, and not a task of it: the owner reads the first week of
scheduled sales run notes (RISK-2).
