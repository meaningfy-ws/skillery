<!-- STATUS 2026-12-16: SHAPED from four roadmap candidates (release-opponents, docs-opponents,
     devops-opponents, design-opponents); commercial-opponents and decision-package-method deferred
     with commercial-portfolio; review-profiles stays its own EPIC. Owner away: every DEC is decided
     by recommendation, 2026-12-16, to validate (R-0027). Q&A: inputs/qa.md.
     2026-12-16: STRENGTHENED (opponent pass before planning; DEC-12 to DEC-21, logged in
     inputs/qa.md#strengthening-pass-2026-12-16): FC-3 relocated to `write`, one covering read per
     workflow at its latest phase, devops adds no read. PLAN derived and gated the same day
     (design.md, tasks.md, evidence/clarity-gate.md). Next: stage 1 (handover.md). -->

# EPIC: phase-opponents — a real opponent for every phase that names none yet

**Starts after:** `workflow-contract` archived

`workflow-contract` gives every phase an `opponent` field and fills the phases with no source with
`{none_yet: <id>}`; this EPIC replaces those placeholders. It shares `agents/adversarial-reader.md`
and `skills/guardrails/references/adversarial-reader.md` with any EPIC in flight that edits them
(`review-profiles` reads the same reference): both start, the later one rebases.

Golden-thread parents: R2 and SK-5 (`skills/guardrails/assets/requirements.yaml`); the handbook's
"Skillery-wide rules" (R2) and "What each type adds" (methodology row);
audit F-2 and the "Opponent coverage (R2) by activity" table, change list group 4
(`../archive/2026-12-15-economy-rules/inputs/seeds/`); re-audit item 4.2-4.5; `workflow-contract`
DEC-5, DEC-16 and `tasks.md` 3.3 to 3.7.

## Appetite

**MEDIUM.** One capability: a phase opponent drawn from the existing roles, with one brief rule for
the generic reader. Five workflow files change as data, four methodology skills gain a line on where
their read runs (devops adds no read, DEC-14), and the reader's reference, agent description and
tests widen lightly. If the work needs a new agent, a new role, a schema change or a Review profile
in a practice skill, it has outgrown this appetite (DEC-2, DEC-7).

## Why

After `workflow-contract`, 23 phases of five default workflows name an opponent that does not exist:
release (6), documentation (4 of 5), devops (7 of 9), architecting (4 of 5) and modelling (2 of 4)
(`workflow-contract` `tasks.md` 3.3 to 3.7). R2 says every activity has a fresh opponent; today these
phases have none in the data, and two have let real defects through:

- **FC-1 (all 23 phases).** No phase names an opponent (audit F-2, 0 of 50 phases);
  `workflow-contract` turns that into 23 `none_yet` placeholders.
- **FC-2 (release, `bump`).** `CHANGELOG.md` 4.1.0 shipped "Highlights: delivery runs one session
  per EPIC", which is false (it is one per stage, as line 100 of the same section says); it passed
  the release PR's human review and is an open ticket (`changelog-session-highlight` in
  `openspec/roadmap.yaml`).
- **FC-3 (documentation, `write`).** `stage-sessions` (DEC-2) made a stage merge offer a fresh
  session. At its archive (0618da7b) `evidence/docs-owed.md` listed `docs/environment/navigator.md`
  as updated, yet the page still said a stage merge "offers no fresh session" (ticket
  `navigator-doc-stage-merge`; fixed later in 201ac9a5). The inventory held the page; the stale
  passage survived `write`, whose `fails` line does not name it, and the cold read, which carries out
  how-to steps, could not catch it (DEC-12).

These three failures become the acceptance tests. The design phases have only the audit's gap (an
attack on each ADR; an agent opponent before the domain expert), not an observed failure (RISK-1,
DEC-20).

## Solution outline

Outcome: every phase of the five workflows names a role or a person who attacks its output, each
with a cited source, and each workflow adds at most one new agent read to a run.

1. **Reuse before create.** Each placeholder becomes one of the opponents the catalogue already has:
   the generic reader (`cold-reader`, played by `adversarial-reader`) or a person
   (`{human: developer}`) where the method already hands the output to one, each with a source that
   exists today (DEC-14, DEC-20).
2. **The phase's criteria are the reader's criteria.** A phase already states `criteria.succeeds`
   and `criteria.fails`; the reader's brief takes those of every phase it covers, plus the attack
   lines of the owning skill's Review profile when it has one, and names the inputs it reads them
   against (DEC-5, DEC-16). No Review profile is a prerequisite.
3. **One read covers the phases whose output it sees.** The read runs at the latest phase it covers
   (release `bump`, documentation `write`, architecting `domain`, modelling `generate`), and the
   phases it covers name the same opponent. The owning methodology skill says, in one line, where its
   read runs; that line, not the data alone, starts the reader (DEC-13, DEC-15).
4. **The recorded failures are fixed where they happened.** Release `bump` and documentation
   `write` gain the `fails` clause their failure needs, and the read at each finds it in the frozen
   pre-fix text (DEC-12, DEC-19).

The phase-by-phase map, each row with its source, is in `design.md` (D-1); `inputs/qa.md` Q7 holds
the shaping draft it replaced.

## Key decisions

All decided by recommendation, 2026-12-16, to validate (owner away, R-0027); reasoning in
`inputs/qa.md`.

- **DEC-1** Merge `release-opponents`, `docs-opponents`, `devops-opponents` and `design-opponents`
  into this EPIC — one shape (fill a placeholder from existing roles), one brief rule, one acceptance
  pattern; the merged appetite (MEDIUM) is below the sum of the four (three SMALL and one MEDIUM);
  rejected: four EPICs, each re-deciding the same rule (R-0022 favours more EPICs only when one
  would grow; here the merge shrinks the total).
- **DEC-2** No new agent and no new role: every opponent is a role already in
  `skills/guardrails/assets/role-inventory.json` or a person; a per-phase agent is a no-go
  (`docs/development/governance.md` rule 2, "an agent carries no knowledge"; `agent-template.md`
  *Candidate roles*: "a role is added only when a real job needs it") (R-0021).
- **DEC-3** The generic reader is `cold-reader` (`adversarial-reader`), not `attacker`
  (`plan-attacker`): the reader's brief is criteria-driven, which the phase criteria supply, while
  `plan-attacker` is bound to a PLAN's `design.md` and `tasks.md`; rejected: widening
  `plan-attacker` to ADRs.
- **DEC-4** The reader gains a second trigger: a read that a methodology skill places at a workflow
  phase (wording refined by DEC-15). The existing rule on what leaves the company stays as it is (its
  changelog scenario still holds: that rule does not require a reader there; a phase read does);
  rejected: widening the four kinds of §1.
- **DEC-5** The reader's criteria are the covered phases' `criteria.succeeds` and `criteria.fails`,
  plus the attack lines of the owning skill's Review profile when one exists; rejected: waiting for
  `review-profiles` (practice skills, SK-5's practice row; these five are methodologies, the
  workflow row), so that dependency is cut.
- **DEC-6** One read per activity hand-over: a phase whose output a later read sees names that read's
  opponent; at most one new agent read per workflow run; a phase whose output the method already
  hands to a person names that person; rejected: one read per phase (23 reads, against the token
  economy).
- **DEC-7** No schema change: opponents stay `{role}`, `{human}` or `{none_yet}` (`workflow-contract`
  DEC-5); rejected: a `{gate: <id>}` opponent for mechanical phases, which would reopen the schema
  and navigator's pin.
- **DEC-8** A phase's opponent role is never its proponent role, and is read-only (R2, "a fresh
  opponent"); checked as data over the nine default files.
- **DEC-9** `commercial-opponents` and `decision-package-method` are deferred with
  `commercial-portfolio`: they act on `proposal-writing`, `estimation` and `decision-package`, which
  `commercial-portfolio` revises and whose pricing basis it decides (its DEC-14), and the owner
  deferred it (its DEC-15); `decision-package-method` is also a new methodology. Their ids stay in
  the roadmap so the sales and contract placeholders still resolve.
- **DEC-10** `review-profiles` stays its own EPIC, neither merged nor a prerequisite (DEC-5).
- **DEC-11** The acceptance tests are FC-1 (no `none_yet` in the five files, a data test), FC-2 and
  FC-3 (the reader, briefed from the phase criteria, finds the defect in the frozen pre-fix text;
  Gherkin `@manual` scenarios, run by hand as agent scenarios are, `agent-template.md` *Tests*), and
  one fixture per design read built from a covered phase's own `fails` line (RISK-1).

### Strengthening pass, 2026-12-16 (logged; DEC-12 to DEC-21 by recommendation, to validate)

An opponent's read of the shaped EPIC before planning; record:
`inputs/qa.md#strengthening-pass-2026-12-16`. The bet holds; the shape is corrected, not re-bet.

- **DEC-12** FC-3 is a `write` failure, not an `inventory` one: the stage-sessions inventory listed
  the page. Documentation `write` gains the `fails` clause "or a page it lists still states the
  behaviour the change replaced". The pre-fix text stays a valid failure case: the defect shipped
  and was reported; 201ac9a5 removed it from the tree, not from history, and the fixture is a frozen
  copy of the page at 0618da7b. Rejected: dropping FC-3 because the ticket is fixed.
- **DEC-13** One covering read per workflow, at the latest phase it covers (release `bump`;
  documentation `write`, covering `inventory`; architecting `domain`, covering `use-cases`, `c4`,
  `decide`; modelling `generate`, covering `model`). A run that ends before the read's phase runs it
  at its last phase reached, over the phases it has covered. Rejected from the shaping draft:
  documentation `write` "covered" by the `cold-read` (that read carries out how-to pages and never
  checks `write`'s `fails`: a paper opponent); architecting `domain` covered by the modelling
  workflow's read (another run, which may never start); modelling `generate` by `reviewer-single`
  (a second agent read in one run, against DEC-6).
- **DEC-14** Devops adds no read: each of its seven phases names the developer, who already receives
  its output — the consent card for `read`, `dry-run` and `card` (safe-change protocol steps 1 and
  4); the `#infra-alerts` notice for `triage` and `verify`; the PR or notified issue for `record`;
  the pinned log for `check` (an assumption, A-4). Rejected: `reviewer-single` on `read`, `dry-run`
  and `record` (`infra-reviewer` is mandatory only for non-trivial changes, so a trivial run would
  have a paper opponent, and its "before merging" read would be a second read); `{role: watch}` on
  `verify` (in the incident variant `ops-watch` verifies its own fix). `infrastructure-operations`
  is not edited.
- **DEC-15** The reader's trigger is the owning skill's line, not the data alone: documentation's
  `cold-read` phase already names `cold-reader` for the carry-out cold read, which stays
  `technical-writing`'s. The agent's "Not for" clause keeps that read out.
- **DEC-16** A phase read's brief names its inputs: besides the draft, each file the criteria are
  read against (a saved `git log`, the change's decisions, a folder to search), as paths; the reader
  opens only those. The reader has no `Bash`, so the author saves command output first.
- **DEC-17** The trigger probes target `guardrails`, which owns the reader's brief:
  `tests/trigger_probes.yaml` accepts skills only (`probe_coverage`); the agent's description change
  is proven by its Gherkin scenario (AGENTS.md: proven triggers, behavioural agent change).
- **DEC-18** No `release-lifecycle` or `documentation-workflow` delta: the `fails` clauses are
  workflow data (`workflow-definitions`); the skill lines answer the `subagent-dispatch` delta.
- **DEC-19** The `@manual` scenarios do not wait for `scenario-runner`: agent cases are deferred
  `evaluate-catalogue`'s; they run by hand at acceptance against frozen `.txt` fixtures.
- **DEC-20** Every opponent cites a source that exists today; a row without one is an assumption
  for the owner (A-n in `design.md`). The design reads rest on FC-1 (audit F-2, recorded) and stay
  the first scope cut (RISK-1).
- **DEC-21** The `none_yet` ids this EPIC replaces are named `phase-opponents` once the lead renames
  them in `workflow-contract` (A-1); the plan replaces whatever id each phase holds.

## Rabbit-holes

- Writing Review profiles for the five methodology skills: `review-profiles`' scope (DEC-10).
- Who reads a devops `check` result when the report is missing: assumed the developer (A-4); a
  missing report notifies nobody, which the owner may want closed by `ops-watch` changes, not here.
- Renaming the `cold-reader` role for reads that are not of a how-to page: out (a rename touches the
  role inventory, agent metadata and every workflow file).
- Who plays documentation's `cold-read` (the role names `adversarial-reader`, the skill a fresh
  carry-out agent): `workflow-contract`'s data, reported to the lead, not changed here (DEC-15).
- Running the reader through the scenario runner: `@manual` until agent cases exist (DEC-19).

## No-gos

- No new agent, no new role, no new workflow file, no new methodology (DEC-2, DEC-9).
- No change to the workflow schema or navigator (DEC-7).
- No sales, contract or consulting workflow; no `proposal-writing`, `estimation` or
  `decision-package` change (DEC-9).
- No Review profile added to any skill (DEC-10).
- No edit to `workflow-contract`'s folder; its `none_yet` ids are renamed there by its own lead.
- No change to the phases `workflow-contract` already sourced (documentation `cold-read`, devops
  `plan` and `apply`, architecting `drivers`, modelling `elicit` and `validate`).
- No model run during planning; the `@manual` scenarios run at acceptance.

## How it succeeds and fails (R-0003)

- **Succeeds:** the 23 phases each name a role or a person with a cited source; FC-2's and FC-3's
  defects are found by the reader briefed from the phase criteria; no new agent or role exists; each
  workflow adds at most one agent read.
- **Fails:** an opponent is named that no skill prose ever runs (a paper opponent); the reader
  misses FC-2 or FC-3; a phase names its own proponent; the work needs a schema change or a new
  agent.

---

## What Changes

- The five workflow files: `opponent` of the 23 phases; release `bump` and documentation `write`
  gain a `fails` clause (FC-2, FC-3).
- `skills/meaningfy-release`, `technical-writing`, `architecture`, `conceptual-modelling`
  `SKILL.md`: one line each on where the read runs.
- `skills/guardrails/references/adversarial-reader.md`: the phase read, its brief and its criteria
  (DEC-4, DEC-5, DEC-16); `agents/adversarial-reader.md` description and input line; two probes in
  `tests/trigger_probes.yaml`; `tests/features/agents/adversarial-reader.feature`.
- `tests/test_phase_opponents.py` (FC-1, DEC-8, the skill lines); `tests/features/phase-opponents.feature`
  (`@manual`, FC-2, FC-3, the design reads) and its fixtures under `tests/fixtures/phase-opponents/`.
- `docs/development/workflows.md` (one paragraph on phase opponents), `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow-definitions`: the five default workflows name a real opponent per phase; the two
  `fails` clauses (DEC-6, DEC-8, DEC-12).
- `subagent-dispatch`: the adversarial reader runs where a methodology skill places a phase read
  (DEC-4, DEC-5, DEC-13, DEC-15, DEC-16).

## Impact

Core (`guardrails` reference and the `adversarial-reader` agent), building (`meaningfy-release`),
core (`technical-writing`), architecture (`architecture`, `conceptual-modelling`) through their
workflow files and one line of prose each; devops (`infrastructure-operations`) through its workflow
file only.
